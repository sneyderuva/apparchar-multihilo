import html
import json
import threading
import time

import plantillas
from datos import crear_eventos
from servidor_puertas import MAX_PUERTAS, ServidorPuertas
from servidor_web import (HILOS, LIMITE, TOPE, VENTANA, LimitadorTasa, Respuesta, Ruteador,
                          ServidorWeb, ip_local, redirigir)
from taquilla import CAJEROS, MAXIMO_POR_ORDEN, Taquilla

PUERTO = 8080
PUERTO_PUERTAS = 9090
ARCHIVO = "apparchar_datos.json"
COMPRAS_POR_MINUTO = 5  # compras permitidas por IP cada 60 s

DIRECCION = f"http://{ip_local()}:{PUERTO}"
CONFIG = {"hilos": HILOS, "tope": TOPE, "limite": LIMITE, "ventana": VENTANA, "cajeros": CAJEROS}


def hilo():
    return threading.current_thread().name


def json_ok(datos):
    return Respuesta("200 OK", json.dumps(datos, ensure_ascii=False), tipo="application/json")


def aviso(codigo, titulo, texto, peticion=None, refresco=0):
    ip = peticion.ip if peticion else ""
    estado = {"400": "400 Bad Request", "404": "404 Not Found", "429": "429 Too Many Requests",
              "503": "503 Service Unavailable"}[codigo]
    return Respuesta(estado, plantillas.aviso(codigo, titulo, texto, hilo() if peticion else "", ip, refresco))


def no_encontrada(peticion):
    ruta = html.escape(peticion.ruta)
    return aviso("404", "Página no encontrada", f"La ruta {ruta} no existe.", peticion)


def inicio(peticion):
    eventos = list(taquilla.eventos.values())
    fotos = [taquilla.foto_evento(e) for e in eventos]
    return Respuesta("200 OK", plantillas.cartelera(eventos, fotos, DIRECCION, CONFIG, hilo(), peticion.ip))


def ver_evento(peticion):
    evento = taquilla.eventos.get(peticion.dato("id"))
    if evento is None:
        return no_encontrada(peticion)
    foto = taquilla.foto_evento(evento)
    return Respuesta("200 OK", plantillas.detalle_evento(evento, foto, MAXIMO_POR_ORDEN, hilo(), peticion.ip))


def comprar(peticion):
    if peticion.metodo != "POST":
        return redirigir("/")
    if not limitador_compras.permitir(peticion.ip):
        servidor.contar("429")
        return aviso("429", "Demasiadas compras",
                     f"Desde una misma IP se permiten {COMPRAS_POR_MINUTO} compras por minuto.", peticion)
    try:
        orden = taquilla.crear_orden(peticion.dato("evento"), peticion.dato("localidad"),
                                     int(peticion.dato("cantidad", "1")), peticion.dato("nombre"),
                                     peticion.dato("correo"))
    except ValueError as error:
        return aviso("400", "No se pudo tomar el turno", html.escape(str(error)), peticion)
    return redirigir(f"/orden?id={orden.id}")


def ver_orden(peticion):
    orden = taquilla.buscar_orden(peticion.dato("id"))
    if orden is None:
        return no_encontrada(peticion)
    foto = taquilla.foto_orden(orden)
    return Respuesta("200 OK", plantillas.vista_orden(foto, taquilla.foto_evento(orden.evento), hilo(), peticion.ip))


def pagar(peticion):
    if peticion.metodo == "POST":
        taquilla.pagar(peticion.dato("id"))
    return redirigir(f"/orden?id={peticion.dato('id')}")


def ver_boleta(peticion):
    boleta = taquilla.buscar_boleta(peticion.dato("codigo"))
    if boleta is None:
        return no_encontrada(peticion)
    evento = taquilla.eventos[boleta.evento]
    return Respuesta("200 OK", plantillas.vista_boleta(boleta, evento, hilo(), peticion.ip))


def ver_panel(peticion):
    return Respuesta("200 OK", plantillas.panel(CONFIG, hilo(), peticion.ip))


def abrir_venta(peticion):
    if peticion.metodo == "POST" and peticion.dato("id") in taquilla.eventos:
        taquilla.abrir(peticion.dato("id"))
        print(f"El organizador abrió la venta de {peticion.dato('id')}")
    return redirigir("/panel")


def api_eventos(peticion):
    return json_ok([taquilla.foto_evento(e) for e in taquilla.eventos.values()])


def api_evento(peticion):
    evento = taquilla.eventos.get(peticion.dato("id"))
    if evento is None:
        return no_encontrada(peticion)
    return json_ok(taquilla.foto_evento(evento))


def api_orden(peticion):
    orden = taquilla.buscar_orden(peticion.dato("id"))
    if orden is None:
        return no_encontrada(peticion)
    return json_ok(taquilla.foto_orden(orden))


def api_panel(peticion):
    servidor_foto = servidor.foto()
    servidor_foto["tope"] = TOPE
    return json_ok({"servidor": servidor_foto, "puertas": puertas.foto(), "guardado": taquilla.guardado,
                    "eventos": [taquilla.foto_evento(e) for e in taquilla.eventos.values()]})


def ping(peticion):
    return json_ok({"respuesta": "pong", "hilo": hilo()})


def tarea_lenta(peticion):
    time.sleep(2)  # simula una tarea pesada
    return json_ok({"tarea": "terminada en 2 s", "hilo": hilo()})


taquilla = Taquilla(crear_eventos(), archivo=ARCHIVO)
limitador = LimitadorTasa(LIMITE, VENTANA)
limitador_compras = LimitadorTasa(COMPRAS_POR_MINUTO, 60)

ruteador = Ruteador(no_encontrada)
ruteador.agregar("/", inicio)
ruteador.agregar("/evento", ver_evento)
ruteador.agregar("/comprar", comprar)
ruteador.agregar("/orden", ver_orden)
ruteador.agregar("/pagar", pagar)
ruteador.agregar("/boleta", ver_boleta)
ruteador.agregar("/panel", ver_panel)
ruteador.agregar("/abrir", abrir_venta)
ruteador.agregar("/api/eventos", api_eventos)
ruteador.agregar("/api/evento", api_evento)
ruteador.agregar("/api/orden", api_orden)
ruteador.agregar("/api/panel", api_panel)
ruteador.agregar("/ping", ping)
ruteador.agregar("/lento", tarea_lenta)

rechazos = {
    "429": aviso("429", "Demasiadas peticiones", f"Tu IP superó {LIMITE} peticiones en {VENTANA} s. Reintento en 3 s.",
                 refresco=3),
    "503": aviso("503", "Servidor ocupado", f"Los {TOPE} cupos del servidor están llenos. Reintento en 3 s.",
                 refresco=3),
}
servidor = ServidorWeb(PUERTO, ruteador, limitador, rechazos)
puertas = ServidorPuertas(PUERTO_PUERTAS, taquilla)

if __name__ == "__main__":
    cargadas = taquilla.cargar()
    print("Apparchar · boletería bajo carga")
    print(f"Órdenes recuperadas del disco: {cargadas}")
    print(f"Desde otro equipo abre: {DIRECCION}  ·  panel: {DIRECCION}/panel")
    print(f"Puertas: lectores en el puerto {PUERTO_PUERTAS} (máximo {MAX_PUERTAS})")
    threading.Thread(target=puertas.iniciar, name="Puertas", daemon=True).start()
    threading.Thread(target=taquilla.vigilar, args=([limitador, limitador_compras],), name="Vigilante", daemon=True).start()
    servidor.iniciar()
    taquilla.guardar()
    print(f"Datos guardados en {ARCHIVO}")
