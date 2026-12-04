# Medicion de temperatura con Raspberry Pi

Proyecto del curso Metodologias de Desarrollo de Software, Universidad del Valle, 2026.

Mide temperatura y humedad con un sensor DHT11 sobre una Raspberry Pi 3B con
GrovePi+, la guarda en MariaDB y la muestra en el navegador.

## Arranque rapido en Windows, con sensor simulado

    powershell -ExecutionPolicy Bypass -File scripts\ejecutar_windows.ps1

## Arranque en la Raspberry

    cp config.ejemplo.py config.py     # y ponga la clave de la base de datos
    bash scripts/instalar_pi.sh

## Hardware

| Componente | Detalle |
| --- | --- |
| Raspberry Pi 3 Model B | Raspbian for Robots (Debian Stretch, Python 3.5.3) |
| GrovePi+ | sobre los 40 pines GPIO; habla con la Pi por I2C |
| Grove Temperature and Humidity Sensor (DHT11) | puerto digital D4 |
| Fuente | 5 V, 2,5 A o mas |

## Arquitectura cliente-servidor

Las tres capas corren en la misma Raspberry; los clientes son navegadores de la red.

    sensor DHT11 -> agente.py -> MariaDB <- db.py <- web/api.py (Flask) <- navegador
                    (servicio)                       (servicio, puerto 5000)

- `agente.py` lee el sensor cada 10 s y guarda la lectura. Si un dato sale mal, lo descarta y sigue.
- `web/app.py` sirve la pagina y la API JSON. Si el agente se cae, la pagina sigue mostrando lo ultimo.
- Solo `db.py` habla con la base de datos.

## API JSON

| Ruta | Devuelve |
| --- | --- |
| `GET /api/salud` | `{"estado": "ok", "base_de_datos": "ok"}`; 503 si la base no responde |
| `GET /api/actual` | `{"temperatura", "humedad", "tomada_en", "sensor", "umbral", "en_alerta"}`; 404 si no hay datos |
| `GET /api/historico?n=50` | `{"datos": [{"temperatura", "tomada_en"}, ...]}`, de 1 a 500 filas; 400 si `n` no es numero |
| `GET /api/estadisticas` | `{"lecturas", "minima", "maxima", "promedio"}` del dia de hoy |

## Base de datos

Dos tablas en tercera forma normal: `sensor` 1:N `medicion`. El esquema esta en
`sql/esquema.sql`, las consultas de ejemplo en `sql/consultas.sql` y el
respaldo diario en `scripts/respaldo.sh`.

![Modelo entidad-relacion](docs/diagrama-er.png)

## Pruebas

    python -m unittest discover -s tests -v

Pruebas unitarias y funcionales de caja negra (particion de equivalencia,
valores limite y estados). Corren solas en GitHub Actions en cada Pull Request.
Detalle en [docs/pruebas-caja-negra.md](docs/pruebas-caja-negra.md).

## Flujo de trabajo

Una rama por historia con la clave de Jira (`MED-numero-descripcion`), Pull
Request con una aprobacion y las pruebas en verde, y squash and merge a `main`,
que esta protegida.

## Equipo

| Persona | Rol Scrum | Archivos |
| --- | --- | --- |
| 1 | Scrum Master, administra Jira | web/templates, web/static |
| 2 | Product Owner, administra Confluence | docs |
| 3 | Desarrollo, dueno del hardware | sensor.py, agente.py, scripts |
| 4 | Desarrollo, administra GitHub y la BD | db.py, sql, scripts/respaldo.sh, .github |
| 5 | Desarrollo, servidor y API | web/app.py, web/api.py |

El plan completo de ejecucion esta en el espacio de Confluence del proyecto.
