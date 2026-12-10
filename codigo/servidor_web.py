import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse, parse_qs

HILOS = 8      # hilos fijos del pool
TOPE = 16      # peticiones máximas dentro del servidor
LIMITE = 40    # peticiones permitidas por IP...
VENTANA = 10   # ...cada 10 segundos
MAXIMO = 16384  # bytes máximos de una petición
VER_PETICIONES = True  # mostrar en consola cada petición atendida


class Peticion:
    def __init__(self, texto, ip):
        cabecera, _, cuerpo = texto.partition("\r\n\r\n")
        lineas = cabecera.split("\r\n")
        self.metodo, ruta, _ = lineas[0].split(" ", 2)  # "GET /ruta?datos HTTP/1.1"
        url = urlparse(ruta)
        self.ruta = url.path
        self.datos = parse_qs(url.query)
        if self.metodo == "POST":
            self.datos.update(parse_qs(cuerpo))  # formulario: nombre=Ana&cantidad=2
        self.ip = ip

    def dato(self, nombre, defecto=""):
        return self.datos.get(nombre, [defecto])[0].strip()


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
                    "Cache-Control: no-store\r\n"
                    f"{self.cabeceras}"
                    "Connection: close\r\n\r\n")
        return cabecera.encode() + datos


def redirigir(destino):
    return Respuesta("303 See Other", cabeceras=f"Location: {destino}\r\n")


class Ruteador:
    def __init__(self, no_encontrada):
        self.rutas = {}
        self.no_encontrada = no_encontrada  # función que arma la página 404

    def agregar(self, ruta, funcion):
        self.rutas[ruta] = funcion

    def resolver(self, peticion):
        funcion = self.rutas.get(peticion.ruta)
        if funcion is None:
            return self.no_encontrada(peticion)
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

    def limpiar(self):
        ahora = time.monotonic()
        with self.candado:
            viejas = [ip for ip, (inicio, _) in self.conteos.items() if ahora - inicio >= self.ventana]
            for ip in viejas:
                del self.conteos[ip]
        return len(viejas)


class ManejadorPeticion:
    def __init__(self, conexion, ip, ruteador):
        self.conexion = conexion
        self.ip = ip
        self.ruteador = ruteador

    def leer(self):
        datos = b""
        while b"\r\n\r\n" not in datos:
            parte = self.conexion.recv(4096)
            if not parte or len(datos) > MAXIMO:
                return ""
            datos += parte
        cabecera, _, cuerpo = datos.partition(b"\r\n\r\n")
        largo = 0
        for linea in cabecera.split(b"\r\n"):
            if linea.lower().startswith(b"content-length:"):
                largo = min(int(linea.split(b":")[1]), MAXIMO)
        while len(cuerpo) < largo:
            parte = self.conexion.recv(4096)
            if not parte:
                break
            cuerpo += parte
        return (cabecera + b"\r\n\r\n" + cuerpo).decode(errors="replace")

    def procesar(self):
        hilo = threading.current_thread().name
        with self.conexion:
            try:
                texto = self.leer()
                if not texto.startswith(("GET ", "POST ")):
                    return
                peticion = Peticion(texto, self.ip)
                if VER_PETICIONES:
                    print(f"{hilo} atiende a {self.ip}: {peticion.metodo} {peticion.ruta}")
                respuesta = self.ruteador.resolver(peticion)
                respuesta.cabeceras += f"X-Hilo: {hilo}\r\n"
                self.conexion.sendall(respuesta.a_bytes())
            except (OSError, IndexError, ValueError):
                pass  # el cliente se fue o envió algo incompleto


class ServidorWeb:
    def __init__(self, puerto, ruteador, limitador, rechazos, hilos=HILOS, tope=TOPE):
        self.puerto = puerto
        self.ruteador = ruteador
        self.limitador = limitador
        self.rechazos = rechazos  # respuestas listas para 429 y 503
        self.hilos = hilos
        self.tope = tope
        self.pool = ThreadPoolExecutor(max_workers=hilos, thread_name_prefix="Hilo")
        self.cupos = threading.BoundedSemaphore(tope)
        self.contadores = {"atendidas": 0, "en_curso": 0, "429": 0, "503": 0}
        self.candado = threading.Lock()
        self.apagar = threading.Event()

    def contar(self, clave, cambio=1):
        with self.candado:
            self.contadores[clave] += cambio

    def foto(self):
        with self.candado:
            return dict(self.contadores)

    def iniciar(self):
        escucha = abrir_escucha(self.puerto)
        escucha.settimeout(1)  # permite detener con Ctrl+C
        print(f"Pool: {self.hilos} hilos | Tope: {self.tope} | Límite: {self.limitador.limite} por IP cada {self.limitador.ventana} s")
        try:
            while not self.apagar.is_set():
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

    def detener(self):
        self.apagar.set()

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
                conexion.settimeout(0.5)  # el hilo principal no espera a un cliente lento
                conexion.recv(4096)
                conexion.sendall(self.rechazos[codigo].a_bytes())
            except OSError:
                pass


def abrir_escucha(puerto):
    escucha = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):  # Windows: nadie más puede usar el puerto
        escucha.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
    else:  # Linux y macOS: permite reiniciar enseguida
        escucha.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    escucha.bind(("0.0.0.0", puerto))  # todas las tarjetas de red
    escucha.listen(64)
    return escucha


def ip_local():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))  # no envía nada, solo elige la tarjeta de red
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()
