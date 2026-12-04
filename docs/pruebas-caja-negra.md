# Pruebas del sistema

El sistema se prueba en dos niveles, siguiendo la piramide de Cohn del C10:

| Nivel | Que prueba | Archivos | Herramienta |
| --- | --- | --- | --- |
| Unitarias | cada pieza sola, sin hardware ni base de datos | `tests/test_sensor.py`, `tests/test_agente.py`, `tests/test_db.py`, `tests/test_api.py` | `unittest` de Python |
| Funcionales de caja negra | el sistema desde afuera, por HTTP, como lo usa el navegador | `tests/test_caja_negra.py` | `unittest` + cliente de pruebas de Flask |
| Manuales | los criterios de aceptacion sobre el sistema real | tabla de abajo | navegador, phpMyAdmin, la Raspberry |

Las automaticas corren solas en GitHub Actions en cada Pull Request y en cada
merge a `main` (`.github/workflows/pruebas.yml`). Un PR con pruebas en rojo no
se fusiona. El mismo workflow compila todo el codigo con Python 3.5, el de la
Raspberry, para atrapar f-strings antes de que lleguen a la Pi.

Para correrlas en local:

    python -m unittest discover -s tests -v

## Tecnicas de caja negra usadas

**Particion de equivalencia (PE).** Se divide cada entrada en clases que el
sistema deberia tratar igual y se prueba un valor de cada clase.

**Analisis de valores limite (VL).** Los errores se concentran en los bordes,
asi que se prueba justo debajo, en y justo encima de cada limite.

**Tabla de decision / estados (TD).** Se prueba la respuesta del sistema en cada
estado de la base de datos: arriba, caida, vacia, con datos.

### Parametro `n` de `/api/historico` (HU-08, HU-10)

| Clase | Tecnica | Entrada | Esperado |
| --- | --- | --- | --- |
| Numero valido | PE | `n=20` | 200, 20 filas |
| Sin parametro | PE | (nada) | 200, 50 filas |
| No numerico | PE invalida | `n=abc`, `n=2.5`, `n=` | 400 |
| Limite inferior | VL | `n=-5`, `n=0`, `n=1` | 1 fila |
| Limite superior | VL | `n=499`, `n=500`, `n=501` | 499, 500, 500 filas |

### Umbral de alerta de 25 grados (HU-11)

| Temperatura | Tecnica | `en_alerta` esperado |
| --- | --- | --- |
| 24.99 | VL justo debajo | `false` |
| 25.00 | VL en el limite | `false` (alerta solo al pasarlo) |
| 25.01 | VL justo encima | `true` |

### Estados de la base de datos (HU-07, HU-08, HU-09)

| Estado de la BD | `/api/salud` | `/api/actual` | `/api/estadisticas` |
| --- | --- | --- | --- |
| Arriba, con datos | 200 `ok` | 200 con los 6 campos | valores reales |
| Arriba, sin lecturas | 200 `ok` | 404 | `lecturas: 0`, el resto `null` |
| Caida | 503 `error` | error | error |

Ademas: la pagina `/` carga con el umbral y no pide nada a internet (HU-10).

## Pruebas manuales, una por criterio de aceptacion

| HU | Que se prueba | Como | Esperado |
| --- | --- | --- | --- |
| HU-01 | Repositorio listo | clonar, copiar `config.ejemplo.py` a `config.py`, `python -m py_compile *.py` | sin errores; `git push origin main` es rechazado |
| HU-02 | Sensor en la Raspberry | `python3 prueba_dht.py` | 10 lecturas entre 10 y 45 grados, sin `nan` |
| HU-03 | Sensor real alimenta la pagina | `MDS_SENSOR=real`, tapar el sensor con la mano | el valor en pantalla sube en menos de 20 s |
| HU-04 | Sensor simulado | `MDS_SENSOR=simulado`, `python -m unittest tests/test_sensor.py` | OK, valores entre 18 y 32 |
| HU-05 | Esquema | correr `sql/esquema.sql` dos veces seguidas | crea `sensor` y `medicion` sin error |
| HU-06 | Guardado | agente 60 s con intervalo de 10 s, `SELECT COUNT(*) FROM medicion` | 6 filas con fecha y valor |
| HU-07 | Estadisticas del dia | comparar `/api/estadisticas` con la consulta 3 de `sql/consultas.sql` en phpMyAdmin | los 4 valores coinciden |
| HU-08 | API JSON | `curl http://IP:5000/api/actual`, `/api/historico?n=20`, `/api/salud` | JSON con temperatura y fecha; 20 filas; `ok` |
| HU-09 | Temperatura actual | abrir `http://IP:5000` desde otro equipo | se ve el valor y los segundos; cambia solo cada 5 s |
| HU-10 | Grafica | abrir la pagina con la Raspberry sin internet | se dibujan las ultimas 50 lecturas |
| HU-11 | Alerta | subir la temperatura por encima de 25 | el valor se pone rojo y sale el aviso; al bajar, vuelve a normal |
| HU-12 | Entrega | revisar Confluence y la pestana Releases | 9 paginas y el Release publicado |
| Respaldo | Respaldo y restauracion | `scripts/respaldo.sh`, borrar una fila, restaurar | la fila vuelve |

Los resultados (fecha, quien, que paso) se anotan en la pagina "Pruebas
manuales" de Confluence.
