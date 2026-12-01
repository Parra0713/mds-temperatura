-- 1. La lectura mas reciente, para HU-09
SELECT m.temperatura, m.humedad, m.tomada_en, s.nombre
FROM medicion m
INNER JOIN sensor s ON m.sensor_id = s.id
ORDER BY m.tomada_en DESC
LIMIT 1;

-- 2. Las ultimas 50 lecturas para la grafica, HU-10
SELECT temperatura, tomada_en
FROM medicion
WHERE sensor_id = 1
ORDER BY tomada_en DESC
LIMIT 50;

-- 3. Minimo, maximo y promedio del dia, HU-07
SELECT COUNT(*)        AS lecturas,
       MIN(temperatura) AS minima,
       MAX(temperatura) AS maxima,
       AVG(temperatura) AS promedio
FROM medicion
WHERE sensor_id = 1
  AND DATE(tomada_en) = CURDATE();

-- 4. Promedio por hora, util para explicar la grafica en la demo
SELECT HOUR(tomada_en) AS hora,
       ROUND(AVG(temperatura), 2) AS promedio
FROM medicion
WHERE DATE(tomada_en) = CURDATE()
GROUP BY HOUR(tomada_en)
ORDER BY hora;

-- 5. Lecturas por encima del umbral, HU-11
SELECT tomada_en, temperatura
FROM medicion
WHERE temperatura > 25.00
ORDER BY tomada_en DESC;

-- 6. Buscar sensores por nombre parcial, el LIKE que ensena el C07
SELECT * FROM sensor WHERE nombre LIKE 'DHT%';
