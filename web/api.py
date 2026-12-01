# -*- coding: utf-8 -*-
"""API JSON del sistema. Dueno: Persona 5.

Un Blueprint de Flask, que existe igual en Flask 0.12 (Raspberry) y en 3.1
(Windows). Sin f-strings: corre en Python 3.5.3.
"""
import sys
import os

from flask import Blueprint, jsonify, request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
import db

api = Blueprint("api", __name__)


@api.route("/api/salud")
def salud():
    """Dice si el servidor y la base de datos responden."""
    try:
        conexion = db.conectar()
        conexion.close()
        return jsonify({"estado": "ok", "base_de_datos": "ok"})
    except Exception as e:
        return jsonify({"estado": "ok", "base_de_datos": "error",
                        "detalle": str(e)}), 503


@api.route("/api/actual")
def actual():
    """La ultima lectura guardada."""
    medicion = db.ultima_medicion()
    if medicion is None:
        return jsonify({"error": "todavia no hay mediciones"}), 404
    medicion["umbral"] = config.UMBRAL_ALERTA
    medicion["en_alerta"] = medicion["temperatura"] > config.UMBRAL_ALERTA
    return jsonify(medicion)


@api.route("/api/historico")
def hist():
    """Las ultimas n lecturas. Por defecto 50."""
    try:
        cuantas = int(request.args.get("n", 50))
    except ValueError:
        return jsonify({"error": "el parametro n debe ser un numero"}), 400
    return jsonify({"datos": db.historico(cuantas)})


@api.route("/api/estadisticas")
def estadisticas():
    """Minimo, maximo y promedio del dia."""
    return jsonify(db.estadisticas_de_hoy())
