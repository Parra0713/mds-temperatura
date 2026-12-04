# -*- coding: utf-8 -*-
"""Pruebas funcionales de caja negra del sistema. Dueno: Persona 4.

Prueban el sistema desde afuera, por HTTP, como lo usa el navegador: piden
una URL y miran la respuesta, sin mirar como esta hecho por dentro.
Corren db.py real con un driver falso, asi que no necesitan MariaDB.

Tecnicas (ver docs/pruebas-caja-negra.md):
  PE = particion de equivalencia
  VL = analisis de valores limite
  TD = tabla de decision / estados del sistema

Correr: python -m unittest discover -s tests
Sin f-strings: corre en Python 3.5.3.
"""
import datetime
import importlib.util
import os
import sys
import types
import unittest
from decimal import Decimal

RAIZ = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "web"))

# Si no hay config.py local, usamos la plantilla
try:
    import config  # noqa
except ImportError:
    spec = importlib.util.spec_from_file_location(
        "config", os.path.join(RAIZ, "config.ejemplo.py"))
    config = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(config)
    sys.modules["config"] = config

# Si no hay ningun driver instalado, db.py necesita uno para importarse
try:
    import pymysql  # noqa
except ImportError:
    try:
        import MySQLdb  # noqa
    except ImportError:
        sys.modules["pymysql"] = types.ModuleType("pymysql")

# db.py real, cargado con otro nombre: test_api.py deja uno falso en "db"
spec = importlib.util.spec_from_file_location(
    "db_caja_negra", os.path.join(RAIZ, "db.py"))
db = importlib.util.module_from_spec(spec)
spec.loader.exec_module(db)

import api as modulo_api  # noqa: E402
import app as modulo_app  # noqa: E402

HORA = datetime.datetime(2026, 12, 4, 8, 0, 0)


class BaseFalsa(object):
    """Hace las veces de MariaDB: responde segun lo que se le configure."""

    def __init__(self):
        self.caida = False
        self.ultima = None
        self.estadisticas = (0, None, None, None)

    # --- lo que db.py espera del driver ---
    def connect(self, **parametros):
        if self.caida:
            raise Exception("no se pudo conectar a la base de datos")
        return self

    def cursor(self):
        return self

    def execute(self, sql, parametros=None):
        self.sql = sql
        self.parametros = parametros

    def fetchone(self):
        if "COUNT(*)" in self.sql:
            return self.estadisticas
        return self.ultima

    def fetchall(self):
        # Devuelve tantas filas como pide el LIMIT de la consulta
        cuantas = self.parametros[1]
        return [(Decimal("24.00"), HORA - datetime.timedelta(seconds=10 * i))
                for i in range(cuantas)]

    def commit(self):
        pass

    def close(self):
        pass


class PruebaCajaNegra(unittest.TestCase):

    def setUp(self):
        self.base = BaseFalsa()
        self.motor_original = db.motor
        self.db_original = modulo_api.db
        db.motor = self.base
        modulo_api.db = db
        self.cliente = modulo_app.app.test_client()

    def tearDown(self):
        db.motor = self.motor_original
        modulo_api.db = self.db_original

    def con_temperatura(self, valor):
        self.base.ultima = (Decimal(valor), Decimal("60.00"), HORA,
                            "DHT11 principal")
        return self.cliente.get("/api/actual").get_json()

    def filas_historico(self, consulta):
        r = self.cliente.get("/api/historico" + consulta)
        return r.status_code, r.get_json()

    # --- HU-08 /api/historico?n= : PE y VL sobre el parametro n ---

    def test_n_valido_devuelve_n_filas(self):           # PE valida
        codigo, d = self.filas_historico("?n=20")
        self.assertEqual(codigo, 200)
        self.assertEqual(len(d["datos"]), 20)

    def test_sin_n_devuelve_50(self):                   # PE valor por defecto
        codigo, d = self.filas_historico("")
        self.assertEqual(len(d["datos"]), 50)

    def test_limite_inferior(self):                     # VL 0, 1 y negativo
        for n, esperado in (("0", 1), ("1", 1), ("-5", 1)):
            codigo, d = self.filas_historico("?n=" + n)
            self.assertEqual(len(d["datos"]), esperado, "n=" + n)

    def test_limite_superior(self):                     # VL 499, 500, 501
        for n, esperado in (("499", 499), ("500", 500), ("501", 500)):
            codigo, d = self.filas_historico("?n=" + n)
            self.assertEqual(len(d["datos"]), esperado, "n=" + n)

    def test_n_no_numerico_da_400(self):                # PE invalida
        for n in ("abc", "2.5", ""):
            codigo, d = self.filas_historico("?n=" + n)
            self.assertEqual(codigo, 400, "n=" + n)

    def test_historico_va_del_mas_viejo_al_mas_nuevo(self):
        codigo, d = self.filas_historico("?n=3")
        fechas = [p["tomada_en"] for p in d["datos"]]
        self.assertEqual(fechas, sorted(fechas))

    # --- HU-11 umbral de 25 grados: VL alrededor del umbral ---

    def test_justo_debajo_del_umbral_no_alerta(self):   # VL 24.99
        self.assertFalse(self.con_temperatura("24.99")["en_alerta"])

    def test_en_el_umbral_no_alerta(self):              # VL 25.00
        self.assertFalse(self.con_temperatura("25.00")["en_alerta"])

    def test_justo_encima_del_umbral_alerta(self):      # VL 25.01
        self.assertTrue(self.con_temperatura("25.01")["en_alerta"])

    def test_actual_trae_los_campos_del_contrato(self):  # HU-09
        d = self.con_temperatura("26.50")
        for campo in ("temperatura", "humedad", "tomada_en", "sensor",
                      "umbral", "en_alerta"):
            self.assertIn(campo, d)
        self.assertEqual(d["tomada_en"], "2026-12-04 08:00:00")

    # --- Estados del sistema: TD ---

    def test_base_caida_salud_da_503(self):
        self.base.caida = True
        r = self.cliente.get("/api/salud")
        self.assertEqual(r.status_code, 503)
        self.assertEqual(r.get_json()["base_de_datos"], "error")

    def test_base_arriba_salud_da_ok(self):
        r = self.cliente.get("/api/salud")
        self.assertEqual(r.get_json(), {"estado": "ok", "base_de_datos": "ok"})

    def test_base_vacia_actual_da_404(self):
        self.assertEqual(self.cliente.get("/api/actual").status_code, 404)

    def test_estadisticas_sin_lecturas_de_hoy(self):    # HU-07
        d = self.cliente.get("/api/estadisticas").get_json()
        self.assertEqual(d, {"lecturas": 0, "minima": None,
                             "maxima": None, "promedio": None})

    def test_estadisticas_con_lecturas(self):           # HU-07
        self.base.estadisticas = (3, Decimal("22.10"), Decimal("27.90"),
                                  Decimal("24.8333"))
        d = self.cliente.get("/api/estadisticas").get_json()
        self.assertEqual(d, {"lecturas": 3, "minima": 22.1,
                             "maxima": 27.9, "promedio": 24.83})

    # --- HU-09 la pagina ---

    def test_pagina_principal_carga_con_el_umbral(self):
        r = self.cliente.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"25.0", r.data)
        self.assertIn(b"grafica", r.data)

    def test_pagina_no_usa_cdn(self):                   # HU-10 sin internet
        html = self.cliente.get("/").data
        self.assertNotIn(b"https://", html)
        self.assertNotIn(b"http://", html)


if __name__ == "__main__":
    unittest.main()
