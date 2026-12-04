// Frontend del sistema. Dueno: Persona 1.
// Sin librerias externas y sin CDN: la Raspberry puede no tener salida a internet.

var UMBRAL = null;
var ultimaFecha = null;

function porId(id) { return document.getElementById(id); }

function pedir(ruta, alLlegar) {
  var x = new XMLHttpRequest();
  x.open("GET", ruta, true);
  x.onreadystatechange = function () {
    if (x.readyState !== 4) { return; }
    if (x.status >= 200 && x.status < 300) {
      alLlegar(JSON.parse(x.responseText));
      porId("estado").textContent = "Conectado";
    } else {
      porId("estado").textContent = "Sin datos del servidor (codigo " + x.status + ")";
    }
  };
  x.send();
}

function pintarActual(d) {
  UMBRAL = d.umbral;
  porId("temperatura").textContent = d.temperatura.toFixed(1);
  porId("humedad").textContent = (d.humedad === null ? "n/d" : d.humedad.toFixed(0));
  porId("sensor").textContent = d.sensor;
  ultimaFecha = d.tomada_en;
  porId("tarjeta").className = "tarjeta" + (d.en_alerta ? " caliente" : "");
  porId("alerta").className = "alerta" + (d.en_alerta ? "" : " oculto");
  actualizarSegundos();
}

function actualizarSegundos() {
  if (!ultimaFecha) { return; }
  var t = new Date(ultimaFecha.replace(" ", "T"));
  var segundos = Math.round((new Date() - t) / 1000);
  porId("hace").textContent = (segundos < 0 ? 0 : segundos);
}

function pintarEstadisticas(d) {
  porId("est-lecturas").textContent = d.lecturas;
  porId("est-minima").textContent = (d.minima === null ? "--" : d.minima.toFixed(1) + " C");
  porId("est-maxima").textContent = (d.maxima === null ? "--" : d.maxima.toFixed(1) + " C");
  porId("est-promedio").textContent = (d.promedio === null ? "--" : d.promedio.toFixed(1) + " C");
}

function dibujar(datos) {
  var lienzo = porId("grafica");
  var c = lienzo.getContext("2d");
  var ancho = lienzo.width, alto = lienzo.height;
  var izq = 44, der = 12, arriba = 12, abajo = 28;
  c.clearRect(0, 0, ancho, alto);
  if (datos.length < 2) { return; }

  var valores = datos.map(function (p) { return p.temperatura; });
  var min = Math.floor(Math.min.apply(null, valores) - 1);
  var max = Math.ceil(Math.max.apply(null, valores) + 1);
  if (max === min) { max = min + 1; }

  var x = function (i) { return izq + i * (ancho - izq - der) / (datos.length - 1); };
  var y = function (v) { return arriba + (max - v) * (alto - arriba - abajo) / (max - min); };

  // Rejilla horizontal y escala de temperatura
  c.strokeStyle = "#dfe1e6";
  c.fillStyle = "#5e6c84";
  c.font = "11px sans-serif";
  c.lineWidth = 1;
  for (var k = 0; k <= 4; k++) {
    var v = min + k * (max - min) / 4;
    c.beginPath();
    c.moveTo(izq, y(v));
    c.lineTo(ancho - der, y(v));
    c.stroke();
    c.fillText(v.toFixed(1), 6, y(v) + 4);
  }

  // Linea del umbral
  if (UMBRAL !== null && UMBRAL > min && UMBRAL < max) {
    c.strokeStyle = "#bf2600";
    c.setLineDash([4, 4]);
    c.beginPath();
    c.moveTo(izq, y(UMBRAL));
    c.lineTo(ancho - der, y(UMBRAL));
    c.stroke();
    c.setLineDash([]);
  }

  // Serie de temperatura
  c.strokeStyle = "#0052cc";
  c.lineWidth = 2;
  c.beginPath();
  for (var i = 0; i < datos.length; i++) {
    if (i === 0) { c.moveTo(x(i), y(datos[i].temperatura)); }
    else { c.lineTo(x(i), y(datos[i].temperatura)); }
  }
  c.stroke();

  // Hora del primer y del ultimo punto
  c.fillStyle = "#5e6c84";
  c.fillText(datos[0].tomada_en.slice(11, 16), izq, alto - 8);
  var fin = datos[datos.length - 1].tomada_en.slice(11, 16);
  c.fillText(fin, ancho - der - c.measureText(fin).width, alto - 8);
}

function refrescar() {
  pedir("/api/actual", pintarActual);
}

function refrescarLento() {
  pedir("/api/historico?n=50", function (d) { dibujar(d.datos); });
  pedir("/api/estadisticas", pintarEstadisticas);
}

refrescar();
refrescarLento();
setInterval(refrescar, 5000);
setInterval(refrescarLento, 30000);
setInterval(actualizarSegundos, 1000);
