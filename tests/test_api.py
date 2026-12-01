# -*- coding: utf-8 -*-
"""Pruebas de la API sin base de datos real. Dueno: Persona 5.

Correr: python -m unittest discover -s tests
Sin f-strings: corre en Python 3.5.3.
"""
import os
import sys
import types
import unittest

RAIZ = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "web"))

# Si no hay config.py local, usamos la plantilla
try:
    import config  # noqa
except ImportError:
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "config", os.path.join(RAIZ, "config.ejemplo.py"))
    config = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(config)
    sys.modules["config"] = config

# db falso: la API se prueba sin MariaDB (piramide de Cohn, C10)
db_falso = types.ModuleType("db")
db_falso.ESTADO = {"caida": False, "vacia": False}


def _conectar():
    if db_falso.ESTADO["caida"]:
        raise Exception("base caida")

    class Conexion(object):
        def close(self):
            pass
    return Conexion()


def _ultima():
    if db_falso.ESTADO["vacia"]:
        return None
    return {"temperatura": 26.5, "humedad": 60.0,
            "tomada_en": "2026-11-27 19:04:11", "sensor": "DHT11 principal"}


def _hist(cuantas=50):
    return [{"temperatura": 24.0, "tomada_en": "2026-11-27 19:00:00"}
            for _ in range(max(1, min(int(cuantas), 500)))]


db_falso.conectar = _conectar
db_falso.ultima_medicion = _ultima
db_falso.historico = _hist
db_falso.estadisticas_de_hoy = lambda: {
    "lecturas": 120, "minima": 22.1, "maxima": 27.9, "promedio": 24.8}
sys.modules["db"] = db_falso

from api import api  # noqa: E402
from flask import Flask  # noqa: E402


class PruebaApi(unittest.TestCase):
    def setUp(self):
        db_falso.ESTADO.update({"caida": False, "vacia": False})
        app = Flask(__name__)
        app.register_blueprint(api)
        self.cliente = app.test_client()

    def test_salud_ok(self):
        r = self.cliente.get("/api/salud")
        self.assertEqual(r.status_code, 200)

    def test_salud_con_base_caida_da_503(self):
        db_falso.ESTADO["caida"] = True
        self.assertEqual(self.cliente.get("/api/salud").status_code, 503)

    def test_actual_trae_umbral_y_alerta(self):
        d = self.cliente.get("/api/actual").get_json()
        self.assertEqual(d["temperatura"], 26.5)
        self.assertTrue(d["en_alerta"])
        self.assertIn("umbral", d)

    def test_actual_sin_datos_da_404(self):
        db_falso.ESTADO["vacia"] = True
        self.assertEqual(self.cliente.get("/api/actual").status_code, 404)

    def test_historico_devuelve_n_filas(self):
        d = self.cliente.get("/api/historico?n=20").get_json()
        self.assertEqual(len(d["datos"]), 20)

    def test_historico_n_invalido_da_400(self):
        r = self.cliente.get("/api/historico?n=abc")
        self.assertEqual(r.status_code, 400)

    def test_estadisticas(self):
        d = self.cliente.get("/api/estadisticas").get_json()
        self.assertEqual(d["lecturas"], 120)


if __name__ == "__main__":
    unittest.main()
