-- Corre una sola vez, como root:  sudo mysql -u root -p -h localhost < sql/crear_usuario.sql
CREATE DATABASE IF NOT EXISTS mds_temperatura CHARACTER SET utf8;
CREATE USER IF NOT EXISTS 'mds_user'@'localhost' IDENTIFIED BY 'ponganunaclave';
GRANT ALL PRIVILEGES ON mds_temperatura.* TO 'mds_user'@'localhost';
FLUSH PRIVILEGES;
