# -*- coding: utf-8 -*-
"""Agente: lee el sensor cada N segundos y guarda en la base de datos.
Dueno: Persona 3. Este es el programa que corre como servicio en la Raspberry.
"""

import logging
import time

import config
import db
import sensor

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger("agente")


def una_vuelta(dispositivo):
    """Una lectura y su guardado. Devuelve True si guardo algo."""
    try:
        temperatura, humedad = dispositivo.leer()
    except sensor.ErrorDeLectura as e:
        log.warning("lectura descartada: %s", e)
        return False
    try:
        fila = db.guardar_medicion(temperatura, humedad)
    except Exception as e:
        log.error("no se pudo guardar en la base de datos: %s", e)
        return False
    log.info("guardada fila %s: %.2f C", fila, temperatura)
    return True


def main():
    dispositivo = sensor.crear_sensor(puerto=config.SENSOR_PUERTO)
    log.info("agente iniciado en modo %s, cada %s s",
             sensor.MODO, config.INTERVALO_SEGUNDOS)
    while True:
        una_vuelta(dispositivo)
        time.sleep(config.INTERVALO_SEGUNDOS)


if __name__ == "__main__":
    main()
