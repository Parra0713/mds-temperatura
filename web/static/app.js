// Frontend del sistema. Dueno: Persona 1.
// Sin librerias externas y sin CDN: la Raspberry puede no tener salida a internet.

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
  porId("temperatura").textContent = d.temperatura.toFixed(1);
  porId("humedad").textContent = (d.humedad === null ? "n/d" : d.humedad.toFixed(0));
  porId("sensor").textContent = d.sensor;
  ultimaFecha = d.tomada_en;
  actualizarSegundos();
}

function actualizarSegundos() {
  if (!ultimaFecha) { return; }
  var t = new Date(ultimaFecha.replace(" ", "T"));
  var segundos = Math.round((new Date() - t) / 1000);
  porId("hace").textContent = (segundos < 0 ? 0 : segundos);
}

function refrescar() {
  pedir("/api/actual", pintarActual);
}

refrescar();
setInterval(refrescar, 5000);
setInterval(actualizarSegundos, 1000);
