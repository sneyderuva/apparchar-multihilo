from html import escape

ESTILO = """
:root {
  --base: #0f172a; --base-2: #1e293b; --acento: #fbbf24; --acento-fuerte: #f59e0b; --acento-suave: #fef3c7;
  --texto: #0f172a; --texto-2: #475569; --fondo: #f8fafc; --borde: #e2e8f0; --enlace: #92400e;
  --ok: #15803d; --ok-fondo: #f0fdf4; --error: #b91c1c; --error-fondo: #fef2f2; --aviso: #78350f; --aviso-fondo: #fffbeb;
}
* { box-sizing: border-box; }
body { margin: 0; font-family: system-ui, "Segoe UI", Roboto, sans-serif; line-height: 1.5; background: var(--fondo); color: var(--texto); }
a { color: var(--enlace); }
.barra { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 12px 20px; background: var(--base); }
.marca { color: #fff; font-weight: 800; font-size: 20px; text-decoration: none; letter-spacing: .3px; }
.marca span { color: var(--acento); }
.barra nav a { color: #e2e8f0; text-decoration: none; margin-left: 16px; font-weight: 600; }
.barra nav a:hover { color: var(--acento); }
.hero { padding: 36px 20px 64px; text-align: center; color: #f8fafc; background: linear-gradient(160deg, var(--base), var(--base-2)); }
.hero h1 { margin: 6px 0 8px; font-size: clamp(28px, 6vw, 44px); line-height: 1.1; }
.hero p { max-width: 640px; margin: 0 auto; color: #cbd5e1; }
.etiqueta { font-size: 12px; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; color: var(--acento); }
.insignias { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; margin-top: 16px; }
.insignias span { padding: 5px 12px; border-radius: 999px; font-size: 13px; border: 1px solid rgba(255,255,255,.25); background: rgba(255,255,255,.08); }
.direccion { display: inline-block; margin-top: 16px; padding: 9px 16px; border-radius: 12px; background: var(--acento); color: var(--base); font-weight: 800; }
main { max-width: 980px; margin: -40px auto 0; padding: 0 16px 28px; }
main.simple { margin-top: 24px; }
.rejilla { display: grid; grid-template-columns: repeat(auto-fit, minmax(270px, 1fr)); gap: 16px; }
.tarjeta, .panel { background: #fff; border: 1px solid var(--borde); border-radius: 16px; box-shadow: 0 8px 22px rgba(15,23,42,.06); }
.tarjeta { display: flex; flex-direction: column; gap: 6px; padding: 18px; }
.tarjeta h2 { margin: 0; font-size: 18px; line-height: 1.25; }
.tarjeta .lugar, .gris { color: var(--texto-2); font-size: 14px; }
.panel { padding: 22px; margin-top: 18px; }
.panel h2 { margin: 0 0 6px; font-size: 20px; }
.categoria { align-self: flex-start; padding: 2px 10px; border-radius: 999px; font-size: 12px; font-weight: 700; background: var(--acento-suave); color: var(--aviso); }
.barra-cupo { height: 10px; border-radius: 999px; background: #e2e8f0; overflow: hidden; margin: 6px 0 2px; }
.barra-cupo i { display: block; height: 100%; background: linear-gradient(90deg, var(--acento), var(--acento-fuerte)); }
.estado { align-self: flex-start; padding: 3px 10px; border-radius: 8px; font-size: 13px; font-weight: 700; }
.estado.abierta { background: var(--ok-fondo); color: var(--ok); }
.estado.cerrada { background: var(--aviso-fondo); color: var(--aviso); }
.estado.agotada { background: var(--error-fondo); color: var(--error); }
.boton, button { display: inline-block; padding: 11px 18px; border: 0; border-radius: 12px; cursor: pointer; font: inherit; font-weight: 800;
                 text-decoration: none; text-align: center; background: var(--base); color: #fff; }
.boton:hover, button:hover { background: var(--base-2); }
.boton.acento, button.acento { background: var(--acento); color: var(--base); }
.boton.acento:hover, button.acento:hover { background: var(--acento-fuerte); }
.tarjeta .boton { margin-top: auto; }
table { width: 100%; border-collapse: collapse; font-size: 15px; }
th, td { padding: 9px 8px; border-bottom: 1px solid var(--borde); text-align: left; }
th { font-size: 13px; color: var(--texto-2); }
td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
form.compra { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin-top: 12px; }
label { display: flex; flex-direction: column; gap: 4px; font-size: 14px; font-weight: 600; }
input, select { padding: 10px 12px; border: 1px solid #64748b; border-radius: 10px; font: inherit; background: #fff; }
.aviso { padding: 12px 14px; border-radius: 12px; background: var(--aviso-fondo); color: var(--aviso); border: 1px solid #f59e0b; }
.exito { padding: 12px 14px; border-radius: 12px; background: var(--ok-fondo); color: var(--ok); border: 1px solid #86efac; }
.error { padding: 12px 14px; border-radius: 12px; background: var(--error-fondo); color: var(--error); border: 1px solid #fca5a5; }
.cifras { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; }
.cifra { padding: 14px 16px; border-radius: 14px; background: #fff; border: 1px solid var(--borde); }
.cifra small { color: var(--texto-2); font-weight: 600; }
.cifra strong { display: block; font-size: 28px; font-variant-numeric: tabular-nums; }
.cifra.alerta strong { color: var(--aviso); }
.cifra.peligro strong { color: var(--error); }
.grande { font-size: 44px; font-weight: 800; font-variant-numeric: tabular-nums; }
.boletas { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; margin-top: 14px; }
.boleta { position: relative; padding: 18px; border-radius: 16px; color: #f8fafc; background: linear-gradient(150deg, var(--base), var(--base-2)); }
.boleta .codigo { margin: 8px 0; padding: 8px 10px; border-radius: 10px; background: var(--acento); color: var(--base);
                  font: 800 22px ui-monospace, Consolas, monospace; letter-spacing: 1px; text-align: center; }
.boleta small { color: #cbd5e1; }
.boleta.usada .codigo { background: #94a3b8; text-decoration: line-through; }
.pie { padding: 18px; text-align: center; color: var(--texto-2); font-size: 13px; }
.chips { display: flex; flex-wrap: wrap; gap: 6px; }
.chip { padding: 3px 9px; border-radius: 8px; font-size: 13px; background: #e2e8f0; }
@media (max-width: 560px) { .barra nav a { margin-left: 10px; } .grande { font-size: 34px; } }
"""

