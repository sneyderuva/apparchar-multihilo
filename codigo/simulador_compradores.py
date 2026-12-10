import http.client
import json
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode

EVENTO = sys.argv[1] if len(sys.argv) > 1 else "standup-llanero"
COMPRADORES = int(sys.argv[2]) if len(sys.argv) > 2 else 200
SERVIDOR = sys.argv[3] if len(sys.argv) > 3 else "127.0.0.1"
UNA_IP = "--una-ip" in sys.argv
PUERTO = 8080
PAGAN = 0.9  # proporción de compradores que pagan su reserva


def ip_de(numero):
    if UNA_IP or not SERVIDOR.startswith("127."):
        return None  # todos salen con la IP real del equipo
    return f"127.0.{numero // 250 + 1}.{numero % 250 + 2}"  # cada comprador con su propia IP local


def pedir(metodo, ruta, ip, datos=None):
    origen = (ip, 0) if ip else None
    conexion = http.client.HTTPConnection(SERVIDOR, PUERTO, timeout=30, source_address=origen)
    try:
        cuerpo = urlencode(datos) if datos else None
        cabeceras = {"Content-Type": "application/x-www-form-urlencoded"} if datos else {}
        conexion.request(metodo, ruta, body=cuerpo, headers=cabeceras)
        respuesta = conexion.getresponse()
        return respuesta.status, respuesta.getheader("Location", ""), respuesta.read().decode()
    except (OSError, http.client.HTTPException):
        return 0, "", ""
    finally:
        conexion.close()


def esperar(orden, ip, finales):
    while True:
        codigo, _, texto = pedir("GET", f"/api/orden?id={orden}", ip)
        if codigo == 200:
            datos = json.loads(texto)
            if datos["estado"] in finales:
                return datos
        time.sleep(0.8 + random.random() * 0.4)


def comprador(numero):
    ip = ip_de(numero)
    inicio = time.time()
    rechazos = 0
    for _ in range(8):
        codigo, destino, _ = pedir("POST", "/comprar", ip, {"evento": EVENTO, "localidad": LOCALIDAD, "cantidad": 1,
                                                          "nombre": f"Comprador {numero}",
                                                          "correo": f"comprador{numero}@ejemplo.co"})
        if codigo == 303:
            break
        rechazos += 1  # 429 o 503: espera y reintenta, como haría una persona
        time.sleep(1 + random.random())
    else:
        return {"resultado": "sin servicio", "rechazos": rechazos, "segundos": time.time() - inicio, "turno": 0}
    orden = destino.split("id=")[1]
    datos = esperar(orden, ip, ("reservada", "agotada"))
    resultado = datos["estado"]
    if resultado == "reservada":
        if random.random() < PAGAN:
            pedir("POST", "/pagar", ip, {"id": orden})
            resultado = esperar(orden, ip, ("pagada", "vencida"))["estado"]
        else:
            resultado = "sin pagar"
    return {"resultado": resultado, "rechazos": rechazos, "segundos": time.time() - inicio, "turno": datos["turno"]}


codigo, _, texto = pedir("GET", f"/api/evento?id={EVENTO}", None)
if codigo != 200:
    sys.exit(f"No se pudo leer el evento {EVENTO} en http://{SERVIDOR}:{PUERTO} (código {codigo})")
evento = json.loads(texto)
LOCALIDAD = evento["localidades"][0]["nombre"]
print(f"Venta flash: {COMPRADORES} compradores para {evento['disponibles']} cupos de «{evento['nombre']}» ({LOCALIDAD})")
if not evento["abierta"]:
    print(f"La venta abre en {evento['abre_en']} s: los compradores toman turno y esperan la apertura")
inicio = time.time()
with ThreadPoolExecutor(max_workers=COMPRADORES) as pool:
    resultados = list(pool.map(comprador, range(COMPRADORES)))
print(f"Terminó en {time.time() - inicio:.1f} s")
for estado in ("pagada", "sin pagar", "agotada", "vencida", "sin servicio"):
    cantidad = sum(1 for r in resultados if r["resultado"] == estado)
    if cantidad:
        print(f"  {cantidad:>4} {estado}")
pagadas = [r for r in resultados if r["resultado"] == "pagada"]
if pagadas:
    turnos = sorted(r["turno"] for r in pagadas)
    print(f"  Turnos que alcanzaron boleta: del {turnos[0]} al {turnos[-1]}")
    print(f"  Tiempo promedio hasta la boleta: {sum(r['segundos'] for r in pagadas) / len(pagadas):.1f} s")
print(f"  Peticiones rechazadas con 429 o 503 y reintentadas: {sum(r['rechazos'] for r in resultados)}")
_, _, texto = pedir("GET", f"/api/evento?id={EVENTO}", None)
final = json.loads(texto)
ocupadas = final["vendidas"] + final["reservadas"]
nuevas = final["vendidas"] - evento["vendidas"]
veredicto = "SIN SOBREVENTA" if ocupadas <= final["aforo"] and nuevas == len(pagadas) else "ERROR"
print(f"Servidor: {final['vendidas']} vendidas + {final['reservadas']} reservadas = {ocupadas} de {final['aforo']} cupos -> {veredicto}")
