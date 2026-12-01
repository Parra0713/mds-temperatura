# -*- coding: utf-8 -*-
"""Lectura de temperatura. Dueno: Persona 3.

Tres modos, elegidos con la variable de entorno MDS_SENSOR:
    simulado -> valores inventados, para trabajar sin la Raspberry (por defecto)
    real     -> sensor DHT11 sobre la tarjeta GrovePi+
    interno  -> sensor termico del procesador de la Raspberry (plan B1)

Sin f-strings: este archivo corre en Python 3.5.3 en la Raspberry.
"""

import math
import os
import random
import time

MODO = os.environ.get("MDS_SENSOR", "simulado")


class ErrorDeLectura(Exception):
    """La lectura fallo y hay que descartarla, sin tumbar el programa."""
    pass


class SensorSimulado(object):
    """Genera una curva suave entre 18 y 32 grados, con ruido."""

    def __init__(self, base=24.0, amplitud=4.0, periodo=120.0):
        self.base = base
        self.amplitud = amplitud
        self.periodo = periodo
        self.inicio = time.time()

    def leer(self):
        transcurrido = time.time() - self.inicio
        onda = math.sin(2 * math.pi * transcurrido / self.periodo)
        temperatura = self.base + self.amplitud * onda + random.uniform(-0.3, 0.3)
        humedad = 55.0 + 10.0 * onda + random.uniform(-1.0, 1.0)
        return (round(temperatura, 2), round(humedad, 2))


class SensorReal(object):
    """DHT11 azul del kit GrovePi+. Tipo 0 = DHT11."""

    def __init__(self, puerto=4, tipo=0):
        self.puerto = puerto
        self.tipo = tipo
        import grovepi
        self.grovepi = grovepi

    def leer(self):
        try:
            temperatura, humedad = self.grovepi.dht(self.puerto, self.tipo)
        except IOError as e:
            raise ErrorDeLectura("fallo el bus I2C: {0}".format(e))
        if temperatura is None or math.isnan(temperatura):
            raise ErrorDeLectura("el sensor devolvio nan")
        if temperatura < -10 or temperatura > 70:
            raise ErrorDeLectura("valor fuera de rango: {0}".format(temperatura))
        if humedad is None or math.isnan(humedad):
            humedad = None
        else:
            humedad = round(humedad, 2)
        return (round(temperatura, 2), humedad)


class SensorInterno(object):
    """Sensor termico del procesador. No necesita GrovePi ni cables."""

    RUTA = "/sys/class/thermal/thermal_zone0/temp"

    def leer(self):
        try:
            archivo = open(self.RUTA)
            try:
                crudo = archivo.read().strip()
            finally:
                archivo.close()
            valor = int(crudo)
        except (IOError, ValueError) as e:
            raise ErrorDeLectura("no se pudo leer {0}: {1}".format(self.RUTA, e))
        return (round(valor / 1000.0, 2), None)


def crear_sensor(puerto=4):
    """Devuelve el sensor que corresponde al modo activo."""
    if MODO == "real":
        return SensorReal(puerto=puerto)
    if MODO == "interno":
        return SensorInterno()
    return SensorSimulado()
