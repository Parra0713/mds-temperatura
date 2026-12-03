// Frontend HU-09: temperatura actual + historial lateral, refresco cada 5 s.
// Sin librerias externas ni CDN.
var ultimaFecha = null;
var UMBRAL = null;
var CUANTAS = 20;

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
  porId("tarjeta").className = "tarjeta principal" + (d.en_alerta ? " caliente" : "");
  porId("alerta").className = "alerta" + (d.en_alerta ? "" : " oculto");
  actualizarSegundos();
}

function pintarHistorial(d) {
  var lista = porId("lista-historial");
  lista.innerHTML = "";
  // la API entrega de la mas antigua a la mas nueva: se invierte para ver la ultima arriba
  var datos = d.datos.slice().reverse();
  for (var i = 0; i < datos.length; i++) {
    var li = document.createElement("li");
    var hora = document.createElement("span");
    hora.textContent = datos[i].tomada_en.slice(11, 19);
    var valor = document.createElement("strong");
    valor.textContent = datos[i].temperatura.toFixed(1) + " \u00b0C";
    if (UMBRAL !== null && datos[i].temperatura > UMBRAL) {
      li.className = "sobre-umbral";
    }
    li.appendChild(hora);
    li.appendChild(valor);
    lista.appendChild(li);
  }
}

function actualizarSegundos() {
  if (!ultimaFecha) { return; }
  var t = new Date(ultimaFecha.replace(" ", "T"));
  var segundos = Math.round((new Date() - t) / 1000);
  porId("hace").textContent = (segundos < 0 ? 0 : segundos);
}

function refrescar() {
  pedir("/api/actual", pintarActual);
  pedir("/api/historico?n=" + CUANTAS, pintarHistorial);
}

refrescar();
setInterval(refrescar, 5000);
setInterval(actualizarSegundos, 1000);