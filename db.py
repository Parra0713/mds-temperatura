# -*- coding: utf-8 -*-
"""Acceso a la base de datos. Duenio: Persona 4.

Nadie mas importa pymysql ni MySQLdb: todo pasa por aqui.
En la Raspberry existe MySQLdb (paquete python3-mysqldb de apt).
En Windows existe pymysql (pip install pymysql).
Los dos aceptan los parametros passwd= y db=, asi que el codigo es uno solo.
"""

import config

try:
    import pymysql as motor
except ImportError:
    import MySQLdb as motor


def conectar():
    return motor.connect(
        host=config.DB_HOST,
        user=config.DB_USER,
        passwd=config.DB_PASS,
        db=config.DB_NOMBRE,
    )


def guardar_medicion(temperatura, humedad, sensor_id=None):
    """Inserta una lectura. Devuelve el id de la fila nueva."""
    if sensor_id is None:
        sensor_id = config.SENSOR_ID
    conexion = conectar()
    try:
        cursor = conexion.cursor()
        cursor.execute(
            "INSERT INTO medicion (sensor_id, temperatura, humedad, tomada_en) "
            "VALUES (%s, %s, %s, NOW())",
            (sensor_id, temperatura, humedad),
        )
        conexion.commit()
        return cursor.lastrowid
    finally:
        conexion.close()


def ultima_medicion():
    """Devuelve un diccionario con la lectura mas reciente, o None."""
    conexion = conectar()
    try:
        cursor = conexion.cursor()
        cursor.execute(
            "SELECT m.temperatura, m.humedad, m.tomada_en, s.nombre "
            "FROM medicion m INNER JOIN sensor s ON m.sensor_id = s.id "
            "ORDER BY m.tomada_en DESC LIMIT 1"
        )
        fila = cursor.fetchone()
    finally:
        conexion.close()
    if fila is None:
        return None
    return {
        "temperatura": float(fila[0]),
        "humedad": None if fila[1] is None else float(fila[1]),
        "tomada_en": fila[2].strftime("%Y-%m-%d %H:%M:%S"),
        "sensor": fila[3],
    }


def historico(cuantas=50):
    """Devuelve las ultimas lecturas, de la mas antigua a la mas nueva."""
    cuantas = max(1, min(int(cuantas), 500))
    conexion = conectar()
    try:
        cursor = conexion.cursor()
        cursor.execute(
            "SELECT temperatura, tomada_en FROM medicion "
            "WHERE sensor_id = %s ORDER BY tomada_en DESC LIMIT %s",
            (config.SENSOR_ID, cuantas),
        )
        filas = cursor.fetchall()
    finally:
        conexion.close()
    lista = []
    for temperatura, tomada_en in filas:
        lista.append({
            "temperatura": float(temperatura),
            "tomada_en": tomada_en.strftime("%Y-%m-%d %H:%M:%S"),
        })
    lista.reverse()
    return lista


def estadisticas_de_hoy():
    """Cuenta, minimo, maximo y promedio del dia de hoy."""
    conexion = conectar()
    try:
        cursor = conexion.cursor()
        cursor.execute(
            "SELECT COUNT(*), MIN(temperatura), MAX(temperatura), AVG(temperatura) "
            "FROM medicion WHERE sensor_id = %s AND DATE(tomada_en) = CURDATE()",
            (config.SENSOR_ID,),
        )
        fila = cursor.fetchone()
    finally:
        conexion.close()
    if fila is None or fila[0] == 0:
        return {"lecturas": 0, "minima": None, "maxima": None, "promedio": None}
    return {
        "lecturas": int(fila[0]),
        "minima": float(fila[1]),
        "maxima": float(fila[2]),
        "promedio": round(float(fila[3]), 2),
    }
