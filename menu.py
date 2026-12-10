"Autores: Aaron Rivera - Emilio Castillo - Andrés Ipiales"

import os
import socket
import subprocess
import sys
import tkinter as tk

import cliente
import game_logic
import juego

INTEGRANTES = ("AARON RIVERA", "ESTEBAN IPIALES", "EMILIO CASTILLO")


def encabezado(canvas, texto):
    juego.dibujar_fondo(canvas)
    canvas.create_text(456, 106, text=texto, fill=juego.ROJO,
                       font=(juego.TITULO, 60))
    canvas.create_text(450, 100, text=texto, fill=juego.AMARILLO,
                       font=(juego.TITULO, 60))


def cerrar_conexion(estado):
    if estado["tarea"] is not None:
        estado["root"].after_cancel(estado["tarea"])
        estado["tarea"] = None
    if estado["conexion"] is not None:
        estado["conexion"].close()
        estado["conexion"] = None
    if estado["servidor"] is not None:
        estado["servidor"].terminate()
        estado["servidor"] = None


def mostrar_menu(estado):
    cerrar_conexion(estado)
    canvas = estado["canvas"]
    encabezado(canvas, "TRES EN RAYA")

    def local():
        estado["jugar"] = juego.jugar_local
        estado["marcador"] = game_logic.crear_marcador()
        juego.nueva_partida(estado)

    def multijugador():
        mostrar_multijugador(estado)

    def creditos():
        mostrar_creditos(estado)

    def salir():
        cerrar_conexion(estado)
        estado["root"].destroy()

    opciones = (
        ("MODO LOCAL", juego.AMARILLO, local),
        ("MODO MULTIJUGADOR", juego.NARANJA, multijugador),
        ("CRÉDITOS", juego.CELESTE, creditos),
        ("SALIR", juego.ROJO, salir),
    )
    y = 230
    for texto, color, accion in opciones:
        juego.crear_boton(canvas, 450, y, 320, texto, color, accion)
        y = y + 70


def mostrar_creditos(estado):
    canvas = estado["canvas"]
    encabezado(canvas, "CRÉDITOS")
    canvas.create_text(450, 200, text="Juego creado por",
                       fill=juego.CELESTE, font=("Georgia", 18, "italic"))
    y = 250
    for nombre in INTEGRANTES:
        canvas.create_text(450, y, text=nombre, fill=juego.AMARILLO,
                           font=("Georgia", 22, "bold"))
        y = y + 45
    canvas.create_text(
        450, 440, fill=juego.CELESTE, font=("Georgia", 15),
        justify="center",
        text="Universidad Internacional\nPrimer semestre - Curso B\n"
        "Proyecto final")

    def volver():
        mostrar_menu(estado)

    juego.crear_boton(canvas, 450, 550, 220, "VOLVER", juego.NARANJA, volver)


def entrar_a_partida(estado, ip, intentos, mensaje):
    for intento in range(intentos):
        try:
            estado["conexion"] = cliente.conectar_cliente(ip)
            break
        except (OSError, UnicodeError):
            estado["root"].after(300)

    if estado["conexion"] is None:
        cerrar_conexion(estado)
        mostrar_multijugador(estado, "No se encontró la sala. Revisa la IP.")
        return

    estado["jugar"] = cliente.jugar_en_linea
    estado["marcador"] = game_logic.crear_marcador()
    estado["tablero"] = game_logic.crear_tablero()
    estado["activa"] = False
    estado["linea"] = None
    estado["ficha"] = ""
    estado["recibido"] = ""
    estado["mensaje"] = mensaje
    juego.dibujar_juego(estado)
    cliente.leer_mensajes(estado)


def mostrar_multijugador(estado, aviso=""):
    canvas = estado["canvas"]
    encabezado(canvas, "MULTIJUGADOR")

    def crear():
        carpeta = os.path.dirname(os.path.abspath(__file__))
        ruta = os.path.join(carpeta, "server.py")
        estado["servidor"] = subprocess.Popen([sys.executable, ruta])
        try:
            ip = socket.gethostbyname(socket.gethostname())
        except OSError:
            ip = "(revisa con ipconfig)"
        entrar_a_partida(estado, "127.0.0.1", 10,
                         "Sala creada. IP para tu rival: " + ip)

    def unirse():
        mostrar_unirse(estado)

    def volver():
        mostrar_menu(estado)

    juego.crear_boton(canvas, 450, 250, 320, "CREAR SALA",
                      juego.AMARILLO, crear)
    juego.crear_boton(canvas, 450, 320, 320, "UNIRSE A UNA SALA",
                      juego.NARANJA, unirse)
    juego.crear_boton(canvas, 450, 390, 320, "VOLVER",
                      juego.CELESTE, volver)
    canvas.create_text(450, 470, text=aviso, fill=juego.AMARILLO,
                       font=(juego.TEXTO, 14, "bold"))


def mostrar_unirse(estado):
    canvas = estado["canvas"]
    encabezado(canvas, "UNIRSE A SALA")
    canvas.create_text(450, 230, text="Escribe la IP del anfitrión",
                       fill=juego.CELESTE, font=(juego.TEXTO, 16))
    entrada = tk.Entry(canvas, width=18, justify="center",
                       font=(juego.TEXTO, 20))
    canvas.create_window(450, 290, window=entrada)
    entrada.focus_set()

    def conectar():
        ip = entrada.get().strip()
        entrada.destroy()
        if ip == "":
            mostrar_multijugador(estado, "No escribiste ninguna IP.")
        else:
            entrar_a_partida(estado, ip, 1, "Conectando a la sala...")

    def con_enter(evento):
        conectar()

    def volver():
        entrada.destroy()
        mostrar_multijugador(estado)

    entrada.bind("<Return>", con_enter)
    juego.crear_boton(canvas, 450, 370, 260, "CONECTAR",
                      juego.AMARILLO, conectar)
    juego.crear_boton(canvas, 450, 440, 260, "VOLVER",
                      juego.CELESTE, volver)


def main():
    root = tk.Tk()
    root.title("Tres en Raya")
    root.resizable(False, False)
    canvas = tk.Canvas(root, width=900, height=620, bg=juego.MARINO,
                       highlightthickness=0)
    canvas.pack()
    juego.crear_galaxia(canvas)
    juego.animar_galaxia(canvas, 0)

    estado = {"root": root, "canvas": canvas, "conexion": None,
              "servidor": None, "tarea": None}

    def volver():
        mostrar_menu(estado)

    def cerrar():
        cerrar_conexion(estado)
        root.destroy()

    estado["volver"] = volver
    root.protocol("WM_DELETE_WINDOW", cerrar)
    mostrar_menu(estado)
    root.mainloop()


if __name__ == "__main__":
    main()
