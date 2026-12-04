# -*- coding: utf-8 -*-
"""Pruebas de db.py sin base de datos real. Dueno: Persona 4.

Reemplazan el driver (pymysql o MySQLdb) por uno falso, asi que corren
sin MariaDB, sin XAMPP y sin pip install.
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

# test_api.py pone un db falso en sys.modules["db"]: cargamos el real
# directamente desde el archivo, con otro nombre, para no chocar con el.
spec = importlib.util.spec_from_file_location(
    "db_real", os.path.join(RAIZ, "db.py"))
db = importlib.util.module_from_spec(spec)
spec.loader.exec_module(db)


class CursorFalso(object):
    def __init__(self, motor):
        self.motor = motor
        self.lastrowid = 7

    def execute(self, sql, parametros=None):
        self.motor.consultas.append((sql, parametros))

    def fetchone(self):
        return self.motor.fila

    def fetchall(self):
        return self.motor.filas


class ConexionFalsa(object):
    def __init__(self, motor):
        self.motor = motor

    def cursor(self):
        return CursorFalso(self.motor)

    def commit(self):
        self.motor.commits += 1

    def close(self):
        self.motor.cerradas += 1


class MotorFalso(object):
    """Hace las veces de pymysql/MySQLdb y recuerda lo que le pidieron."""

    def __init__(self):
        self.consultas = []
        self.commits = 0
        self.cerradas = 0
        self.fila = None
        self.filas = []

    def connect(self, **parametros):
        self.parametros = parametros
        return ConexionFalsa(self)


class PruebaDb(unittest.TestCase):

    def setUp(self):
        self.motor = MotorFalso()
        self.motor_original = db.motor
        db.motor = self.motor

    def tearDown(self):
        db.motor = self.motor_original

    def test_conectar_usa_passwd_y_db(self):
        db.conectar()
        self.assertIn("passwd", self.motor.parametros)
        self.assertIn("db", self.motor.parametros)

    def test_guardar_medicion_hace_commit_y_cierra(self):
        nuevo_id = db.guardar_medicion(24.5, 60.0)
        self.assertEqual(nuevo_id, 7)
        self.assertEqual(self.motor.commits, 1)
        self.assertEqual(self.motor.cerradas, 1)
        sql, parametros = self.motor.consultas[0]
        self.assertIn("%s", sql)
        self.assertEqual(parametros, (config.SENSOR_ID, 24.5, 60.0))

    def test_historico_limita_a_500_y_ordena(self):
        self.motor.filas = [
            (Decimal("25.00"), datetime.datetime(2026, 12, 2, 10, 0, 20)),
            (Decimal("24.00"), datetime.datetime(2026, 12, 2, 10, 0, 10)),
        ]
        lista = db.historico(999999)
        self.assertEqual(self.motor.consultas[0][1][1], 500)
        self.assertEqual(lista[0]["tomada_en"], "2026-12-02 10:00:10")
        self.assertEqual(lista[1]["temperatura"], 25.0)

    def test_estadisticas_sin_lecturas_devuelve_nulos(self):
        self.motor.fila = (0, None, None, None)
        datos = db.estadisticas_de_hoy()
        self.assertEqual(datos["lecturas"], 0)
        self.assertIsNone(datos["promedio"])

    def test_estadisticas_redondea_el_promedio(self):
        # Lo que devuelve MariaDB: COUNT entero, MIN/MAX/AVG en Decimal
        self.motor.fila = (3, Decimal("22.10"), Decimal("27.90"),
                           Decimal("24.833333"))
        datos = db.estadisticas_de_hoy()
        self.assertEqual(datos, {"lecturas": 3, "minima": 22.1,
                                 "maxima": 27.9, "promedio": 24.83})
        self.assertIn("CURDATE()", self.motor.consultas[0][0])
        self.assertEqual(self.motor.cerradas, 1)


if __name__ == "__main__":
    unittest.main()
