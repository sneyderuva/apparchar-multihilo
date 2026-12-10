import asyncio
import socket
import sys
import threading
import time

import servidor_web
from servidor_web import LimitadorTasa, Respuesta, Ruteador, ServidorWeb

CLIENTES = int(sys.argv[1]) if len(sys.argv) > 1 else 100
ESPERA = 1.0  # cada petición espera 1 s (como esperar a la pasarela de pagos)
RESPUESTA = b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\nConnection: close\r\n\r\nok"


def servidor_pool(puerto):  # 1) el modelo del proyecto: pool de 8 hilos
    def espera(peticion):
        time.sleep(ESPERA)
        return Respuesta("200 OK", "ok", tipo="text/plain")

    servidor_web.VER_PETICIONES = False
    ruteador = Ruteador(lambda peticion: Respuesta("404 Not Found", "no existe"))
    ruteador.agregar("/espera", espera)
    servidor = ServidorWeb(puerto, ruteador, LimitadorTasa(10 ** 6, 10), {}, hilos=8, tope=10 ** 6)
    threading.Thread(target=servidor.iniciar, daemon=True).start()


def servidor_hilo_por_cliente(puerto):  # 2) un hilo nuevo por cada conexión
    escucha = socket.socket()
    escucha.bind(("127.0.0.1", puerto))
    escucha.listen(1024)

    def atender(conexion):
        with conexion:
            conexion.recv(4096)
            time.sleep(ESPERA)
            conexion.sendall(RESPUESTA)

    def aceptar():
        while True:
            conexion, _ = escucha.accept()
            threading.Thread(target=atender, args=(conexion,), daemon=True).start()

    threading.Thread(target=aceptar, daemon=True).start()


def servidor_asyncio(puerto):  # 3) asyncio: un solo hilo con un bucle de eventos
    async def atender(lector, escritor):
        await lector.read(4096)
        await asyncio.sleep(ESPERA)  # mientras espera, el bucle atiende a los demás
        escritor.write(RESPUESTA)
        await escritor.drain()
        escritor.close()

    async def principal():
        servidor = await asyncio.start_server(atender, "127.0.0.1", puerto, backlog=1024)
        async with servidor:
            await servidor.serve_forever()

    threading.Thread(target=lambda: asyncio.run(principal()), daemon=True).start()


async def una_peticion(puerto):
    lector, escritor = await asyncio.open_connection("127.0.0.1", puerto)
    escritor.write(b"GET /espera HTTP/1.1\r\nHost: apparchar\r\n\r\n")
    await escritor.drain()
    datos = await lector.read()
    escritor.close()
    return datos.startswith(b"HTTP/1.1 200")


async def carga(puerto):
    return sum(await asyncio.gather(*[una_peticion(puerto) for _ in range(CLIENTES)]))


def medir(puerto):
    base = threading.active_count()
    pico = [base]
    listo = threading.Event()

    def contar_hilos():
        while not listo.is_set():
            pico[0] = max(pico[0], threading.active_count())
            time.sleep(0.01)

    threading.Thread(target=contar_hilos, daemon=True).start()
    inicio = time.perf_counter()
    exitosas = asyncio.run(carga(puerto))
    segundos = time.perf_counter() - inicio
    listo.set()
    return exitosas, segundos, pico[0] - base - 1  # sin contar el hilo que cuenta


modelos = [("Pool de 8 hilos (proyecto)", servidor_pool, 8201),
           ("Un hilo por cliente", servidor_hilo_por_cliente, 8202),
           ("asyncio (un solo hilo)", servidor_asyncio, 8203)]
for _, arrancar, puerto in modelos:
    arrancar(puerto)
time.sleep(0.5)
print(f"{CLIENTES} clientes al mismo tiempo; cada petición espera {ESPERA:.0f} s\n")
print(f"{'Modelo':<28}{'Exitosas':>9}{'Tiempo':>10}{'Hilos extra':>13}")
for nombre, _, puerto in modelos:
    exitosas, segundos, hilos = medir(puerto)
    print(f"{nombre:<28}{exitosas:>9}{segundos:>9.1f}s{hilos:>13}")
print("\nEl pool protege la memoria pero atiende de a 8; un hilo por cliente es rápido pero crea un hilo por")
print("conexión; asyncio atiende a todos a la vez con un solo hilo: por eso la lámina 06 lo propone a gran escala.")
