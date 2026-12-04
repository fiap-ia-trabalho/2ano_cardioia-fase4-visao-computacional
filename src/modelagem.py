"""
CardioIA Fase 4 - Modelos, avaliação e interpretabilidade.

Decisão de projeto: a normalização e o aumento de dados ficam DENTRO do modelo,
como camadas do Keras. O modelo salvo recebe a imagem do pipeline
(`preprocessamento.preprocessar`, uint8 224x224) convertida para float, e faz
o resto sozinho. Assim o notebook, o Flask e o app mobile não precisam repetir
nenhuma conta, e não existe risco de a imagem de produção ser normalizada de
um jeito diferente da imagem de treino.
"""
from __future__ import annotations

import numpy as np
import tensorflow as tf
from tensorflow.keras import layers, models

from preprocessamento import TAMANHO, SEMENTE

# Média por canal usada no treino original da VGG16 (ordem BGR, modo "caffe")
MEDIA_IMAGENET_BGR = [103.939, 116.779, 123.68]


def camadas_aumento() -> tf.keras.Sequential:
    """Aumento de dados plausível para radiografia (ativo só em treino).

    Sem espelhamento horizontal: espelhar põe o coração à direita.
    Trabalha na escala 0 a 255, antes da normalização.
    """
    return tf.keras.Sequential([
        layers.RandomRotation(5 / 360, fill_mode="constant", seed=SEMENTE),
        layers.RandomTranslation(0.05, 0.05, fill_mode="constant", seed=SEMENTE),
        layers.RandomZoom(0.10, fill_mode="constant", seed=SEMENTE),
        layers.RandomContrast(0.10, seed=SEMENTE),
    ], name="aumento_dados")


def construir_cnn_simples() -> tf.keras.Model:
    """CNN treinada do zero: 5 blocos convolucionais, GAP e saída sigmoide."""
    entrada = layers.Input((TAMANHO, TAMANHO, 1), name="imagem")
    x = camadas_aumento()(entrada)
    x = layers.Rescaling(1 / 255.0, name="normaliza_0_1")(x)
    for i, filtros in enumerate([32, 64, 128, 128]):
        x = layers.Conv2D(filtros, 3, padding="same", use_bias=False, name=f"conv{i+1}")(x)
        x = layers.BatchNormalization(name=f"bn{i+1}")(x)
        x = layers.ReLU(name=f"relu{i+1}")(x)
        x = layers.MaxPooling2D(name=f"pool{i+1}")(x)
    x = layers.Conv2D(128, 3, padding="same", activation="relu", name="ultima_conv")(x)
    x = layers.GlobalAveragePooling2D(name="gap")(x)
    x = layers.Dropout(0.4, name="dropout")(x)
    saida = layers.Dense(1, activation="sigmoid", name="prob_covid")(x)
    return models.Model(entrada, saida, name="cnn_do_zero")


def construir_vgg16(pesos: str | None = "imagenet") -> tf.keras.Model:
    """Transfer Learning com a VGG16 pré-treinada no ImageNet.

    A radiografia (1 canal) é repetida em 3 canais e recebe a mesma
    normalização do treino original da VGG16 (subtração da média BGR).
    A base começa congelada; o descongelamento do bloco 5 é feito no notebook.
    """
    entrada = layers.Input((TAMANHO, TAMANHO, 1), name="imagem")
    x = camadas_aumento()(entrada)
    x = layers.Concatenate(name="cinza_para_3_canais")([x, x, x])
    x = layers.Normalization(mean=MEDIA_IMAGENET_BGR, variance=[1.0, 1.0, 1.0], name="preprocess_vgg16")(x)
    base = tf.keras.applications.VGG16(include_top=False, weights=pesos, input_tensor=x)
    for camada in base.layers:
        camada.trainable = False
    y = layers.GlobalAveragePooling2D(name="gap")(base.output)
    y = layers.Dense(128, activation="relu", name="denso")(y)
    y = layers.Dropout(0.4, name="dropout")(y)
    saida = layers.Dense(1, activation="sigmoid", name="prob_covid")(y)
    return models.Model(entrada, saida, name="vgg16_transfer")


def descongelar_bloco5(modelo: tf.keras.Model) -> int:
    """Libera para treino apenas as camadas do último bloco convolucional."""
    n = 0
    for camada in modelo.layers:
        if camada.name.startswith("block5"):
            camada.trainable = True
            n += 1
    return n


ULTIMA_CONV = {"cnn_do_zero": "ultima_conv", "vgg16_transfer": "block5_conv3"}


def grad_cam(modelo: tf.keras.Model, imagem_uint8: np.ndarray) -> tuple[float, np.ndarray]:
    """Grad-CAM: mapa de calor das regiões que mais pesaram na decisão.

    Devolve (probabilidade de COVID-19, mapa 224x224 em [0, 1]).
    """
    nome = ULTIMA_CONV[modelo.name]
    grad_model = tf.keras.Model(modelo.inputs, [modelo.get_layer(nome).output, modelo.output])
    x = tf.convert_to_tensor(imagem_uint8.astype("float32")[None, ..., None])
    with tf.GradientTape() as tape:
        mapas, pred = grad_model(x, training=False)
        alvo = pred[:, 0]
    grads = tape.gradient(alvo, mapas)
    pesos = tf.reduce_mean(grads, axis=(1, 2))
    cam = tf.nn.relu(tf.reduce_sum(mapas * pesos[:, None, None, :], axis=-1))[0]
    cam = cam / (tf.reduce_max(cam) + 1e-8)
    cam = tf.image.resize(cam[..., None], (TAMANHO, TAMANHO))[..., 0].numpy()
    return float(pred[0, 0]), cam


def sobrepor_cam(imagem_uint8: np.ndarray, cam: np.ndarray, alfa: float = 0.4) -> np.ndarray:
    """Imagem RGB uint8 com o mapa de calor sobreposto (para exibir ao usuário)."""
    import matplotlib.cm as cm
    base = np.repeat(imagem_uint8[..., None], 3, axis=-1).astype(np.float32) / 255
    calor = cm.jet(cam)[..., :3]
    return (np.clip((1 - alfa) * base + alfa * calor, 0, 1) * 255).astype(np.uint8)


def metricas(y_true, prob, limiar: float = 0.5) -> dict:
    from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                                 roc_auc_score, confusion_matrix)
    y_pred = (np.asarray(prob) >= limiar).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return {
        "acuracia": accuracy_score(y_true, y_pred),
        "precisao": precision_score(y_true, y_pred, zero_division=0),
        "recall_sensibilidade": recall_score(y_true, y_pred, zero_division=0),
        "especificidade": tn / (tn + fp) if (tn + fp) else 0.0,
        "f1": f1_score(y_true, y_pred, zero_division=0),
        "f1_macro": f1_score(y_true, y_pred, average="macro", zero_division=0),
        "roc_auc": roc_auc_score(y_true, prob),
        "vp": int(tp), "fp": int(fp), "vn": int(tn), "fn": int(fn),
    }



def salvar_para_inferencia(modelo: tf.keras.Model, caminho) -> None:
    """Salva só arquitetura e pesos, sem o estado do otimizador (Adam).

    O arquivo da VGG16 cai de ~116 MB para ~59 MB, abaixo do limite de 100 MB
    por arquivo do GitHub. Para inferência (Flask, app) o otimizador não é usado.
    """
    sem_otimizador = tf.keras.Model(modelo.inputs[0], modelo.outputs[0], name=modelo.name)
    sem_otimizador.save(caminho)