SCRIPT_COMUN = """
function reloj(segundos) {
  segundos = Math.max(0, Math.round(segundos));
  const m = Math.floor(segundos / 60), s = segundos % 60;
  return String(m).padStart(2, "0") + ":" + String(s).padStart(2, "0");
}
function cuentas() {
  document.querySelectorAll("[data-fin]").forEach(function (el) {
    const falta = (Number(el.dataset.fin) - Date.now()) / 1000;
    el.textContent = reloj(falta);
    if (falta <= 0 && el.dataset.recargar) { el.removeAttribute("data-fin"); setTimeout(function () { location.reload(); }, 800); }
  });
}
document.querySelectorAll("[data-segundos]").forEach(function (el) {
  el.dataset.fin = Date.now() + Number(el.dataset.segundos) * 1000;
});
setInterval(cuentas, 250);
cuentas();
async function pedirJSON(ruta) {
  try {
    const r = await fetch(ruta, { cache: "no-store" });
    if (!r.ok) return null;
    return await r.json();
  } catch (e) { return null; }
}
"""

SCRIPT_CARTELERA = """
async function refrescar() {
  const eventos = await pedirJSON("/api/eventos");
  if (!eventos) return;
  eventos.forEach(function (e) {
    const t = document.querySelector('[data-evento="' + e.id + '"]');
    if (!t) return;
    const ocupado = e.vendidas + e.reservadas;
    t.querySelector(".barra-cupo i").style.width = Math.round(100 * ocupado / e.aforo) + "%";
    t.querySelector(".cupos").textContent = e.disponibles + " de " + e.aforo + " disponibles";
    const estado = t.querySelector(".estado");
    if (!e.abierta) { estado.className = "estado cerrada"; estado.innerHTML = 'Abre en <span>' + reloj(e.abre_en) + '</span>'; }
    else if (e.disponibles === 0) { estado.className = "estado agotada"; estado.textContent = "Agotado"; }
    else { estado.className = "estado abierta"; estado.textContent = "Venta abierta"; }
  });
}
setInterval(refrescar, 2000);
"""

SCRIPT_EVENTO = """
async function refrescar() {
  const e = await pedirJSON("/api/evento?id=" + encodeURIComponent(document.body.dataset.evento));
  if (!e) return;
  e.localidades.forEach(function (l) {
    const fila = document.querySelector('[data-localidad="' + l.nombre + '"]');
    if (fila) fila.querySelector(".disp").textContent = l.disponibles;
  });
  document.getElementById("en-fila").textContent = e.en_fila;
  document.getElementById("cajeros").textContent = e.cajeros_ocupados;
  const aviso = document.getElementById("apertura");
  if (aviso && e.abierta) aviso.outerHTML = '<p class="exito">La venta está abierta: la fila se atiende en orden de llegada.</p>';
}
setInterval(refrescar, 1500);
"""

