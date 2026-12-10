"Autores: Aaron Rivera - Emilio Castillo - Andrés Ipiales"

import socket

import game_logic
import juego


def conectar_cliente(ip):
    conexion = socket.create_connection((ip, 5000), timeout=5)
    conexion.setblocking(False)
    return conexion


def leer_mensajes(estado):
    texto = ""
    try:
        datos = estado["conexion"].recv(4096)
        if not datos:
            estado["activa"] = False
            estado["mensaje"] = "Conexión terminada. Vuelve al menú."
            juego.dibujar_juego(estado)
            return
        texto = datos.decode("utf-8")
    except BlockingIOError:
        texto = ""
    except OSError:
        estado["mensaje"] = "Se perdió la conexión."
        juego.dibujar_juego(estado)
        return

    if texto != "":
        estado["recibido"] = estado["recibido"] + texto
        if procesar_texto(estado, texto):
            return

    estado["tarea"] = estado["root"].after(100, leer_mensajes, estado)


def procesar_texto(estado, texto):
    recibido = estado["recibido"]
    for ficha in game_logic.FICHAS_VALIDAS:
        if "Eres el jugador '" + ficha + "'" in recibido:
            estado["ficha"] = ficha

    filas = []
    for linea in recibido.split("\n"):
        if linea.count("|") == 2:
            partes = linea.split("|")
            fila = []
            for parte in partes:
                fila.append(parte.strip())
            filas.append(fila)
    if len(filas) < 3:
        return False
    estado["tablero"] = filas[-3:]

    for ficha in game_logic.FICHAS_VALIDAS:
        if "El jugador '" + ficha + "' ha ganado" in recibido:
            estado["linea"] = game_logic.obtener_linea_ganadora(
                estado["tablero"], ficha)
            game_logic.registrar_victoria(estado["marcador"], ficha)
            aviso = "Perdiste."
            if ficha == estado["ficha"]:
                aviso = "¡Ganaste!"
            terminar(estado, aviso)
            return True

    if "EMPATE!" in recibido:
        game_logic.registrar_empate(estado["marcador"])
        terminar(estado, "¡Empate!")
        return True

    marca = "Turno del jugador '"
    posicion = recibido.rfind(marca)
    if posicion >= 0:
        estado["turno"] = recibido[posicion + len(marca)]
        estado["activa"] = True
        quien = "turno del rival"
        if estado["turno"] == estado["ficha"]:
            quien = "es tu turno"
        estado["mensaje"] = "Eres '" + estado["ficha"] + "': " + quien
        if "Error:" in texto:
            estado["mensaje"] = "Jugada inválida: casilla ocupada."
        juego.dibujar_juego(estado)
    return False


def terminar(estado, aviso):
    estado["activa"] = False
    estado["mensaje"] = aviso
    juego.dibujar_juego(estado)


def jugar_en_linea(estado, fila, columna):
    if not estado["activa"] or estado["turno"] != estado["ficha"]:
        return
    jugada = str(fila + 1) + "," + str(columna + 1)
    try:
        estado["conexion"].sendall(jugada.encode("utf-8"))
    except OSError:
        estado["mensaje"] = "No se pudo enviar la jugada."
        juego.dibujar_juego(estado)
