# -*- coding: utf-8 -*-
"""Prueba de aceptacion de HU-02: 10 lecturas del DHT11 en GrovePi+.
Sin f-strings: corre en Python 3.5.3 en la Raspberry Pi.
"""

import grovepi
import math
import time

PUERTO = 4
TIPO = 0  # 0 = DHT11, el azul del kit GrovePi+

for i in range(10):
    try:
        temp, hum = grovepi.dht(PUERTO, TIPO)
        if math.isnan(temp):
            print("lectura {0}: nan, se descarta".format(i))
        else:
            print("lectura {0}: {1:.1f} C, {2:.1f} %".format(i, temp, hum))
    except IOError as e:
        print("error de I2C: {0}".format(e))
    time.sleep(2)
