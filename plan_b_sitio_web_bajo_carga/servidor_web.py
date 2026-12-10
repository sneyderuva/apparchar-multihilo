import html
import json
import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse, parse_qs
from plantillas import ESTILO, SCRIPT, PAGINA, ESTADO, AVISO

PUERTO = 8080
HILOS = 8     # hilos fijos del pool
TOPE = 16     # peticiones máximas dentro del servidor
LIMITE = 20   # peticiones permitidas por IP...
VENTANA = 10  # ...cada 10 segundos


class Peticion:
    def __init__(self, texto, ip):
        url = urlparse(texto.split()[1])  # "GET /ruta?datos HTTP/1.1"
        self.ruta = url.path
        self.datos = parse_qs(url.query)
        self.ip = ip


class Respuesta:
    def __init__(self, estado, cuerpo="", cabeceras="", tipo="text/html"):
        self.estado = estado
        self.cuerpo = cuerpo
        self.cabeceras = cabeceras
        self.tipo = tipo

    def a_bytes(self):
        datos = self.cuerpo.encode()
        cabecera = (f"HTTP/1.1 {self.estado}\r\n"
                    f"Content-Type: {self.tipo}; charset=utf-8\r\n"
                    f"Content-Length: {len(datos)}\r\n"
                    f"{self.cabeceras}"
                    "Connection: close\r\n\r\n")
        return cabecera.encode() + datos


class Ruteador:
    def __init__(self):
        self.rutas = {}

    def agregar(self, ruta, funcion):
        self.rutas[ruta] = funcion

    def resolver(self, peticion):
        funcion = self.rutas.get(peticion.ruta)
        if funcion is None:
            ruta = html.escape(peticion.ruta)
            return aviso("404 Not Found", "Página no encontrada", f"La ruta {ruta} no existe.")
        return funcion(peticion)


class LimitadorTasa:
    def __init__(self, limite, ventana):
        self.limite = limite
        self.ventana = ventana
        self.conteos = {}  # ip -> (inicio de su ventana, peticiones)
        self.candado = threading.Lock()

    def permitir(self, ip):
        ahora = time.monotonic()
        with self.candado:
            inicio, cantidad = self.conteos.get(ip, (ahora, 0))
            if ahora - inicio >= self.ventana:
                inicio, cantidad = ahora, 0
            self.conteos[ip] = (inicio, cantidad + 1)
            return cantidad < self.limite

    def usadas(self, ip):
        with self.candado:
            inicio, cantidad = self.conteos.get(ip, (0, 0))
            if time.monotonic() - inicio >= self.ventana:
                return 0
            return cantidad


class ManejadorPeticion:
    def __init__(self, conexion, ip, ruteador):
        self.conexion = conexion
        self.ip = ip
        self.ruteador = ruteador

    def procesar(self):
        hilo = threading.current_thread().name
        with self.conexion:
            try:
                texto = self.conexion.recv(4096).decode(errors="replace")
                if not texto.startswith("GET "):
                    return
                peticion = Peticion(texto, self.ip)
                print(f"{hilo} atiende a {self.ip}: {peticion.ruta}")
                respuesta = self.ruteador.resolver(peticion)
                respuesta.cabeceras += f"X-Hilo: {hilo}\r\n"
                self.conexion.sendall(respuesta.a_bytes())
            except (OSError, IndexError, ValueError):
                pass  # el cliente se fue o envió algo incompleto


class ServidorWeb:
    def __init__(self, puerto, ruteador, limitador):
        self.puerto = puerto
        self.ruteador = ruteador
        self.limitador = limitador
        self.pool = ThreadPoolExecutor(max_workers=HILOS, thread_name_prefix="Hilo")
        self.cupos = threading.BoundedSemaphore(TOPE)
        self.contadores = {"atendidas": 0, "en_curso": 0, "429": 0, "503": 0}
        self.candado = threading.Lock()

    def contar(self, clave, cambio=1):
        with self.candado:
            self.contadores[clave] += cambio

    def foto(self):
        with self.candado:
            return dict(self.contadores)

    def iniciar(self):
        escucha = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        escucha.bind(("0.0.0.0", self.puerto))  # todas las tarjetas de red
        escucha.listen()
        escucha.settimeout(1)  # permite detener con Ctrl+C
        print(f"Servidor listo. Desde otro equipo abre: {DIRECCION}")
        print(f"Pool: {HILOS} hilos | Tope: {TOPE} | Límite: {LIMITE} por IP cada {VENTANA} s")
        try:
            while True:
                try:
                    conexion, direccion = escucha.accept()
                except socket.timeout:
                    continue
                conexion.settimeout(3)  # nadie ocupa un hilo para siempre
                ip = direccion[0]
                if not self.limitador.permitir(ip):
                    self.rechazar(conexion, ip, "429")
                elif not self.cupos.acquire(blocking=False):
                    self.rechazar(conexion, ip, "503")
                else:
                    self.contar("en_curso")
                    self.pool.submit(self.atender, conexion, ip)
        except KeyboardInterrupt:
            print("Servidor detenido")
        escucha.close()
        self.pool.shutdown()

    def atender(self, conexion, ip):
        try:
            ManejadorPeticion(conexion, ip, self.ruteador).procesar()
        finally:
            self.contar("en_curso", -1)
            self.contar("atendidas")
            self.cupos.release()

    def rechazar(self, conexion, ip, codigo):
        self.contar(codigo)
        print(f"Rechazo {codigo} para {ip}")
        with conexion:
            try:
                conexion.recv(4096)  # se lee la petición antes de responder
                conexion.sendall(RECHAZOS[codigo].a_bytes())
            except OSError:
                pass