SCRIPT_PANEL = """
function esc(t) {
  return String(t).replace(/[&<>"']/g, function (c) {
    return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
  });
}
function fila(e) {
  const venta = e.abierta ? "Abierta" : "Abre en " + reloj(e.abre_en);
  const boton = e.abierta ? "" : '<form method="post" action="/abrir"><input type="hidden" name="id" value="' + esc(e.id) + '"><button class="acento">Abrir ya</button></form>';
  return "<tr><td>" + esc(e.nombre) + "<br><small class=gris>" + venta + "</small></td>" +
    "<td class=num>" + e.vendidas + "</td><td class=num>" + e.reservadas + "</td><td class=num>" + e.disponibles + "</td>" +
    "<td class=num>" + e.aforo + "</td><td class=num>" + e.en_fila + "</td><td class=num>" + e.cajeros_ocupados + "</td>" +
    "<td class=num>" + e.ingresos + "</td><td>" + boton + "</td></tr>";
}
async function refrescar() {
  const d = await pedirJSON("/api/panel");
  if (!d) return;
  const s = d.servidor;
  document.getElementById("atendidas").textContent = s.atendidas;
  document.getElementById("r429").textContent = s["429"];
  document.getElementById("r503").textContent = s["503"];
  document.getElementById("en-curso").textContent = s.en_curso + " de " + s.tope;
  document.getElementById("guardado").textContent = d.guardado;
  document.getElementById("eventos").innerHTML = d.eventos.map(fila).join("");
  document.getElementById("puertas").innerHTML = d.puertas.length
    ? d.puertas.map(function (p) { return '<span class="chip">' + esc(p.nombre) + (p.evento ? " · " + esc(p.evento) : "") + "</span>"; }).join("")
    : '<span class="gris">Ninguna puerta conectada</span>';
}
refrescar();
setInterval(refrescar, 1000);
"""


def pesos(valor):
    return "Gratis" if valor == 0 else "$" + f"{valor:,}".replace(",", ".")


def pagina(titulo, cuerpo, hilo, ip, script="", atributos="", refresco=0):
    meta = f'<meta http-equiv="refresh" content="{refresco}">' if refresco else ""
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(titulo)} · Apparchar</title>{meta}<style>{ESTILO}</style></head>
<body {atributos}>
<header class="barra"><a class="marca" href="/">App<span>archar</span></a>
<nav><a href="/">Cartelera</a><a href="/panel">Panel</a></nav></header>
{cuerpo}
<footer class="pie">Atendido por <b>{hilo}</b> · tu IP {escape(ip)} · Programación en Red y Multihilo · Unitrópico</footer>
<script>{SCRIPT_COMUN}{script}</script>
</body></html>"""


def estado_venta(foto):
    if not foto["abierta"]:
        return f'<span class="estado cerrada">Abre en <span data-segundos="{foto["abre_en"]}">--:--</span></span>'
    if foto["disponibles"] == 0:
        return '<span class="estado agotada">Agotado</span>'
    return '<span class="estado abierta">Venta abierta</span>'


def cartelera(eventos, fotos, direccion, config, hilo, ip):
    tarjetas = ""
    for evento, foto in zip(eventos, fotos):
        ocupado = round(100 * (foto["vendidas"] + foto["reservadas"]) / foto["aforo"])
        tarjetas += f"""<article class="tarjeta" data-evento="{evento.ident}">
<span class="categoria">{escape(evento.categoria)}</span>
<h2>{escape(evento.nombre)}</h2>
<div class="lugar">{escape(evento.lugar)} · {escape(evento.municipio)}<br>{escape(evento.fecha)}</div>
<div class="barra-cupo"><i style="width:{ocupado}%"></i></div>
<div class="gris cupos">{foto["disponibles"]} de {foto["aforo"]} disponibles</div>
{estado_venta(foto)}
<a class="boton" href="/evento?id={evento.ident}">Ver evento</a>
</article>"""
    cuerpo = f"""<section class="hero">
