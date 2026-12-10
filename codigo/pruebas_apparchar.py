import os
import random
import socket
import tempfile
import threading
import time
import unittest
import http.client

import servidor_web
from servidor_puertas import ServidorPuertas
from servidor_web import LimitadorTasa, Respuesta, Ruteador, ServidorWeb
from taquilla import Evento, Localidad, Taquilla

servidor_web.VER_PETICIONES = False


def un_evento(cupo=60, abre_en=0):
    return Evento("prueba", "Evento de prueba", "Teatro", "Teatrino", "Yopal", "Hoy", "Prueba",
                  [Localidad("Única", 30000, cupo)], abre_en=abre_en)


def esperar(condicion, limite=10):
    fin = time.time() + limite
    while time.time() < fin:
        if condicion():
            return True
        time.sleep(0.02)
    return False


def en_paralelo(funcion, argumentos, hilos=50):
    barrera = threading.Barrier(hilos)
    grupos = [argumentos[i::hilos] for i in range(hilos)]

    def trabajo(grupo):
        barrera.wait()  # todos arrancan en el mismo instante
        for argumento in grupo:
            funcion(argumento)

    lista = [threading.Thread(target=trabajo, args=(g,)) for g in grupos]
    for h in lista:
        h.start()
    for h in lista:
        h.join()


def puerto_libre():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    puerto = s.getsockname()[1]
    s.close()
    return puerto


class PruebasTaquilla(unittest.TestCase):
    def comprar_todo(self, taquilla, compradores):
        ordenes = []
        candado = threading.Lock()

        def crear(n):
            orden = taquilla.crear_orden("prueba", "Única", 1, f"Comprador {n}", "")
            with candado:
                ordenes.append(orden)

        en_paralelo(crear, list(range(compradores)))
        self.assertTrue(esperar(lambda: all(o.estado != "en_fila" for o in ordenes)))
        return ordenes

    def test_sin_sobreventa(self):
        taquilla = Taquilla([un_evento(60)], cajeros=4, tiempo=0)
        ordenes = self.comprar_todo(taquilla, 300)
        reservadas = [o for o in ordenes if o.estado == "reservada"]
        self.assertEqual(len(reservadas), 60)
        self.assertEqual(sum(1 for o in ordenes if o.estado == "agotada"), 240)
        en_paralelo(lambda o: taquilla.pagar(o.id), reservadas, hilos=20)
        localidad = taquilla.eventos["prueba"].localidades["Única"]
        self.assertEqual((localidad.vendidas, localidad.reservadas, localidad.disponibles()), (60, 0, 0))
        self.assertEqual(len(taquilla.boletas), 60)

    def test_orden_de_llegada(self):
        taquilla = Taquilla([un_evento(10, abre_en=60)], cajeros=1, tiempo=0)
        ordenes = [taquilla.crear_orden("prueba", "Única", 1, f"C{n}", "") for n in range(30)]
        time.sleep(0.2)
        self.assertTrue(all(o.estado == "en_fila" for o in ordenes))  # antes de abrir nadie atiende
        taquilla.abrir("prueba")
        self.assertTrue(esperar(lambda: all(o.estado != "en_fila" for o in ordenes)))
        self.assertEqual([o.estado for o in ordenes], ["reservada"] * 10 + ["agotada"] * 20)

    def test_ingreso_unico_con_puertas_simultaneas(self):
        taquilla = Taquilla([un_evento(50)], cajeros=4, tiempo=0)
        for orden in self.comprar_todo(taquilla, 50):
            taquilla.pagar(orden.id)
        codigos = list(taquilla.boletas)
        aceptadas = []
        candado = threading.Lock()

        def puerta(nombre):
            for codigo in random.sample(codigos, len(codigos)):
                ok, _ = taquilla.validar("prueba", codigo, nombre)
                if ok:
                    with candado:
                        aceptadas.append(codigo)

        en_paralelo(puerta, [f"Puerta {n}" for n in range(4)], hilos=4)
        self.assertEqual(sorted(aceptadas), sorted(codigos))  # cada boleta entra una sola vez
        self.assertEqual(taquilla.eventos["prueba"].ingresos, 50)

    def test_reserva_vencida_devuelve_el_cupo(self):
        taquilla = Taquilla([un_evento(5)], cajeros=1, tiempo=0, reserva=0.3)
        orden = taquilla.crear_orden("prueba", "Única", 2, "Ana", "")
        self.assertTrue(esperar(lambda: orden.estado == "reservada"))
        localidad = taquilla.eventos["prueba"].localidades["Única"]
        self.assertEqual(localidad.disponibles(), 3)
        time.sleep(0.4)
        self.assertEqual(taquilla.vencer_reservas(), 1)
        self.assertEqual((orden.estado, localidad.disponibles()), ("vencida", 5))
        self.assertFalse(taquilla.pagar(orden.id))

    def test_pago_contra_vencimiento(self):
        taquilla = Taquilla([un_evento(100)], cajeros=4, tiempo=0, reserva=0.15)
        ordenes = self.comprar_todo(taquilla, 100)
        vigilando = threading.Event()

        def vigilante():
            while not vigilando.is_set():
                taquilla.vencer_reservas()

        hilo = threading.Thread(target=vigilante)
        hilo.start()
        en_paralelo(lambda o: taquilla.pagar(o.id), ordenes, hilos=10)
        time.sleep(0.2)
        vigilando.set()
        hilo.join()
        taquilla.vencer_reservas()
        localidad = taquilla.eventos["prueba"].localidades["Única"]
        pagadas = sum(1 for o in ordenes if o.estado == "pagada")
        self.assertEqual(pagadas + sum(1 for o in ordenes if o.estado == "vencida"), 100)
        self.assertEqual((localidad.vendidas, localidad.reservadas), (pagadas, 0))
        self.assertEqual(len(taquilla.boletas), pagadas)

    def test_persistencia(self):
        archivo = os.path.join(tempfile.mkdtemp(), "datos.json")
        taquilla = Taquilla([un_evento(20)], archivo=archivo, cajeros=2, tiempo=0)
        ordenes = self.comprar_todo(taquilla, 12)
        for orden in ordenes[:8]:
            taquilla.pagar(orden.id)
        codigo = next(iter(taquilla.boletas))
        taquilla.validar("prueba", codigo, "Puerta 1")
        self.assertTrue(taquilla.guardar())
        copia = Taquilla([un_evento(20)], archivo=archivo, cajeros=2, tiempo=0)
        self.assertEqual(copia.cargar(), 12)
        localidad = copia.eventos["prueba"].localidades["Única"]
        self.assertEqual((localidad.vendidas, localidad.reservadas, copia.eventos["prueba"].ingresos), (8, 4, 1))
        self.assertFalse(copia.validar("prueba", codigo, "Puerta 2")[0])


