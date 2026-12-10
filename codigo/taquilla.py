import json
import os
import queue
import secrets
import threading
import time

CAJEROS = 3          # hilos que atienden la fila de cada evento
TIEMPO_CAJERO = 0.3  # segundos que tarda un cajero con cada orden
RESERVA = 90         # segundos para pagar antes de perder el cupo
MAXIMO_POR_ORDEN = 4


class Localidad:
    def __init__(self, nombre, precio, cupo):
        self.nombre = nombre
        self.precio = precio
        self.cupo = cupo
        self.vendidas = 0
        self.reservadas = 0

    def disponibles(self):
        return self.cupo - self.vendidas - self.reservadas


class Evento:
    def __init__(self, ident, nombre, categoria, lugar, municipio, fecha, descripcion, localidades, abre_en=0):
        self.ident = ident
        self.nombre = nombre
        self.categoria = categoria
        self.lugar = lugar
        self.municipio = municipio
        self.fecha = fecha
        self.descripcion = descripcion
        self.localidades = {l.nombre: l for l in localidades}
        self.apertura = time.time() + abre_en
        self.abierta = threading.Event()   # los cajeros esperan esta señal
        self.candado = threading.Lock()    # protege cupos, reservas e ingresos del evento
        self.reservas = {}                 # id de orden -> orden reservada
        self.ingresos = 0
        if abre_en <= 0:
            self.abierta.set()

    def aforo(self):
        return sum(l.cupo for l in self.localidades.values())


class Orden:
    def __init__(self, evento, localidad, cantidad, nombre, correo):
        self.id = secrets.token_urlsafe(6)
        self.evento = evento
        self.localidad = localidad
        self.cantidad = cantidad
        self.nombre = nombre
        self.correo = correo
        self.turno = 0
        self.estado = "en_fila"  # en_fila, reservada, pagada, agotada o vencida
        self.creada = time.time()
        self.vence = 0
        self.boletas = []

    def total(self):
        return self.cantidad * self.evento.localidades[self.localidad].precio


class Boleta:
    def __init__(self, codigo, orden, evento, localidad, titular, estado="vigente", puerta="", hora=""):
        self.codigo = codigo
        self.orden = orden
        self.evento = evento
        self.localidad = localidad
        self.titular = titular
        self.estado = estado  # vigente o usada
        self.puerta = puerta
        self.hora = hora


def nuevo_codigo():
    texto = secrets.token_hex(4).upper()
    return f"AP-{texto[:4]}-{texto[4:]}"


class FilaVirtual:
    def __init__(self, taquilla, evento, cajeros, tiempo):
        self.taquilla = taquilla
        self.evento = evento
        self.tiempo = tiempo
        self.cola = queue.Queue()
        self.candado = threading.Lock()
        self.turnos = 0
        self.atendidos = 0
        self.ocupados = 0
        for i in range(cajeros):
            hilo = threading.Thread(target=self.cajero, name=f"Cajero_{i + 1}_{evento.ident}", daemon=True)
            hilo.start()

    def tomar_turno(self, orden):
        with self.candado:
            self.turnos += 1
            orden.turno = self.turnos
            self.cola.put(orden)  # dentro del candado: el turno y el orden en la cola coinciden

    def posicion(self, orden):
        with self.candado:
            return max(orden.turno - self.atendidos, 0)

    def foto(self):
        with self.candado:
            return {"en_fila": self.turnos - self.atendidos, "cajeros_ocupados": self.ocupados,
                    "atendidos": self.atendidos}

    def cajero(self):
        self.evento.abierta.wait()  # antes de la apertura nadie atiende
        while True:
            orden = self.cola.get()
            with self.candado:
                self.atendidos += 1
                self.ocupados += 1
            time.sleep(self.tiempo)  # valida los datos y crea el cobro
            self.taquilla.reservar(orden)
            with self.candado:
                self.ocupados -= 1


