"""
CardioIA Fase 4 - Backend Flask do Assistente Cardiológico Virtual.

Rotas
  GET  /                página web: upload da radiografia e exibição do resultado
  POST /analisar        recebe o formulário da página web
  GET  /api/saude       verificação de funcionamento (usada pelo app mobile)
  POST /api/prever      API JSON: campo multipart "imagem" -> classe, probabilidade, Grad-CAM

Execução (da raiz do repositório):
  python app/backend/app.py            # http://localhost:5000
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from PIL import UnidentifiedImageError

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "src"))
from assistente import Assistente  # noqa: E402

TAMANHO_MAX_MB = 10
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = TAMANHO_MAX_MB * 1024 * 1024
assistente = Assistente(RAIZ / "models", os.environ.get("CARDIOIA_MODELO"))


@app.after_request
def liberar_cors(resp):
    # O app mobile (Expo) chama a API de outra origem; liberamos só leitura e envio de imagem.
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return resp


def _ler_arquivo():
    arq = request.files.get("imagem")
    if arq is None or arq.filename == "":
        return None, ("Nenhuma imagem enviada. Use o campo 'imagem'.", 400)
    return arq, None


@app.get("/")
def inicio():
    return render_template("index.html", resultado=None, erro=None, meta=assistente.meta)


@app.post("/analisar")
def analisar_formulario():
    arq, erro = _ler_arquivo()
    if erro:
        return render_template("index.html", resultado=None, erro=erro[0], meta=assistente.meta), erro[1]
    try:
        resultado = assistente.analisar(arq.stream)
    except (UnidentifiedImageError, OSError, ValueError):
        return render_template("index.html", resultado=None, erro="Arquivo não reconhecido como imagem.", meta=assistente.meta), 400
    return render_template("index.html", resultado=resultado, erro=None, meta=assistente.meta, nome=arq.filename)


@app.get("/api/saude")
def saude():
    return jsonify(status="ok", modelo=assistente.nome_modelo, limiar=assistente.limiar)


@app.route("/api/prever", methods=["POST", "OPTIONS"])
def prever():
    if request.method == "OPTIONS":
        return "", 204
    arq, erro = _ler_arquivo()
    if erro:
        return jsonify(erro=erro[0]), erro[1]
    try:
        resultado = assistente.analisar(arq.stream)
    except (UnidentifiedImageError, OSError, ValueError):
        return jsonify(erro="Arquivo não reconhecido como imagem."), 400
    if request.args.get("imagens") == "0":
        resultado.pop("imagem_png_base64"); resultado.pop("gradcam_png_base64")
    return jsonify(resultado)


@app.errorhandler(413)
def muito_grande(_):
    return jsonify(erro=f"Imagem maior que {TAMANHO_MAX_MB} MB."), 413


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
