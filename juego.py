"Autores: Aaron Rivera - Emilio Castillo - Andrés Ipiales"

import game_logic

CELESTE = "#A8C0DC"
MARINO = "#0B1E5C"
AZUL = "#1A3A5C"
AMARILLO = "#FFE424"
NARANJA = "#FFC120"
CAFE = "#A36A28"
ROJO = "#D42E04"

TITULO = "Impact"
TEXTO = "Bahnschrift"
NUMEROS = "Comic Sans MS"


def dibujar_fondo(canvas):
    for elemento in canvas.find_all():
        etiquetas = canvas.gettags(elemento)
        if "estrella" not in etiquetas and "flotante" not in etiquetas:
            canvas.delete(elemento)


def crear_galaxia(canvas):
    for x, y, color in ((170, 190, "#3B2A8C"), (730, 450, "#174E5C")):
        canvas.create_oval(x - 180, y - 100, x + 180, y + 100, fill=color,
                           outline="", stipple="gray25", tags="estrella")

    for i in range(80):
        x = (i * 137) % 900
        y = (i * 89) % 620
        tamano = 1 + i % 3
        canvas.create_oval(x, y, x + tamano, y + tamano, fill=CELESTE,
                           outline="", tags=("estrella", "movil"))

    posiciones = ((70, 90), (180, 330), (90, 520), (230, 600),
                  (690, 250), (830, 120), (790, 400), (720, 580))
    for i in range(len(posiciones)):
        x, y = posiciones[i]
        etiquetas = ("flotante", "flotante" + str(i))
        if i % 2 == 0:
            for lado in (1, -1):
                canvas.create_line(
                    x - 18, y - 18 * lado, x + 18, y + 18 * lado,
                    fill="#8F8440", width=7, tags=etiquetas)
        else:
            canvas.create_oval(x - 20, y - 20, x + 20, y + 20,
                               outline="#8A3550", width=7, tags=etiquetas)


