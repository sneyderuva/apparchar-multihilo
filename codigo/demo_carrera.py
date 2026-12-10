import threading
import time

AFORO = 60
COMPRADORES = 200
CORRIDAS = 3


class TaquillaSinCandado:
    def __init__(self):
        self.disponibles = AFORO
        self.vendidas = 0

    def comprar(self):
        if self.disponibles > 0:        # 1) verificar
            time.sleep(0.001)           #    el cobro tarda un poco...
            self.disponibles -= 1       # 2) descontar: otro hilo pudo colarse en medio
            self.vendidas += 1
            return True
        return False


class TaquillaConCandado(TaquillaSinCandado):
    def __init__(self):
        super().__init__()
        self.candado = threading.Lock()

    def comprar(self):
        with self.candado:              # verificar y descontar sin que nadie se cuele
            return super().comprar()


def venta(clase):
    taquilla = clase()
    salida = threading.Barrier(COMPRADORES)  # todos compran en el mismo instante

    def comprador():
        salida.wait()
        taquilla.comprar()

    hilos = [threading.Thread(target=comprador) for _ in range(COMPRADORES)]
    inicio = time.perf_counter()
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()
    return taquilla, time.perf_counter() - inicio


print(f"{COMPRADORES} compradores al mismo tiempo para {AFORO} sillas\n")
for clase in (TaquillaSinCandado, TaquillaConCandado):
    print(clase.__name__)
    for corrida in range(1, CORRIDAS + 1):
        taquilla, segundos = venta(clase)
        sobreventa = taquilla.vendidas - AFORO
        estado = f"SOBREVENTA de {sobreventa}" if sobreventa > 0 else "exacto"
        print(f"  corrida {corrida}: vendidas {taquilla.vendidas:>3} · disponibles {taquilla.disponibles:>4} · "
              f"{estado} · {segundos:.2f} s")
    print()
