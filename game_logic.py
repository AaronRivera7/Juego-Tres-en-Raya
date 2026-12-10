"Autores: Aaron Rivera - Emilio Castillo - Andrés Ipiales"

FICHAS_VALIDAS = ("X", "O")

LINEAS_GANADORAS = (
    ((0, 0), (0, 1), (0, 2)),
    ((1, 0), (1, 1), (1, 2)),
    ((2, 0), (2, 1), (2, 2)),
    ((0, 0), (1, 0), (2, 0)),
    ((0, 1), (1, 1), (2, 1)),
    ((0, 2), (1, 2), (2, 2)),
    ((0, 0), (1, 1), (2, 2)),
    ((0, 2), (1, 1), (2, 0)),
)


def crear_tablero():
    tablero = []
    contador = 1

    for _ in range(3):
        fila = []
        for _ in range(3):
            fila.append(str(contador))
            contador = contador + 1
        tablero.append(fila)

    return tablero


def dibujar_tablero(tablero):
    lineas = []

    for indice in range(3):
        fila = tablero[indice]
        texto_fila = (
            " " + fila[0] + " | " + fila[1] + " | " + fila[2] + " "
        )
        lineas.append(texto_fila)
        if indice < 2:
            lineas.append("---+---+---")

    salida = ""
    for i in range(len(lineas)):
        salida = salida + lineas[i]
        if i < len(lineas) - 1:
            salida = salida + "\n"

    return salida


def es_jugada_valida(tablero, fila, columna):
    try:
        r = int(fila)
        c = int(columna)
        if r < 0 or r > 2 or c < 0 or c > 2:
            return False
        casilla = tablero[r][c]
    except (TypeError, ValueError, IndexError):
        return False

    if casilla == "X" or casilla == "O":
        return False

    return True


def colocar_ficha(tablero, fila, columna, ficha):
    if ficha != "X" and ficha != "O":
        return False

    if not es_jugada_valida(tablero, fila, columna):
        return False

    r = int(fila)
    c = int(columna)
    tablero[r][c] = ficha
    return True


def obtener_linea_ganadora(tablero, ficha):
    if ficha != "X" and ficha != "O":
        return None

    for linea in LINEAS_GANADORAS:
        gano_linea = True
        for coord in linea:
            r = coord[0]
            c = coord[1]
            if tablero[r][c] != ficha:
                gano_linea = False
                break

        if gano_linea:
            return [linea[0], linea[1], linea[2]]

    return None


def hay_ganador(tablero, ficha):
    if obtener_linea_ganadora(tablero, ficha) is not None:
        return True
    return False


def hay_empate(tablero):
    if hay_ganador(tablero, "X") or hay_ganador(tablero, "O"):
        return False

    ocupadas = 0
    for fila in tablero:
        for celda in fila:
            if celda == "X" or celda == "O":
                ocupadas = ocupadas + 1

    if ocupadas == 9:
        return True

    return False


def cambiar_turno(turno_actual):
    if turno_actual == "X":
        return "O"
    return "X"


def procesar_jugada(tablero, fila, columna, ficha, turno_actual):
    resultado = {
        "valida": False,
        "estado": "INVALIDA",
        "ganador": None,
        "siguiente_turno": turno_actual,
        "linea_ganadora": None,
        "mensaje": "",
    }

    if ficha != turno_actual:
        resultado["mensaje"] = (
            "Espera tu turno. Le toca a '" + turno_actual + "'."
        )
        return resultado

    if not es_jugada_valida(tablero, fila, columna):
        resultado["mensaje"] = (
            "Jugada inválida: casilla ocupada o fuera de rango."
        )
        return resultado

    colocada = colocar_ficha(tablero, fila, columna, ficha)
    if not colocada:
        resultado["mensaje"] = (
            "Jugada inválida: no se pudo colocar la ficha."
        )
        return resultado

    resultado["valida"] = True
    linea = obtener_linea_ganadora(tablero, ficha)

    if linea is not None:
        resultado["estado"] = "GANADOR"
        resultado["ganador"] = ficha
        resultado["linea_ganadora"] = linea
        resultado["mensaje"] = (
            "¡GANADOR! El jugador '" + ficha + "' ha ganado."
        )
        return resultado

    if hay_empate(tablero):
        resultado["estado"] = "EMPATE"
        resultado["mensaje"] = "¡EMPATE! El tablero está lleno."
        return resultado

    siguiente = cambiar_turno(turno_actual)
    resultado["estado"] = "CONTINUA"
    resultado["siguiente_turno"] = siguiente
    resultado["mensaje"] = (
        "Jugada válida de '" + ficha + "'. Turno de '" + siguiente + "'."
    )
    return resultado


def buscar_jugada_maquina(tablero, ficha_maquina):
    ficha_rival = cambiar_turno(ficha_maquina)
    prioridades = {
        "centro": (1, 1),
        "esquina_1": (0, 0),
        "esquina_2": (0, 2),
        "esquina_3": (2, 0),
        "esquina_4": (2, 2),
        "borde_1": (0, 1),
        "borde_2": (1, 0),
        "borde_3": (1, 2),
        "borde_4": (2, 1),
    }

    for r in range(3):
        for c in range(3):
            if es_jugada_valida(tablero, r, c):
                valor_previo = tablero[r][c]
                tablero[r][c] = ficha_maquina
                gano = hay_ganador(tablero, ficha_maquina)
                tablero[r][c] = valor_previo
                if gano:
                    return (r, c)

    for r in range(3):
        for c in range(3):
            if es_jugada_valida(tablero, r, c):
                valor_previo = tablero[r][c]
                tablero[r][c] = ficha_rival
                bloquea = hay_ganador(tablero, ficha_rival)
                tablero[r][c] = valor_previo
                if bloquea:
                    return (r, c)

    orden = [
        "centro",
        "esquina_1",
        "esquina_2",
        "esquina_3",
        "esquina_4",
        "borde_1",
        "borde_2",
        "borde_3",
        "borde_4",
    ]
    for clave in orden:
        coord = prioridades[clave]
        if es_jugada_valida(tablero, coord[0], coord[1]):
            return coord

    return None


PUNTOS_VICTORIA = 100
PUNTOS_EMPATE = 50


def crear_marcador():
    return {"X": 0, "O": 0, "EMPATES": 0, "racha": {"X": 0, "O": 0}}


def registrar_victoria(marcador, ficha):
    marcador[ficha] = marcador[ficha] + 1
    marcador["racha"][ficha] = marcador["racha"][ficha] + 1
    marcador["racha"][cambiar_turno(ficha)] = 0


def registrar_empate(marcador):
    marcador["EMPATES"] = marcador["EMPATES"] + 1
    marcador["racha"]["X"] = 0
    marcador["racha"]["O"] = 0


def calcular_puntos(marcador, ficha):
    return (
        marcador[ficha] * PUNTOS_VICTORIA
        + marcador["EMPATES"] * PUNTOS_EMPATE
    )


def ordenar_jugadores(marcador):
    if marcador["O"] > marcador["X"]:
        return ("O", "X")
    return ("X", "O")