def animar_galaxia(canvas, paso):
    for estrella in canvas.find_withtag("movil"):
        canvas.move(estrella, 0, 0.3)
        if canvas.coords(estrella)[1] > 620:
            canvas.move(estrella, 0, -625)

    for i in range(8):
        nombre = "flotante" + str(i)
        lado = 0.4
        if (paso // 60 + i) % 2 == 0:
            lado = -0.4
        canvas.move(nombre, lado, -0.5 - (i % 3) * 0.2)
        if canvas.bbox(nombre)[3] < 0:
            canvas.move(nombre, 0, 670)

    canvas.after(50, animar_galaxia, canvas, paso + 1)


def crear_boton(canvas, x, y, ancho, texto, color, accion):
    etiqueta = "boton_" + str(x) + "_" + str(y)
    canvas.create_rectangle(x - ancho // 2, y - 20, x + ancho // 2, y + 20,
                            fill=color, outline="", tags=etiqueta)
    canvas.create_text(x, y, text=texto, fill=MARINO,
                       font=(TEXTO, 13, "bold"), tags=etiqueta)

    def al_clic(evento):
        accion()

    canvas.tag_bind(etiqueta, "<Button-1>", al_clic)


def dibujar_ficha(canvas, ficha, x, y, etiqueta):
    if ficha == "X":
        for lado in (1, -1):
            canvas.create_line(x - 30, y - 30 * lado, x + 30, y + 30 * lado,
                               fill=AMARILLO, width=18, tags=etiqueta)
    else:
        canvas.create_oval(x - 32, y - 32, x + 32, y + 32,
                           outline=ROJO, width=16, tags=etiqueta)


def dibujar_marcador(estado):
    canvas = estado["canvas"]
    marcador = estado["marcador"]
    posiciones = {"X": 200, "O": 700}
    colores = {"X": AMARILLO, "O": ROJO}
    nombres = {"X": "JUGADOR 1 (X)", "O": "JUGADOR 2 (O)"}

    for ficha in posiciones:
        x = posiciones[ficha]
        borde = AZUL
        if estado["activa"] and estado["turno"] == ficha:
            borde = colores[ficha]
        canvas.create_rectangle(x - 105, 100, x + 105, 160,
                                fill=AZUL, outline=borde, width=4)
        canvas.create_text(
            x, 118, fill=colores[ficha], font=(TEXTO, 14, "bold"),
            text=nombres[ficha])
        canvas.create_text(
            x, 143, fill=CELESTE, font=(TEXTO, 11),
            text="Victorias: " + str(marcador[ficha])
            + "   Racha: " + str(marcador["racha"][ficha]))

    canvas.create_text(450, 130, fill=CELESTE, font=(TEXTO, 14, "bold"),
                       text="Empates: " + str(marcador["EMPATES"]))


def dibujar_casilla(estado, fila, columna):
    canvas = estado["canvas"]
    etiqueta = "casilla_" + str(fila) + str(columna)
    x = 270 + columna * 123
    y = 175 + fila * 123
    color = AZUL
    if estado["linea"] is not None and (fila, columna) in estado["linea"]:
        color = CAFE
    canvas.create_rectangle(x, y, x + 115, y + 115, fill=color,
                            outline="", tags=etiqueta)

    valor = estado["tablero"][fila][columna]
    if valor == "X" or valor == "O":
        dibujar_ficha(canvas, valor, x + 57, y + 57, etiqueta)
    else:
        canvas.create_text(x + 57, y + 57, text=valor, fill="#4A6A8C",
                           font=(NUMEROS, 32, "bold"), tags=etiqueta)

    def al_clic(evento):
        estado["jugar"](estado, fila, columna)

    canvas.tag_bind(etiqueta, "<Button-1>", al_clic)


def dibujar_juego(estado):
    canvas = estado["canvas"]
    dibujar_fondo(canvas)
    canvas.create_text(454, 54, text="TRES EN RAYA", fill=ROJO,
                       font=(TITULO, 46))
    canvas.create_text(450, 50, text="TRES EN RAYA", fill=AMARILLO,
                       font=(TITULO, 46))
    dibujar_marcador(estado)
    for fila in range(3):
        for columna in range(3):
            dibujar_casilla(estado, fila, columna)
    canvas.create_text(450, 556, text=estado["mensaje"], fill=CELESTE,
                       font=(TEXTO, 14, "bold"), tags="estado")
    crear_boton(canvas, 120, 595, 190, "VOLVER AL MENÚ", CELESTE,
                estado["volver"])

    empate = game_logic.hay_empate(estado["tablero"])
    if estado["linea"] is not None or empate:
        canvas.after(1200, mostrar_resultado, estado)


def mostrar_resultado(estado):
    canvas = estado["canvas"]
    empate = game_logic.hay_empate(estado["tablero"])
    if not canvas.find_withtag("estado") or estado["activa"]:
        return
    if estado["linea"] is None and not empate:
        return

    canvas.create_rectangle(220, 265, 680, 445, fill=MARINO,
                            outline=AMARILLO, width=5)
    canvas.create_text(450, 320, text=estado["mensaje"], fill=AMARILLO,
                       font=(TITULO, 24))

    if estado["jugar"] == jugar_local:
        def otra():
            nueva_partida(estado)

        crear_boton(canvas, 340, 400, 190, "NUEVA PARTIDA", AMARILLO, otra)
        crear_boton(canvas, 560, 400, 190, "MENÚ", CELESTE,
                    estado["volver"])
    else:
        crear_boton(canvas, 450, 400, 220, "NUEVO JUEGO", AMARILLO,
                    estado["volver"])


def nueva_partida(estado):
    estado["tablero"] = game_logic.crear_tablero()
    estado["turno"] = "X"
    estado["activa"] = True
    estado["linea"] = None
    estado["mensaje"] = "Turno del jugador 'X'"
    mostrar_local(estado)


def reiniciar_marcador(estado):
    estado["marcador"] = game_logic.crear_marcador()
    nueva_partida(estado)


def mostrar_local(estado):
    dibujar_juego(estado)

    def otra():
        nueva_partida(estado)

    def borrar():
        reiniciar_marcador(estado)

    canvas = estado["canvas"]
    crear_boton(canvas, 580, 595, 180, "NUEVA PARTIDA", AMARILLO, otra)
    crear_boton(canvas, 785, 595, 200, "REINICIAR VICTORIAS",
                NARANJA, borrar)


def jugar_local(estado, fila, columna):
    if not estado["activa"]:
        return

    resultado = game_logic.procesar_jugada(
        estado["tablero"], fila, columna, estado["turno"], estado["turno"])

    if not resultado["valida"]:
        estado["mensaje"] = "Jugada inválida: casilla ocupada."
        mostrar_local(estado)
        return

    estado["mensaje"] = resultado["mensaje"]
    if resultado["estado"] == "GANADOR":
        estado["activa"] = False
        estado["linea"] = resultado["linea_ganadora"]
        game_logic.registrar_victoria(estado["marcador"], estado["turno"])
        numero = "1"
        if estado["turno"] == "O":
            numero = "2"
        estado["mensaje"] = ("¡GANÓ EL JUGADOR " + numero
                             + " (" + estado["turno"] + ")!")
    elif resultado["estado"] == "EMPATE":
        estado["activa"] = False
        game_logic.registrar_empate(estado["marcador"])
    else:
        estado["turno"] = resultado["siguiente_turno"]

    mostrar_local(estado)
