# -*- coding: utf-8 -*-
"""Pruebas unitarias del sensor. No tocan la base de datos ni el hardware,
como pide la piramide de Cohn del C10.
Correr: python -m unittest discover -s tests
"""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import sensor


class PruebaSensorSimulado(unittest.TestCase):

    def setUp(self):
        self.sensor = sensor.SensorSimulado()

    def test_devuelve_dos_valores(self):
        lectura = self.sensor.leer()
        self.assertEqual(len(lectura), 2)

    def test_temperatura_en_rango_creible(self):
        for i in range(50):
            temperatura, humedad = self.sensor.leer()
            self.assertTrue(
                18.0 <= temperatura <= 32.0,
                "temperatura fuera de rango: {0}".format(temperatura),
            )
            self.assertFalse(math.isnan(temperatura))

    def test_dos_decimales(self):
        temperatura, humedad = self.sensor.leer()
        self.assertEqual(temperatura, round(temperatura, 2))


class PruebaFabrica(unittest.TestCase):

    def test_modo_desconocido_cae_en_simulado(self):
        sensor.MODO = "cualquier_cosa"
        self.assertIsInstance(sensor.crear_sensor(), sensor.SensorSimulado)
        sensor.MODO = "simulado"


if __name__ == "__main__":
    unittest.main()
