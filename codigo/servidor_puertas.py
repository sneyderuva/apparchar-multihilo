import threading

from servidor_web import abrir_escucha

MAX_PUERTAS = 6  # puertas conectadas al mismo tiempo


class ServidorPuertas:
    def __init__(self, puerto, taquilla):
        self.puerto = puerto
        self.taquilla = taquilla
        self.puertas = {}  # conexión -> [nombre, evento, candado de envío]
        self.candado = threading.Lock()
        self.cupos = threading.BoundedSemaphore(MAX_PUERTAS)

    def iniciar(self):
        escucha = abrir_escucha(self.puerto)
        while True:
            conexion, direccion = escucha.accept()
            if not self.cupos.acquire(blocking=False):
                self.enviar_directo(conexion, f"LLENO ya hay {MAX_PUERTAS} puertas conectadas")
                conexion.close()
                continue
            hilo = threading.Thread(target=self.atender, args=(conexion, direccion[0]), daemon=True)
            hilo.start()  # un hilo por puerta: son pocas y siempre conectadas

    def atender(self, conexion, ip):
        nombre = ip
        with self.candado:
            self.puertas[conexion] = [nombre, "", threading.Lock()]
        try:
            for linea in conexion.makefile("r", encoding="utf-8"):
                comando, _, resto = linea.strip().partition(" ")
                if comando == "EVENTOS":
                    lista = ";".join(f"{e.ident}|{e.nombre}" for e in self.taquilla.eventos.values())
                    self.enviar(conexion, f"EVENTOS {lista}")
                elif comando == "HOLA":
                    evento_id, _, nombre = resto.partition(" ")
                    self.registrar(conexion, evento_id, nombre.strip()[:30] or ip)
                elif comando == "VALIDAR":
                    self.validar(conexion, resto)
                elif comando == "CHAO":
                    break
                else:
                    self.enviar(conexion, "ERROR comando desconocido")
        except (OSError, UnicodeDecodeError):
            pass  # la puerta se cayó o cerró la conexión
        finally:
            with self.candado:
                nombre = self.puertas.pop(conexion)[0]
            conexion.close()
            self.cupos.release()
            print(f"Puerta «{nombre}» se desconectó")

    def registrar(self, conexion, evento_id, nombre):
        evento = self.taquilla.eventos.get(evento_id)
        if evento is None:
            self.enviar(conexion, "ERROR evento desconocido")
            return
        with self.candado:
            self.puertas[conexion][0] = nombre
            self.puertas[conexion][1] = evento_id
        foto = self.taquilla.foto_evento(evento)
        print(f"Puerta «{nombre}» abierta para {evento.nombre}")
        self.enviar(conexion, f"OK {evento.nombre}|{foto['ingresos']}|{foto['vendidas']}")

    def validar(self, conexion, codigo):
        with self.candado:
            nombre, evento_id, _ = self.puertas[conexion]
        if not evento_id:
            self.enviar(conexion, "ERROR primero se abre la puerta con HOLA")
            return
        aceptada, detalle = self.taquilla.validar(evento_id, codigo, nombre)
        if aceptada:
            self.enviar(conexion, f"ACEPTADA {codigo.upper()}|{detalle}")
            foto = self.taquilla.foto_evento(self.taquilla.eventos[evento_id])
            self.difundir(evento_id, f"INGRESOS {foto['ingresos']}|{foto['vendidas']}")
        else:
            self.enviar(conexion, f"RECHAZADA {codigo.upper()}|{detalle}")

    def difundir(self, evento_id, texto):
        with self.candado:  # se copia la lista y se envía afuera del candado
            destinos = [c for c, datos in self.puertas.items() if datos[1] == evento_id]
        for conexion in destinos:
            self.enviar(conexion, texto)

    def enviar(self, conexion, texto):
        with self.candado:
            datos = self.puertas.get(conexion)
        if datos is None:
            return
        with datos[2]:  # dos hilos no escriben a la vez en el mismo socket
            self.enviar_directo(conexion, texto)

    def enviar_directo(self, conexion, texto):
        try:
            conexion.sendall((texto + "\n").encode("utf-8"))
        except OSError:
            pass

    def foto(self):
        with self.candado:
            return [{"nombre": d[0], "evento": d[1]} for d in self.puertas.values()]
