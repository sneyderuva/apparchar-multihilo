ESTILO = """
:root {
  --verde: #0f6b4f; --verde-oscuro: #0a4535; --menta: #e8f4ee; --oro: #f2b705;
  --tinta: #15202b; --gris: #5d6b78; --fondo: #f3f6f5;
  --ok: #12805c; --alerta: #b45f06; --peligro: #c0392b;
}
* { box-sizing: border-box; }
body { margin: 0; font-family: system-ui, "Segoe UI", Roboto, sans-serif; line-height: 1.5;
       background: var(--fondo); color: var(--tinta); }
a { color: var(--verde); }
code { font-family: ui-monospace, Consolas, monospace; font-size: .95em; }

.hero { padding: 40px 20px 76px; text-align: center; color: #fff;
        background: linear-gradient(135deg, var(--verde-oscuro), var(--verde)); }
.hero h1 { margin: 6px 0 8px; font-size: clamp(30px, 6vw, 46px); line-height: 1.1; }
.hero p { max-width: 620px; margin: 0 auto; opacity: .92; }
.etiqueta { font-size: 12px; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; }
.hero .etiqueta { color: var(--oro); opacity: 1; }
.insignias { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; margin-top: 18px; }
.insignias span { padding: 6px 14px; border-radius: 999px; font-size: 14px;
                  background: rgba(255, 255, 255, .14); border: 1px solid rgba(255, 255, 255, .3); }
.direccion { display: inline-block; margin-top: 18px; padding: 10px 18px; border-radius: 12px;
             background: #fff; color: var(--verde-oscuro); font-weight: 700; }

main { max-width: 940px; margin: -48px auto 0; padding: 0 16px 32px; }
.tarjetas { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 14px; }
.tarjeta, .panel, .aviso { background: #fff; border-radius: 18px; box-shadow: 0 8px 24px rgba(10, 69, 53, .09); }
.tarjeta { padding: 18px 20px; border-top: 4px solid var(--verde); transition: transform .2s, box-shadow .2s; }
.tarjeta:hover { transform: translateY(-4px); box-shadow: 0 14px 30px rgba(10, 69, 53, .16); }
.tarjeta small { color: var(--gris); font-weight: 600; }
.tarjeta strong { display: block; font-size: 28px; color: var(--verde-oscuro); overflow-wrap: anywhere; }
.tarjeta.alerta { border-color: var(--alerta); }
.tarjeta.alerta strong { color: var(--alerta); }
.tarjeta.peligro { border-color: var(--peligro); }
.tarjeta.peligro strong { color: var(--peligro); }

.panel { padding: 24px; margin-top: 18px; }
.panel h2 { margin: 0 0 4px; font-size: 21px; }
.panel > p { margin: 0 0 16px; color: var(--gris); }
button, .boton { display: inline-block; padding: 12px 18px; border: 0; border-radius: 12px; cursor: pointer;
                 font: inherit; font-weight: 700; text-decoration: none; background: var(--verde); color: #fff;
                 transition: background .2s, transform .1s, box-shadow .2s; }
button:hover, .boton:hover { background: var(--verde-oscuro); box-shadow: 0 6px 16px rgba(10, 69, 53, .25); }
button:active { transform: scale(.97); }
.botones { display: flex; flex-wrap: wrap; gap: 10px; }
.panel > .leyenda { margin: 14px 0 0; font-size: 14px; }
.panel > .resumen { min-height: 1.5em; margin: 12px 0 8px; font-weight: 700; color: var(--tinta); }
.chips { display: flex; flex-wrap: wrap; gap: 6px; }
.chip { padding: 5px 9px; border-radius: 8px; font: 700 13px ui-monospace, Consolas, monospace; background: #e5e7eb; }
.chip.c200 { background: #d9f2e6; color: var(--ok); }
.chip.c429 { background: #fdebc8; color: var(--alerta); }
.chip.c503 { background: #f9dcd8; color: var(--peligro); }

.enlaces { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 10px;
           margin: 0; padding: 0; list-style: none; }
.enlaces a { display: block; height: 100%; padding: 14px 16px; border-radius: 14px; background: var(--menta);
             color: var(--verde-oscuro); font-weight: 700; text-decoration: none; transition: background .2s, transform .2s; }
.enlaces a:hover { background: #d4ebdf; transform: translateY(-3px); }
.enlaces span { display: block; margin-top: 4px; font-size: 14px; font-weight: 400; color: var(--gris); }

form { display: flex; flex-wrap: wrap; gap: 10px; }
input { flex: 1 1 200px; padding: 12px 14px; border: 1px solid #d3dce3; border-radius: 12px; font: inherit; background: #fbfcfc; }
input:focus { outline: 2px solid var(--verde); border-color: transparent; background: #fff; }
.mensajes { display: grid; gap: 10px; margin-top: 16px; }
.mensaje { padding: 10px 14px; border-radius: 16px 16px 16px 4px; background: var(--menta); overflow-wrap: anywhere; }
.mensaje small { display: block; font-size: 12px; color: var(--gris); }
.vacio { color: var(--gris); }

.barra { height: 16px; margin: 8px 0 20px; border-radius: 999px; background: #e5e9ec; overflow: hidden; }
.barra span { display: block; height: 100%; border-radius: 999px; background: linear-gradient(90deg, var(--verde), var(--oro)); }
.aviso { max-width: 520px; margin: 12vh auto; padding: 36px 28px; text-align: center; }
.codigo { margin: 0; font-size: 72px; font-weight: 800; line-height: 1; color: var(--verde); }
.c429 .codigo { color: var(--alerta); }
.c503 .codigo { color: var(--peligro); }
.c404 .codigo { color: var(--gris); }
footer { padding: 8px 16px 32px; text-align: center; font-size: 13px; color: var(--gris); }
"""

