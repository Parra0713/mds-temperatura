#!/bin/bash
# Instalacion completa en la Raspberry, un solo comando.
#   bash scripts/instalar_pi.sh
# Solo usa apt: nada de pip, que no funciona con el Python 3.5 de esta imagen.
set -e

echo "== 1. Repositorio historico de Debian Stretch =="
sudo sh -c 'echo "deb http://archive.debian.org/debian stretch main" > /etc/apt/sources.list'
sudo apt-get update --allow-releaseinfo-change

echo "== 2. Paquetes =="
sudo apt-get install -y mariadb-server python3-mysqldb python3-flask

echo "== 3. Comprobando que todo importa =="
python3 -c "import MySQLdb; print('  MySQLdb ok')"
python3 -c "import flask; print('  flask ' + flask.__version__)"
python3 -c "import grovepi; print('  grovepi ok')" || echo "  AVISO: grovepi no esta"

echo "== 4. Base de datos =="
if [ ! -f config.py ]; then
    echo "  ERROR: falta config.py. Copie config.ejemplo.py a config.py."
    exit 1
fi
echo "  Corra a mano, una sola vez:"
echo "    sudo mysql -u root -p -h localhost < sql/crear_usuario.sql"
echo "    mysql -u mds_user -p mds_temperatura < sql/esquema.sql"

echo "== 5. Servicios =="
sudo cp scripts/mds-agente.service scripts/mds-web.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable mds-agente mds-web
sudo systemctl restart mds-agente mds-web
sudo systemctl --no-pager status mds-agente | head -5

echo ""
echo "Listo. Abra http://$(hostname -I | awk '{print $1}'):5000 desde la red."