def ip_local():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))  # no envía nada, solo elige la tarjeta de red
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


DIRECCION = f"http://{ip_local()}:{PUERTO}"
visitas = 0
mensajes = []
candado = threading.Lock()  # protege visitas y mensajes


def aviso(estado, titulo, texto, refresco=False):
    meta = '<meta http-equiv="refresh" content="3">' if refresco else ""
    pagina = AVISO.format(estilo=ESTILO, refresco=meta, codigo=estado[:3],
                          titulo=titulo, texto=texto)
    return Respuesta(estado, pagina)


RECHAZOS = {
    "429": aviso("429 Too Many Requests", "Demasiadas peticiones",
                 f"Tu IP superó {LIMITE} peticiones en {VENTANA} s. Reintento en 3 s.", True),
    "503": aviso("503 Service Unavailable", "Servidor ocupado",
                 f"Los {TOPE} cupos del servidor están llenos. Reintento en 3 s.", True),
}


def pagina_inicio(peticion):
    global visitas
    if "mensaje" in peticion.datos:
        nombre = html.escape(peticion.datos.get("nombre", ["Anónimo"])[0])
        texto = html.escape(peticion.datos["mensaje"][0])
        hora = time.strftime("%H:%M")
        with candado:
            mensajes.append(f'<div class="mensaje"><b>{nombre}</b> {texto}'
                            f'<small>{hora}</small></div>')
        return Respuesta("303 See Other", cabeceras="Location: /\r\n")
    with candado:
        visitas += 1
        numero = visitas
        lista = "".join(reversed(mensajes)) or '<p class="vacio">Todavía no hay mensajes.</p>'
    hilo = threading.current_thread().name
    pagina = PAGINA.format(estilo=ESTILO, script=SCRIPT, direccion=DIRECCION, ip=peticion.ip,
                           numero=numero, hilo=hilo, lista=lista, hilos=HILOS, tope=TOPE,
                           limite=LIMITE, ventana=VENTANA)
    return Respuesta("200 OK", pagina)


def saludo(peticion):
    nombre = html.escape(peticion.datos.get("nombre", ["visitante"])[0])
    hilo = threading.current_thread().name
    texto = f"El servidor leyó tu nombre en la URL. Te atendió {hilo}."
    return aviso("200 OK", f"¡Hola, {nombre}!", texto)


def ping(peticion):
    datos = {"respuesta": "pong", "hilo": threading.current_thread().name}
    return Respuesta("200 OK", json.dumps(datos), tipo="application/json")


def tarea_lenta(peticion):
    time.sleep(2)  # simula una tarea pesada
    datos = {"tarea": "terminada en 2 s", "hilo": threading.current_thread().name}
    return Respuesta("200 OK", json.dumps(datos), tipo="application/json")


def panel_estado(peticion):
    foto = servidor.foto()
    usadas = servidor.limitador.usadas(peticion.ip)
    with candado:
        total_visitas, total_mensajes = visitas, len(mensajes)
    pagina = ESTADO.format(estilo=ESTILO, hilos=HILOS, tope=TOPE, limite=LIMITE, ventana=VENTANA,
                           atendidas=foto["atendidas"], r429=foto["429"], r503=foto["503"],
                           en_curso=foto["en_curso"], pct_tope=100 * foto["en_curso"] // TOPE,
                           usadas=usadas, pct_ip=min(100, 100 * usadas // LIMITE),
                           visitas=total_visitas, mensajes=total_mensajes)
    return Respuesta("200 OK", pagina)


ruteador = Ruteador()
ruteador.agregar("/", pagina_inicio)
ruteador.agregar("/saludo", saludo)
ruteador.agregar("/ping", ping)
ruteador.agregar("/lento", tarea_lenta)
ruteador.agregar("/estado", panel_estado)
servidor = ServidorWeb(PUERTO, ruteador, LimitadorTasa(LIMITE, VENTANA))
servidor.iniciar()