SCRIPT = """
async function pedir(ruta) {
  try {
    const respuesta = await fetch(ruta, { cache: "no-store" });
    return { codigo: respuesta.status, hilo: respuesta.headers.get("X-Hilo") || "" };
  } catch (error) {
    return { codigo: 0, hilo: "sin respuesta" };
  }
}

async function lanzar(ruta, cantidad) {
  const resumen = document.getElementById("resumen");
  const chips = document.getElementById("chips");
  resumen.textContent = "Enviando " + cantidad + " peticiones...";
  chips.innerHTML = "";
  const inicio = performance.now();
  const promesas = [];
  for (let i = 1; i <= cantidad; i++) {
    promesas.push(pedir(ruta + "?n=" + i));
  }
  const resultados = await Promise.all(promesas);
  const segundos = ((performance.now() - inicio) / 1000).toFixed(1).replace(".", ",");
  const conteo = {};
  for (const r of resultados) {
    conteo[r.codigo] = (conteo[r.codigo] || 0) + 1;
    chips.innerHTML += '<span class="chip c' + r.codigo + '">' + r.codigo + " " + r.hilo + "</span>";
  }
  const partes = Object.keys(conteo).map(function (codigo) { return conteo[codigo] + " × " + codigo; });
  resumen.textContent = cantidad + " peticiones en " + segundos + " s: " + partes.join(" · ");
}
"""