class Taquilla:
    # Regla para evitar deadlocks: si se necesitan los dos candados,
    # primero el del evento y después el de la taquilla. Nunca al revés.
    def __init__(self, eventos, archivo=None, cajeros=CAJEROS, tiempo=TIEMPO_CAJERO, reserva=RESERVA):
        self.eventos = {e.ident: e for e in eventos}
        self.ordenes = {}
        self.boletas = {}
        self.candado = threading.Lock()  # protege órdenes y boletas
        self.candado_archivo = threading.Lock()
        self.archivo = archivo
        self.reserva = reserva
        self.cambios = False
        self.guardado = "sin guardar"
        self.filas = {e.ident: FilaVirtual(self, e, cajeros, tiempo) for e in eventos}

    def crear_orden(self, evento_id, localidad, cantidad, nombre, correo):
        evento = self.eventos.get(evento_id)
        if evento is None or localidad not in evento.localidades:
            raise ValueError("El evento o la localidad no existen.")
        if not 1 <= cantidad <= MAXIMO_POR_ORDEN:
            raise ValueError(f"Cada orden lleva de 1 a {MAXIMO_POR_ORDEN} boletas.")
        if not nombre:
            raise ValueError("Falta el nombre del comprador.")
        orden = Orden(evento, localidad, cantidad, nombre[:60], correo[:80])
        with self.candado:
            self.ordenes[orden.id] = orden
            self.cambios = True
        self.filas[evento.ident].tomar_turno(orden)
        return orden

    def reservar(self, orden):  # lo llama un cajero
        evento = orden.evento
        localidad = evento.localidades[orden.localidad]
        with evento.candado:
            with self.candado:
                if localidad.disponibles() >= orden.cantidad:  # verificar y descontar, sin soltar el candado
                    localidad.reservadas += orden.cantidad
                    orden.estado = "reservada"
                    orden.vence = time.time() + self.reserva
                    evento.reservas[orden.id] = orden
                else:
                    orden.estado = "agotada"
                self.cambios = True

    def pagar(self, orden_id):  # lo llama un hilo del pool cuando el comprador paga
        orden = self.buscar_orden(orden_id)
        if orden is None:
            return False
        evento = orden.evento
        localidad = evento.localidades[orden.localidad]
        with evento.candado:
            if orden.estado != "reservada" or time.time() > orden.vence:
                return False
            localidad.reservadas -= orden.cantidad
            localidad.vendidas += orden.cantidad
            del evento.reservas[orden.id]
            with self.candado:
                for _ in range(orden.cantidad):
                    codigo = nuevo_codigo()
                    while codigo in self.boletas:
                        codigo = nuevo_codigo()
                    self.boletas[codigo] = Boleta(codigo, orden.id, evento.ident, orden.localidad, orden.nombre)
                    orden.boletas.append(codigo)
                orden.estado = "pagada"
                self.cambios = True
        return True

    def vencer_reservas(self):  # lo llama el vigilante
        ahora = time.time()
        vencidas = 0
        for evento in self.eventos.values():
            with evento.candado:
                for orden in list(evento.reservas.values()):
                    if ahora > orden.vence:
                        evento.localidades[orden.localidad].reservadas -= orden.cantidad
                        del evento.reservas[orden.id]
                        with self.candado:
                            orden.estado = "vencida"
                            self.cambios = True
                        vencidas += 1
        return vencidas

    def validar(self, evento_id, codigo, puerta):  # lo llama el hilo de una puerta
        evento = self.eventos.get(evento_id)
        boleta = self.buscar_boleta(codigo)
        if evento is None:
            return False, "evento desconocido"
        if boleta is None:
            return False, "la boleta no existe"
        if boleta.evento != evento_id:
            return False, "la boleta es de otro evento"
        with evento.candado:
            if boleta.estado == "usada":  # verificar y marcar, sin soltar el candado
                return False, f"ya entró por {boleta.puerta} a las {boleta.hora}"
            with self.candado:
                boleta.estado = "usada"
                boleta.puerta = puerta
                boleta.hora = time.strftime("%H:%M:%S")
                self.cambios = True
            evento.ingresos += 1
        return True, f"{boleta.localidad} · {boleta.titular}"

    def abrir(self, evento_id):
        evento = self.eventos[evento_id]
        evento.apertura = min(evento.apertura, time.time())
        evento.abierta.set()

    def buscar_orden(self, orden_id):
        with self.candado:
            return self.ordenes.get(orden_id)

    def buscar_boleta(self, codigo):
        with self.candado:
            return self.boletas.get(codigo.strip().upper())

    def foto_orden(self, orden):
        with self.candado:
            datos = {"id": orden.id, "estado": orden.estado, "evento": orden.evento.ident,
                     "nombre_evento": orden.evento.nombre, "localidad": orden.localidad,
                     "cantidad": orden.cantidad, "total": orden.total(), "comprador": orden.nombre,
                     "turno": orden.turno, "boletas": list(orden.boletas),
                     "vence_en": max(0, round(orden.vence - time.time())) if orden.estado == "reservada" else 0}
        datos["posicion"] = self.filas[orden.evento.ident].posicion(orden) if datos["estado"] == "en_fila" else 0
        return datos

    def foto_evento(self, evento):
        with evento.candado:
            localidades = [{"nombre": l.nombre, "precio": l.precio, "cupo": l.cupo, "vendidas": l.vendidas,
                            "reservadas": l.reservadas, "disponibles": l.disponibles()}
                           for l in evento.localidades.values()]
            ingresos = evento.ingresos
        datos = {"id": evento.ident, "nombre": evento.nombre, "abierta": evento.abierta.is_set(),
                 "abre_en": max(0, round(evento.apertura - time.time())), "aforo": evento.aforo(),
                 "vendidas": sum(l["vendidas"] for l in localidades),
                 "reservadas": sum(l["reservadas"] for l in localidades),
                 "disponibles": sum(l["disponibles"] for l in localidades),
                 "ingresos": ingresos, "localidades": localidades}
        datos.update(self.filas[evento.ident].foto())
        return datos

    def vigilar(self, limitadores=(), cada=1.0):  # hilo vigilante
        ultimo = time.time()
        while True:
            time.sleep(cada)
            for evento in self.eventos.values():
                if not evento.abierta.is_set() and time.time() >= evento.apertura:
                    evento.abierta.set()
                    print(f"Abre la venta: {evento.nombre}")
            vencidas = self.vencer_reservas()
            if vencidas:
                print(f"Vigilante: {vencidas} reservas vencidas devolvieron su cupo")
            for limitador in limitadores:
                limitador.limpiar()
            if self.archivo and time.time() - ultimo >= 3:
                self.guardar()
                ultimo = time.time()

    def guardar(self):
        with self.candado:  # la foto se toma dentro del candado...
            if not self.cambios:
                return False
            datos = {"ordenes": [{"id": o.id, "evento": o.evento.ident, "localidad": o.localidad,
                                  "cantidad": o.cantidad, "nombre": o.nombre, "correo": o.correo,
                                  "turno": o.turno, "estado": o.estado, "creada": o.creada,
                                  "vence": o.vence, "boletas": list(o.boletas)}
                                 for o in self.ordenes.values()],
                     "boletas": [dict(vars(b)) for b in self.boletas.values()]}
            self.cambios = False
        with self.candado_archivo:  # ...y el disco se escribe afuera, de a un hilo
            temporal = self.archivo + ".tmp"
            with open(temporal, "w", encoding="utf-8") as archivo:
                json.dump(datos, archivo, ensure_ascii=False, indent=1)
            os.replace(temporal, self.archivo)
            self.guardado = time.strftime("%H:%M:%S")
        return True

    def cargar(self):  # se llama una vez, antes de abrir los servidores
        if not self.archivo or not os.path.exists(self.archivo):
            return 0
        with open(self.archivo, encoding="utf-8") as archivo:
            datos = json.load(archivo)
        pendientes = []
        for d in datos["ordenes"]:
            evento = self.eventos.get(d["evento"])
            if evento is None or d["localidad"] not in evento.localidades:
                continue
            orden = Orden(evento, d["localidad"], d["cantidad"], d["nombre"], d["correo"])
            orden.id, orden.turno, orden.estado = d["id"], d["turno"], d["estado"]
            orden.creada, orden.vence, orden.boletas = d["creada"], d["vence"], d["boletas"]
            localidad = evento.localidades[orden.localidad]
            if orden.estado == "pagada":
                localidad.vendidas += orden.cantidad
            elif orden.estado == "reservada":
                localidad.reservadas += orden.cantidad
                evento.reservas[orden.id] = orden
            elif orden.estado == "en_fila":
                pendientes.append(orden)
            self.ordenes[orden.id] = orden
        for d in datos["boletas"]:
            boleta = Boleta(**d)
            self.boletas[boleta.codigo] = boleta
            if boleta.estado == "usada" and boleta.evento in self.eventos:
                self.eventos[boleta.evento].ingresos += 1
        for orden in sorted(pendientes, key=lambda o: o.turno):
            self.filas[orden.evento.ident].tomar_turno(orden)
        return len(self.ordenes)
