import sys
import time
import socket
import http.client
from concurrent.futures import ThreadPoolExecutor

CANTIDAD = 50
SIGNIFICADO = {200: "atendidas por el pool",
               429: "frenadas por el limitador de tasa",
               503: "rechazadas por el tope del servidor",
               0: "sin respuesta"}


def ip_local():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))  # no envía nada, solo elige la tarjeta de red
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


RUTA = sys.argv[1] if len(sys.argv) > 1 else "/lento"
SERVIDOR = sys.argv[2] if len(sys.argv) > 2 else ip_local()


def pedir(numero):
    try:
        conexion = http.client.HTTPConnection(SERVIDOR, 8080, timeout=30)
        conexion.request("GET", RUTA)
        respuesta = conexion.getresponse()
        hilo = respuesta.getheader("X-Hilo", "")
        conexion.close()
        return respuesta.status, hilo
    except (OSError, http.client.HTTPException):
        return 0, ""


print(f"Lanzando {CANTIDAD} peticiones a la vez a http://{SERVIDOR}:8080{RUTA}")
inicio = time.time()
with ThreadPoolExecutor(max_workers=CANTIDAD) as pool:
    resultados = list(pool.map(pedir, range(CANTIDAD)))
print(f"Terminó en {time.time() - inicio:.1f} segundos")
codigos = [codigo for codigo, hilo in resultados]
for codigo in sorted(set(codigos)):
    print(f"  {codigos.count(codigo):>3} con código {codigo}: {SIGNIFICADO.get(codigo, 'otro')}")
hilos = sorted({hilo for codigo, hilo in resultados if hilo})
print(f"  Hilos del pool que respondieron: {len(hilos)} ({', '.join(hilos)})")