PAGINA = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sitio web bajo carga</title>
<style>{estilo}</style>
</head>
<body>
<header class="hero">
<p class="etiqueta">Programación en red y multihilo · Unitrópico</p>
<h1>Sitio web bajo carga</h1>
<p>Servidor web hecho solo con Python estándar: sockets, pool de hilos, tope y limitador de tasa.</p>
<div class="insignias"><span>Pool de {hilos} hilos</span><span>Tope de {tope} peticiones</span><span>{limite} peticiones por IP cada {ventana} s</span></div>
<div class="direccion">Conéctate desde tu celular: {direccion}</div>
</header>
<main>
<section class="tarjetas">
<div class="tarjeta"><small>Tu IP</small><strong>{ip}</strong></div>
<div class="tarjeta"><small>Eres la visita</small><strong>#{numero}</strong></div>
<div class="tarjeta"><small>Te atendió</small><strong>{hilo}</strong></div>
</section>
<section class="panel">
<h2>Laboratorio de peticiones</h2>
<p>Cada botón envía peticiones reales a este servidor y muestra el código y el hilo que respondió.</p>
<div class="botones">
<button onclick="lanzar('/ping', 1)">1 petición</button>
<button onclick="lanzar('/lento', 6)">6 tareas lentas a la vez</button>
<button onclick="lanzar('/ping', 25)">Ráfaga de 25 peticiones</button>
</div>
<p class="leyenda">200 = atendida por el pool · 429 = frenada por el limitador · 503 = rechazada por el tope</p>
<p id="resumen" class="resumen"></p>
<div id="chips" class="chips"></div>
</section>
<section class="panel">
<h2>Peticiones de demostración</h2>
<p>Cada enlace prueba una función del servidor.</p>
<ul class="enlaces">
<li><a href="/saludo?nombre=Ana"><code>/saludo?nombre=Ana</code><span>Lee un dato de la URL y responde con él.</span></a></li>
<li><a href="/ping"><code>/ping</code><span>Respuesta inmediata en JSON con el hilo que atendió.</span></a></li>
<li><a href="/lento"><code>/lento</code><span>Tarea pesada de 2 s que ocupa un hilo del pool.</span></a></li>
<li><a href="/estado"><code>/estado</code><span>Panel en vivo del pool, el tope y el limitador.</span></a></li>
<li><a href="/?nombre=Prueba&amp;mensaje=%3Cscript%3Ealert(1)%3C%2Fscript%3E"><code>/?mensaje=&lt;script&gt;</code><span>Prueba de seguridad: el código se muestra como texto.</span></a></li>
<li><a href="/no-existe"><code>/no-existe</code><span>Ruta desconocida: el ruteador responde 404.</span></a></li>
</ul>
</section>
<section class="panel">
<h2>Mensajes</h2>
<p>Lo que se publique aquí lo ven todos los conectados.</p>
<form action="/">
<input name="nombre" placeholder="Tu nombre" maxlength="30" required>
<input name="mensaje" placeholder="Escribe un mensaje" maxlength="200" required>
<button>Enviar</button>
</form>
<div class="mensajes">{lista}</div>
</section>
</main>
<footer>Hecho con socket y ThreadPoolExecutor · solo biblioteca estándar de Python</footer>
<script>{script}</script>
</body>
</html>"""

ESTADO = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="1">
<title>Estado del servidor</title>
<style>{estilo}</style>
</head>
<body>
<header class="hero">
<p class="etiqueta">En vivo · se actualiza cada segundo</p>
<h1>Estado del servidor</h1>
<p>Pool de {hilos} hilos fijos · tope de {tope} peticiones · {limite} por IP cada {ventana} s</p>
</header>
<main>
<section class="tarjetas">
<div class="tarjeta"><small>Atendidas por el pool</small><strong>{atendidas}</strong></div>
<div class="tarjeta alerta"><small>Frenadas por el limitador (429)</small><strong>{r429}</strong></div>
<div class="tarjeta peligro"><small>Rechazadas por el tope (503)</small><strong>{r503}</strong></div>
</section>
<section class="panel">
<h2>Dentro del servidor ahora: {en_curso} de {tope}</h2>
<div class="barra"><span style="width: {pct_tope}%"></span></div>
<h2>Tu IP en esta ventana: {usadas} de {limite}</h2>
<div class="barra"><span style="width: {pct_ip}%"></span></div>
<p>{visitas} visitas a la página principal · {mensajes} mensajes publicados</p>
<a class="boton" href="/">Volver al inicio</a>
</section>
</main>
</body>
</html>"""

AVISO = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{refresco}
<title>{titulo}</title>
<style>{estilo}</style>
</head>
<body>
<main class="aviso c{codigo}">
<p class="codigo">{codigo}</p>
<h1>{titulo}</h1>
<p>{texto}</p>
<a class="boton" href="/">Volver al inicio</a>
</main>
</body>
</html>"""