<div class="etiqueta">Programación en red y multihilo · Unitrópico</div>
<h1>Apparchar · boletería bajo carga</h1>
<p>Boletas para los eventos de Casanare, vendidas sin sobreventa aunque cientos de personas compren al mismo tiempo.</p>
<div class="insignias"><span>Pool de {config["hilos"]} hilos</span><span>Tope de {config["tope"]} peticiones</span>
<span>{config["limite"]} peticiones por IP cada {config["ventana"]} s</span><span>{config["cajeros"]} cajeros por evento</span></div>
<div class="direccion">Conéctate desde tu celular: {direccion}</div>
</section>
<main><div class="rejilla">{tarjetas}</div></main>"""
    return pagina("Cartelera", cuerpo, hilo, ip, SCRIPT_CARTELERA)


def detalle_evento(evento, foto, maximo, hilo, ip):
    filas = ""
    opciones = ""
    for l in foto["localidades"]:
        filas += (f'<tr data-localidad="{escape(l["nombre"])}"><td>{escape(l["nombre"])}</td>'
                  f'<td class="num">{pesos(l["precio"])}</td><td class="num disp">{l["disponibles"]}</td>'
                  f'<td class="num">{l["cupo"]}</td></tr>')
        opciones += f'<option value="{escape(l["nombre"])}">{escape(l["nombre"])} · {pesos(l["precio"])}</option>'
    if foto["abierta"]:
        apertura = '<p class="exito">La venta está abierta: la fila se atiende en orden de llegada.</p>'
    else:
        apertura = (f'<p class="aviso" id="apertura">La venta abre en <b data-segundos="{foto["abre_en"]}">--:--</b>. '
                    'Ya se puede tomar turno: la fila virtual empieza a atenderse en orden de llegada cuando abra.</p>')
    cantidades = "".join(f'<option value="{n}">{n}</option>' for n in range(1, maximo + 1))
    cuerpo = f"""<main class="simple">
<section class="panel">
<span class="categoria">{escape(evento.categoria)}</span>
<h1 style="margin:8px 0 4px">{escape(evento.nombre)}</h1>
<div class="gris">{escape(evento.lugar)} · {escape(evento.municipio)} · {escape(evento.fecha)}</div>
<p>{escape(evento.descripcion)}</p>
{apertura}
<table><thead><tr><th>Localidad</th><th class="num">Precio</th><th class="num">Disponibles</th><th class="num">Cupo</th></tr></thead>
<tbody>{filas}</tbody></table>
<p class="gris">En la fila ahora: <b id="en-fila">{foto["en_fila"]}</b> · cajeros atendiendo: <b id="cajeros">{foto["cajeros_ocupados"]}</b></p>
</section>
<section class="panel">
<h2>Comprar boletas</h2>
<form class="compra" method="post" action="/comprar">
<input type="hidden" name="evento" value="{evento.ident}">
<label>Localidad<select name="localidad">{opciones}</select></label>
<label>Cantidad<select name="cantidad">{cantidades}</select></label>
<label>Nombre completo<input name="nombre" required maxlength="60" autocomplete="name"></label>
<label>Correo<input name="correo" type="email" maxlength="80" autocomplete="email"></label>
<button class="acento" type="submit">Tomar turno y comprar</button>
</form>
</section></main>"""
    return pagina(evento.nombre, cuerpo, hilo, ip, SCRIPT_EVENTO, f'data-evento="{evento.ident}"')


def vista_orden(orden, foto_evento, hilo, ip):
    estado = orden["estado"]
    resumen = (f'<p class="gris">{escape(orden["nombre_evento"])} · {escape(orden["localidad"])} · '
               f'{orden["cantidad"]} boleta(s) · {pesos(orden["total"])} · a nombre de {escape(orden["comprador"])}</p>')
    refresco = 0
    if estado == "en_fila":
        refresco = 2
        if foto_evento["abierta"]:
            espera = "Los cajeros atienden la fila en orden de llegada."
        else:
            espera = f'La venta abre en <b data-segundos="{foto_evento["abre_en"]}">--:--</b>; tu turno ya está guardado.'
        texto = "te están atendiendo" if orden["posicion"] == 0 else f'posición {orden["posicion"]} en la fila'
        contenido = (f'<h1>Estás en la fila virtual</h1><div class="grande">Turno #{orden["turno"]}</div>'
                     f'<p><b>{texto}</b> · {foto_evento["en_fila"]} personas esperando</p><p class="aviso">{espera}</p>')
    elif estado == "reservada":
        contenido = (f'<h1>Tu cupo está reservado</h1><p class="exito">Tienes <b data-segundos="{orden["vence_en"]}" data-recargar="1">--:--</b> '
                     'para pagar. Si no pagas a tiempo, el cupo vuelve a la venta.</p>'
                     f'<form method="post" action="/pagar"><input type="hidden" name="id" value="{orden["id"]}">'
                     f'<button class="acento">Pagar {pesos(orden["total"])} (pago simulado)</button></form>')
    elif estado == "pagada":
        boletas = "".join(f'<div class="boleta"><small>{escape(orden["nombre_evento"])}</small>'
                          f'<div class="codigo">{c}</div><small>{escape(orden["localidad"])} · {escape(orden["comprador"])}</small>'
                          f'<br><a href="/boleta?codigo={c}" style="color:#fde68a">Ver boleta</a></div>' for c in orden["boletas"])
        contenido = f'<h1>Compra confirmada</h1><p class="exito">Presenta estos códigos en la puerta del evento.</p><div class="boletas">{boletas}</div>'
    elif estado == "agotada":
        contenido = '<h1>Se agotaron los cupos</h1><p class="error">Cuando llegó tu turno ya no quedaban boletas de esa localidad.</p>'
    else:
        contenido = '<h1>Tu reserva venció</h1><p class="error">No se pagó a tiempo y el cupo volvió a la venta.</p>'
    cuerpo = f"""<main class="simple"><section class="panel">
