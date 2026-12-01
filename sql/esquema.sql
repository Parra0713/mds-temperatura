-- Esquema de la base de datos del proyecto MDS 2026
-- Corre igual en MariaDB (Raspberry) y en MySQL (XAMPP de Windows)

DROP TABLE IF EXISTS medicion;
DROP TABLE IF EXISTS sensor;

CREATE TABLE sensor (
  id        INT(11)     NOT NULL AUTO_INCREMENT,
  nombre    VARCHAR(60) NOT NULL,
  ubicacion VARCHAR(60) NOT NULL,
  tipo      VARCHAR(20) NOT NULL,
  puerto    INT(11)     NULL,
  activo    TINYINT(1)  NOT NULL DEFAULT 1,
  PRIMARY KEY (id)
);

CREATE TABLE medicion (
  id          INT(11)      NOT NULL AUTO_INCREMENT,
  sensor_id   INT(11)      NOT NULL,
  temperatura DECIMAL(5,2) NOT NULL,
  humedad     DECIMAL(5,2) NULL,
  tomada_en   DATETIME     NOT NULL,
  PRIMARY KEY (id),
  FOREIGN KEY (sensor_id) REFERENCES sensor(id)
);

-- Sin este indice, la consulta del historico recorre la tabla completa
CREATE INDEX idx_medicion_tomada_en ON medicion (tomada_en);

-- El sensor del proyecto, insertado una sola vez
INSERT INTO sensor (id, nombre, ubicacion, tipo, puerto, activo)
VALUES (1, 'DHT11 principal', 'Laboratorio', 'DHT11', 4, 1);