class PruebasRed(unittest.TestCase):
    def arrancar(self, limite=1000, tope=16, hilos=8):
        def lento(peticion):
            time.sleep(1)
            return Respuesta("200 OK", "lento", tipo="text/plain")

        ruteador = Ruteador(lambda p: Respuesta("404 Not Found", "no existe"))
        ruteador.agregar("/ping", lambda p: Respuesta("200 OK", "pong", tipo="text/plain"))
        ruteador.agregar("/lento", lento)
        rechazos = {"429": Respuesta("429 Too Many Requests", "429"), "503": Respuesta("503 Service Unavailable", "503")}
        puerto = puerto_libre()
        servidor = ServidorWeb(puerto, ruteador, LimitadorTasa(limite, 10), rechazos, hilos=hilos, tope=tope)
        threading.Thread(target=servidor.iniciar, daemon=True).start()
        time.sleep(0.3)
        self.addCleanup(servidor.detener)
        return puerto

    def pedir(self, puerto, ruta):
        conexion = http.client.HTTPConnection("127.0.0.1", puerto, timeout=10)
        conexion.request("GET", ruta)
        codigo = conexion.getresponse().status
        conexion.close()
        return codigo

    def test_limitador_responde_429(self):
        puerto = self.arrancar(limite=3)
        self.assertEqual([self.pedir(puerto, "/ping") for _ in range(5)], [200, 200, 200, 429, 429])

    def test_tope_responde_503(self):
        puerto = self.arrancar(tope=2, hilos=2)
        codigos = []
        candado = threading.Lock()

        def pedir(_):
            codigo = self.pedir(puerto, "/lento")
            with candado:
                codigos.append(codigo)

        en_paralelo(pedir, list(range(5)), hilos=5)
        self.assertEqual(codigos.count(200), 2)
        self.assertEqual(codigos.count(503), 3)

    def test_puertas_simultaneas_aceptan_una_sola_vez(self):
        taquilla = Taquilla([un_evento(5)], cajeros=1, tiempo=0)
        orden = taquilla.crear_orden("prueba", "Única", 1, "Ana", "")
        esperar(lambda: orden.estado == "reservada")
        taquilla.pagar(orden.id)
        codigo = orden.boletas[0]
        puerto = puerto_libre()
        threading.Thread(target=ServidorPuertas(puerto, taquilla).iniciar, daemon=True).start()
        time.sleep(0.3)
        respuestas = []
        candado = threading.Lock()

        def puerta(nombre):
            with socket.create_connection(("127.0.0.1", puerto)) as conexion:
                lector = conexion.makefile("r", encoding="utf-8")
                conexion.sendall(f"HOLA prueba {nombre}\n".encode())
                while not lector.readline().startswith("OK"):
                    pass  # un aviso de INGRESOS de otra puerta puede llegar antes
                conexion.sendall(f"VALIDAR {codigo}\n".encode())
                linea = lector.readline()
                while not linea.startswith(("ACEPTADA", "RECHAZADA")):
                    linea = lector.readline()
                with candado:
                    respuestas.append(linea.split()[0])

        en_paralelo(puerta, [f"Puerta {n}" for n in range(4)], hilos=4)
        self.assertEqual(sorted(respuestas), ["ACEPTADA", "RECHAZADA", "RECHAZADA", "RECHAZADA"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
