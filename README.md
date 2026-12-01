# Medicion de temperatura con Raspberry Pi

Proyecto del curso Metodologias de Desarrollo de Software, Universidad del Valle, 2026.

Mide temperatura con un sensor DHT11 sobre una Raspberry Pi 3B con GrovePi+,
la guarda en MariaDB y la muestra en el navegador.

## Arranque rapido en Windows, con sensor simulado

    powershell -ExecutionPolicy Bypass -File scripts\ejecutar_windows.ps1

## Arranque en la Raspberry

    cp config.ejemplo.py config.py     # y ponga la clave de la base de datos
    bash scripts/instalar_pi.sh

## Equipo

| Persona | Rol Scrum | Archivos |
| --- | --- | --- |
| 1 | Scrum Master, administra Jira | web/templates, web/static |
| 2 | Product Owner, administra Confluence | docs |
| 3 | Desarrollo, dueno del hardware | sensor.py, agente.py, scripts |
| 4 | Desarrollo, administra GitHub y la BD | db.py, sql |
| 5 | Desarrollo, servidor y API | web/app.py, web/api.py |

El plan completo de ejecucion esta en el espacio de Confluence del proyecto.
