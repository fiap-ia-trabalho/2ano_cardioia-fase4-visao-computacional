"""
CardioIA Fase 4 - Pipeline de pré-processamento de radiografias de tórax.

Este módulo é a fonte única das funções de preparação de imagem. Ele é usado:
  * pelo notebook 01 (geração do conjunto processado);
  * pelo notebook 02 (inferência no protótipo interativo);
  * pelo backend Flask (app/backend/app.py), para que a imagem enviada pelo
    usuário passe exatamente pelo mesmo tratamento das imagens de treino.

Se uma etapa mudar aqui, ela muda em todos os lugares ao mesmo tempo.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps

# ---------------------------------------------------------------------------
# Parâmetros do pipeline (documentados no relatório da Parte 1)
# ---------------------------------------------------------------------------
TAMANHO = 224            # lado da imagem final (entrada padrão de VGG16/ResNet)
CLAHE_CLIP = 2.0         # limite de contraste do CLAHE
CLAHE_GRADE = (8, 8)     # grade de blocos do CLAHE
SEMENTE = 42             # semente única para todas as etapas aleatórias

VISTAS_FRONTAIS = ["PA", "AP", "AP Supine", "AP Erect"]
CLASSES = ["nao_covid", "covid"]   # índice 0 e 1 (rótulo binário)
ROTULOS_LEGIVEIS = {
    "nao_covid": "Não COVID-19 (outras pneumonias ou sem achado)",
    "covid": "Compatível com COVID-19",
}


@dataclass
class InfoImagem:
    """Metadados técnicos da imagem original, usados no controle de qualidade."""
    largura: int
    altura: int
    modo: str
    formato: str


def ler_imagem(caminho_ou_arquivo) -> tuple[Image.Image, InfoImagem]:
    """Abre a imagem e corrige a orientação EXIF (fotos de celular giradas)."""
    img = Image.open(caminho_ou_arquivo)
    formato = img.format or "desconhecido"
    img = ImageOps.exif_transpose(img)
    info = InfoImagem(img.width, img.height, img.mode, formato)
    return img, info


def para_cinza_8bits(img: Image.Image) -> np.ndarray:
    """Converte qualquer modo (RGB, RGBA, P, L, I;16) para tons de cinza uint8.

    Radiografia é uma imagem de um canal só. Os arquivos do dataset chegam em
    RGB, RGBA, paleta e cinza porque foram extraídos de artigos e sites. A
    transparência (RGBA) é composta sobre fundo preto, que é a cor do ar fora
    do corpo na radiografia, para não criar bordas brancas artificiais.
    """
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        img = img.convert("RGBA")
        fundo = Image.new("RGBA", img.size, (0, 0, 0, 255))
        img = Image.alpha_composite(fundo, img)
    if img.mode in ("I;16", "I;16B", "I"):
        arr = np.asarray(img, dtype=np.float32)
        arr = (arr - arr.min()) / max(arr.max() - arr.min(), 1.0) * 255.0
        return arr.astype(np.uint8)
    return np.asarray(img.convert("L"), dtype=np.uint8)


def redimensionar_com_borda(arr: np.ndarray, tamanho: int = TAMANHO) -> np.ndarray:
    """Redimensiona mantendo a proporção e completa com borda preta (letterbox).

    Esticar a imagem para um quadrado deformaria a silhueta do coração e do
    mediastino, e a relação entre a largura do coração e a do tórax é
    justamente uma medida clínica (índice cardiotorácico). Por isso a
    proporção é preservada.
    """
    h, w = arr.shape[:2]
    escala = tamanho / max(h, w)
    novo_w, novo_h = max(1, round(w * escala)), max(1, round(h * escala))
    interp = cv2.INTER_AREA if escala < 1 else cv2.INTER_CUBIC
    redim = cv2.resize(arr, (novo_w, novo_h), interpolation=interp)
    tela = np.zeros((tamanho, tamanho), dtype=np.uint8)
    y0, x0 = (tamanho - novo_h) // 2, (tamanho - novo_w) // 2
    tela[y0:y0 + novo_h, x0:x0 + novo_w] = redim
    return tela


def equalizar_clahe(arr: np.ndarray) -> np.ndarray:
    """Equalização adaptativa de histograma (CLAHE).

    As imagens vêm de hospitais, aparelhos e artigos diferentes, com brilho e
    contraste muito variados. O CLAHE padroniza o contraste local sem estourar
    regiões claras, e reduz a chance de o modelo separar as classes pela
    origem da imagem em vez de pelo pulmão.
    """
    clahe = cv2.createCLAHE(clipLimit=CLAHE_CLIP, tileGridSize=CLAHE_GRADE)
    return clahe.apply(arr)


def preprocessar(caminho_ou_arquivo, tamanho: int = TAMANHO) -> np.ndarray:
    """Pipeline completo: leitura -> cinza 8 bits -> letterbox -> CLAHE.

    Devolve uint8 (tamanho x tamanho). A normalização para float é feita
    depois, por modelo (ver normalizar_para_modelo), porque a CNN do zero e
    a VGG16 esperam escalas diferentes.
    """
    img, _ = ler_imagem(caminho_ou_arquivo)
    arr = para_cinza_8bits(img)
    arr = redimensionar_com_borda(arr, tamanho)
    arr = equalizar_clahe(arr)
    return arr


def normalizar_para_modelo(lote_uint8: np.ndarray, modelo: str) -> np.ndarray:
    """Normalização específica de cada abordagem.

    * "cnn"   : escala [0, 1], 1 canal. A CNN do zero aprende a partir dessa escala.
    * "vgg16" : 3 canais repetidos e `preprocess_input` da VGG16 (BGR e
                subtração da média do ImageNet), exatamente como os pesos
                pré-treinados foram treinados.
    """
    x = lote_uint8.astype(np.float32)
    if x.ndim == 3:
        x = x[..., None]
    if modelo == "cnn":
        return x / 255.0
    if modelo == "vgg16":
        from tensorflow.keras.applications.vgg16 import preprocess_input
        return preprocess_input(np.repeat(x, 3, axis=-1))
    raise ValueError(f"modelo desconhecido: {modelo}")


def sha256_arquivo(caminho: Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def dhash(arr_uint8: np.ndarray, lado: int = 16) -> int:
    """Hash perceptual por diferença (dHash) para achar quase-duplicatas.

    O SHA-256 só encontra arquivos idênticos byte a byte. A mesma radiografia
    publicada em dois artigos, com outra compressão ou outro tamanho, tem
    SHA-256 diferente, mas dHash igual ou muito próximo.
    Usamos 16x16 (256 bits): com 8x8 (64 bits) radiografias diferentes, que
    são todas parecidas entre si, colidiam com frequência.
    """
    peq = cv2.resize(arr_uint8, (lado + 1, lado), interpolation=cv2.INTER_AREA)
    bits = (peq[:, 1:] > peq[:, :-1]).flatten()
    return int("".join("1" if b else "0" for b in bits), 2)


def distancia_hamming(a: int, b: int) -> int:
    return bin(a ^ b).count("1")
