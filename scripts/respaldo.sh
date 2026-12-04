#!/bin/bash
# Respaldo de la base de datos del proyecto MDS. Dueno: Persona 4.
#
#   export MDS_DB_PASS='laclave'
#   ./scripts/respaldo.sh
#
# Todos los dias a medianoche (crontab -e):
#   0 0 * * * MDS_DB_PASS='laclave' /home/pi/mds-temperatura/scripts/respaldo.sh
#
# Restaurar un respaldo:
#   mysql -u mds_user -p mds_temperatura < /home/pi/respaldos/mds_2026-12-02_1930.sql
#
# Los .sql de respaldo NO van al repositorio: estan en .gitignore.
set -e

if [ -z "$MDS_DB_PASS" ]; then
  echo "ERROR: falta la variable MDS_DB_PASS con la clave de mds_user."
  exit 1
fi

CARPETA=/home/pi/respaldos
mkdir -p "$CARPETA"
FECHA=$(date +%Y-%m-%d_%H%M)

mysqldump -u mds_user -p"$MDS_DB_PASS" mds_temperatura > "$CARPETA/mds_$FECHA.sql"

# Borra los respaldos de mas de 7 dias
find "$CARPETA" -name 'mds_*.sql' -mtime +7 -delete

echo "respaldo guardado en $CARPETA/mds_$FECHA.sql"
