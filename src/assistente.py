"""
CardioIA Fase 4 - Lógica do Assistente Cardiológico Virtual (usada pelo Flask).

Recebe uma imagem, aplica o pipeline da Parte 1, consulta o modelo treinado na
Parte 2 e devolve um resultado em linguagem simples, com nível de confiança e
mapa de calor (Grad-CAM). Os limiares vêm de models/metadados_modelo.json,
gravado pelo notebook 02, para que web, mobile e notebook usem os mesmos valores.
"""
from __future__ import annotations

import base64
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

import preprocessamento as pp
import modelagem as mdl

MENSAGENS = {
    "covid": "Padrão compatível com pneumonia por COVID-19. Confirmar com RT-PCR e avaliação clínica.",
    "nao_covid": "Padrão não sugestivo de COVID-19. Outras causas (outras pneumonias, ICC) devem ser avaliadas.",
    "inconclusivo": "Resultado inconclusivo: o padrão não é claro. Recomenda-se avaliação do radiologista.",
}
ROTULOS = {**pp.ROTULOS_LEGIVEIS, "inconclusivo": "Inconclusivo"}
AVISO = "Protótipo acadêmico de apoio à decisão. Não substitui o laudo médico."


class Assistente:
    def __init__(self, dir_modelos: Path, nome_modelo: str | None = None):
        import tensorflow as tf
        self.meta = json.loads((dir_modelos / "metadados_modelo.json").read_text(encoding="utf-8"))
        self.nome_modelo = nome_modelo or self.meta["modelo_padrao"]
        self.modelo = tf.keras.models.load_model(dir_modelos / self.nome_modelo)
        self.limiar = float(self.meta["limiar"])
        self.faixa = float(self.meta["faixa_duvida"])

    def interpretar(self, prob: float) -> str:
        if abs(prob - self.limiar) < self.faixa:
            return "inconclusivo"
        return "covid" if prob >= self.limiar else "nao_covid"

    def analisar(self, arquivo) -> dict:
        img = pp.preprocessar(arquivo)
        prob, cam = mdl.grad_cam(self.modelo, img)
        classe = self.interpretar(prob)
        return {
            "classe": classe,
            "rotulo": ROTULOS[classe],
            "probabilidade_covid": round(prob, 4),
            "confianca": round(abs(prob - self.limiar) * 2, 4),
            "mensagem": MENSAGENS[classe],
            "limiar": self.limiar,
            "faixa_inconclusiva": [round(self.limiar - self.faixa, 2), round(self.limiar + self.faixa, 2)],
            "modelo": self.nome_modelo,
            "aviso": AVISO,
            "imagem_png_base64": _png_b64(img),
            "gradcam_png_base64": _png_b64(mdl.sobrepor_cam(img, cam)),
        }


def _png_b64(arr: np.ndarray) -> str:
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")