<div class="etiqueta" style="color:var(--enlace)">Orden {escape(orden["id"])}</div>
{contenido}{resumen}
<p><a href="/evento?id={orden["evento"]}">Volver al evento</a></p>
</section></main>"""
    return pagina("Tu orden", cuerpo, hilo, ip, refresco=refresco)


def vista_boleta(boleta, evento, hilo, ip):
    usada = boleta.estado == "usada"
    estado = (f'<p class="error">Ya ingresó por {escape(boleta.puerta)} a las {boleta.hora}.</p>' if usada
              else '<p class="exito">Vigente: aún no ha ingresado.</p>')
    cuerpo = f"""<main class="simple"><section class="panel">
<h1>Boleta</h1>
<div class="boleta {'usada' if usada else ''}" style="max-width:420px">
<small>{escape(evento.nombre)}</small><div class="codigo">{boleta.codigo}</div>
<small>{escape(boleta.localidad)} · {escape(boleta.titular)}<br>{escape(evento.lugar)} · {escape(evento.fecha)}</small></div>
{estado}</section></main>"""
    return pagina("Boleta", cuerpo, hilo, ip)


def panel(config, hilo, ip):
    cuerpo = f"""<section class="hero" style="padding-bottom:56px">
<div class="etiqueta">En vivo · se actualiza cada segundo</div><h1>Panel del organizador</h1>
<p>Pool de {config["hilos"]} hilos · tope de {config["tope"]} peticiones · {config["limite"]} por IP cada {config["ventana"]} s · {config["cajeros"]} cajeros por evento</p>
</section>
<main>
<div class="cifras">
<div class="cifra"><small>Atendidas por el pool</small><strong id="atendidas">0</strong></div>
<div class="cifra"><small>Dentro del servidor</small><strong id="en-curso">0</strong></div>
<div class="cifra alerta"><small>Frenadas por el limitador (429)</small><strong id="r429">0</strong></div>
<div class="cifra peligro"><small>Rechazadas por el tope (503)</small><strong id="r503">0</strong></div>
</div>
<section class="panel"><h2>Ventas por evento</h2>
<div style="overflow-x:auto"><table><thead><tr><th>Evento</th><th class="num">Vendidas</th><th class="num">Reservadas</th>
<th class="num">Disponibles</th><th class="num">Aforo</th><th class="num">En fila</th><th class="num">Cajeros</th>
<th class="num">Ingresos</th><th></th></tr></thead><tbody id="eventos"></tbody></table></div></section>
<section class="panel"><h2>Puertas conectadas</h2><div class="chips" id="puertas"></div>
<p class="gris">Último guardado en disco: <b id="guardado">-</b></p></section>
</main>"""
    return pagina("Panel", cuerpo, hilo, ip, SCRIPT_PANEL)


def aviso(codigo, titulo, texto, hilo="", ip="", refresco=0):
    cuerpo = f"""<main class="simple"><section class="panel" style="max-width:560px;margin:40px auto;text-align:center">
<div class="grande" style="color:var(--enlace)">{codigo}</div><h1>{escape(titulo)}</h1><p>{texto}</p>
<a class="boton" href="/">Volver a la cartelera</a></section></main>"""
    return pagina(titulo, cuerpo, hilo or "el hilo principal", ip or "-", refresco=refresco)
