# -*- coding: utf-8 -*-
"""Pruebas unitarias del agente. No tocan la base de datos ni el hardware.
Sin f-strings: compatible con Python 3.5.3 en la Raspberry.
Correr: python -m unittest discover -s tests
"""

import os
import sys
import types
import unittest
from unittest.mock import MagicMock, patch

RAIZ = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, RAIZ)

try:
    import config  # noqa
except ImportError:
    import importlib.util
    _spec = importlib.util.spec_from_file_location(
        "config", os.path.join(RAIZ, "config.ejemplo.py"))
    config = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(config)
    sys.modules["config"] = config

try:
    import db  # noqa
except ImportError:
    _stub_db = types.ModuleType("db")
    _stub_db.guardar_medicion = MagicMock()
    sys.modules["db"] = _stub_db

import agente
import sensor


class PruebaAgente(unittest.TestCase):

    def test_lectura_valida_guarda_en_bd(self):
        dispositivo = MagicMock()
        dispositivo.leer.return_value = (24.5, 60.0)
        db_mock = MagicMock()
        db_mock.guardar_medicion.return_value = 1

        with patch.object(agente, "db", db_mock):
            resultado = agente.una_vuelta(dispositivo)

        self.assertTrue(resultado)
        db_mock.guardar_medicion.assert_called_once_with(24.5, 60.0)

    def test_sensor_con_error_descarta_sin_caer(self):
        dispositivo = MagicMock()
        dispositivo.leer.side_effect = sensor.ErrorDeLectura("nan")
        db_mock = MagicMock()

        with patch.object(agente, "db", db_mock):
            resultado = agente.una_vuelta(dispositivo)

        self.assertFalse(resultado)
        db_mock.guardar_medicion.assert_not_called()

    def test_bd_caida_no_tumba_el_agente(self):
        dispositivo = MagicMock()
        dispositivo.leer.return_value = (25.0, 55.0)
        db_mock = MagicMock()
        db_mock.guardar_medicion.side_effect = RuntimeError("sin conexion")

        with patch.object(agente, "db", db_mock):
            resultado = agente.una_vuelta(dispositivo)

        self.assertFalse(resultado)
        db_mock.guardar_medicion.assert_called_once_with(25.0, 55.0)


if __name__ == "__main__":
    unittest.main()
