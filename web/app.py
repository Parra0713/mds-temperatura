# -*- coding: utf-8 -*-
"""Servidor web del sistema. Dueno: Persona 5.

Corre en la Raspberry con Flask 0.12 (apt) y en Windows con Flask 3.1 (pip).
Usa solo Flask, Blueprint, jsonify, render_template y request: lo que existe
en las dos versiones.

    python3 web/app.py
"""
import sys
import os

from flask import Flask, render_template

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
from api import api

app = Flask(__name__)
app.register_blueprint(api)


@app.route("/")
def inicio():
    return render_template("index.html", umbral=config.UMBRAL_ALERTA)


if __name__ == "__main__":
    # host 0.0.0.0 para que los demas equipos de la red puedan entrar
    app.run(host="0.0.0.0", port=config.PUERTO_WEB, debug=False)
