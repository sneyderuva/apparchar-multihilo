import queue
import socket
import threading
import time
import tkinter as tk
from tkinter import ttk

PUERTO = 9090
FONDO = "#0f172a"
ACENTO = "#fbbf24"


class ClientePuerta:
    def __init__(self, raiz):
        self.raiz = raiz
        self.conexion = None
        self.mensajes = queue.Queue()  # el hilo de red deja aquí lo que llega
        self.eventos = {}
        raiz.title("Apparchar · Puerta")
        raiz.geometry("560x640")
        raiz.configure(bg=FONDO)
        tk.Label(raiz, text="Apparchar · control de acceso", bg=FONDO, fg="white",
                 font=("Segoe UI", 16, "bold")).pack(pady=(14, 6))

        datos = tk.Frame(raiz, bg=FONDO)
        datos.pack(fill="x", padx=16)
        self.servidor = self.campo(datos, "Servidor", "127.0.0.1", 0)
        self.nombre = self.campo(datos, "Puerta", "Puerta Norte", 1)
        tk.Button(datos, text="Conectar", command=self.conectar, bg=ACENTO, font=("Segoe UI", 10, "bold"),
                  relief="flat").grid(row=0, column=2, rowspan=2, padx=8, sticky="ns")

        fila = tk.Frame(raiz, bg=FONDO)
        fila.pack(fill="x", padx=16, pady=8)
        tk.Label(fila, text="Evento", bg=FONDO, fg="#cbd5e1").pack(side="left")
        self.lista = ttk.Combobox(fila, state="readonly", width=36)
        self.lista.pack(side="left", padx=6)
        tk.Button(fila, text="Abrir puerta", command=self.abrir, relief="flat").pack(side="left")

        lectura = tk.Frame(raiz, bg=FONDO)
        lectura.pack(fill="x", padx=16, pady=4)
        self.codigo = tk.Entry(lectura, font=("Consolas", 22), width=16, justify="center")
        self.codigo.pack(side="left", fill="x", expand=True)
        self.codigo.bind("<Return>", lambda e: self.validar())
        tk.Button(lectura, text="Validar", command=self.validar, bg=ACENTO, font=("Segoe UI", 12, "bold"),
                  relief="flat").pack(side="left", padx=6, ipady=6)

        self.resultado = tk.Label(raiz, text="Conecta la puerta para empezar", font=("Segoe UI", 18, "bold"),
                                  bg="#334155", fg="white", height=2)
        self.resultado.pack(fill="x", padx=16, pady=8)
        self.detalle = tk.Label(raiz, text="", bg=FONDO, fg="#e2e8f0", font=("Segoe UI", 11))
        self.detalle.pack()
        self.contador = tk.Label(raiz, text="Ingresos: 0 · vendidas: 0", bg=FONDO, fg=ACENTO,
                                 font=("Segoe UI", 14, "bold"))
        self.contador.pack(pady=6)
        self.historial = tk.Listbox(raiz, font=("Consolas", 10), height=10, bg="#1e293b", fg="#e2e8f0",
                                    relief="flat")
        self.historial.pack(fill="both", expand=True, padx=16, pady=(0, 8))
        self.estado = tk.Label(raiz, text="Desconectada", bg=FONDO, fg="#94a3b8")
        self.estado.pack(pady=(0, 8))
        raiz.protocol("WM_DELETE_WINDOW", self.cerrar)
        raiz.after(100, self.revisar)

    def campo(self, marco, texto, valor, fila):
        tk.Label(marco, text=texto, bg=FONDO, fg="#cbd5e1").grid(row=fila, column=0, sticky="w")
        entrada = tk.Entry(marco, width=30)
        entrada.insert(0, valor)
        entrada.grid(row=fila, column=1, pady=2, sticky="we")
        return entrada

    def conectar(self):
        if self.conexion:
            return
        servidor = self.servidor.get().strip()
        try:
            self.conexion = socket.create_connection((servidor, PUERTO), timeout=5)
            self.conexion.settimeout(None)
        except OSError as error:
            self.conexion = None
            self.estado.config(text=f"No se pudo conectar: {error}", fg="#fca5a5")
            return
        threading.Thread(target=self.escuchar, daemon=True).start()
        self.estado.config(text=f"Conectada a {servidor}:{PUERTO}", fg="#86efac")
        self.enviar("EVENTOS")

    def escuchar(self):  # hilo de red: solo lee y deja los mensajes en la cola
        try:
            for linea in self.conexion.makefile("r", encoding="utf-8"):
                self.mensajes.put(linea.strip())
        except OSError:
            pass
        self.mensajes.put("DESCONECTADA")

    def revisar(self):  # hilo de la interfaz: toma los mensajes y actualiza la ventana
        while not self.mensajes.empty():
            self.procesar(self.mensajes.get())
        self.raiz.after(100, self.revisar)

    def procesar(self, linea):
        comando, _, resto = linea.partition(" ")
        if comando == "EVENTOS":
            self.eventos = dict(parte.split("|", 1)[::-1] for parte in resto.split(";") if "|" in parte)
            self.lista["values"] = list(self.eventos)
            if self.eventos:
                self.lista.current(0)
        elif comando == "OK":
            evento, ingresos, vendidas = resto.split("|")
            self.raiz.title(f"Apparchar · {self.nombre.get()} · {evento}")
            self.mostrar("Lista para leer boletas", "#334155", evento)
            self.contador.config(text=f"Ingresos: {ingresos} · vendidas: {vendidas}")
            self.codigo.focus_set()
        elif comando in ("ACEPTADA", "RECHAZADA"):
            codigo, detalle = resto.split("|", 1)
            aceptada = comando == "ACEPTADA"
            self.mostrar("✔ PUEDE ENTRAR" if aceptada else "✘ NO PUEDE ENTRAR",
                         "#15803d" if aceptada else "#b91c1c", f"{codigo} · {detalle}")
            self.historial.insert(0, f"{time.strftime('%H:%M:%S')} {'✔' if aceptada else '✘'} {codigo} {detalle}")
        elif comando == "INGRESOS":
            ingresos, vendidas = resto.split("|")
            self.contador.config(text=f"Ingresos: {ingresos} · vendidas: {vendidas}")
        elif comando == "DESCONECTADA":
            self.conexion = None
            self.estado.config(text="Desconectada del servidor", fg="#fca5a5")
            self.mostrar("Sin conexión", "#334155", "Vuelve a conectar la puerta")
        else:
            self.mostrar(comando, "#b45309", resto)

    def mostrar(self, titulo, color, detalle):
        self.resultado.config(text=titulo, bg=color)
        self.detalle.config(text=detalle)

    def abrir(self):
        evento = self.eventos.get(self.lista.get())
        if evento:
            self.enviar(f"HOLA {evento} {self.nombre.get().strip()}")

    def validar(self):
        codigo = self.codigo.get().strip().upper()
        if codigo:
            self.enviar(f"VALIDAR {codigo}")
        self.codigo.delete(0, "end")

    def enviar(self, texto):
        if not self.conexion:
            self.estado.config(text="Primero conecta la puerta", fg="#fca5a5")
            return
        try:
            self.conexion.sendall((texto + "\n").encode("utf-8"))
        except OSError:
            self.mensajes.put("DESCONECTADA")

    def cerrar(self):
        if self.conexion:
            self.enviar("CHAO")
            self.conexion.close()
        self.raiz.destroy()


if __name__ == "__main__":
    raiz = tk.Tk()
    ClientePuerta(raiz)
    raiz.mainloop()
