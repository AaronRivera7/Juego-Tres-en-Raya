"Autores: Aaron Rivera - Emilio Castillo - Andrés Ipiales"

import socket
import sys
import threading
import game_logic


HOST = "0.0.0.0"
PORT = 5000
BUFFER_SIZE = 1024


tablero = game_logic.crear_tablero()
turno_actual = "X"
jugadores = {}


def iniciar_servidor(host, port):
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        servidor.bind((host, port))
        servidor.listen(2)
        print(f"[SERVIDOR] Escuchando en {host}:{port}.")
        print("[SERVIDOR] Esperando a 2 jugadores...")
        return servidor
    except Exception as error:
        print(f"[SERVIDOR] Error al iniciar: {error}")
        sys.exit(1)


def enviar_mensaje(conn, mensaje):
    try:
        conn.sendall(mensaje.encode("utf-8"))
    except OSError:
        pass


def transmitir_tablero(mensaje_extra=""):
    tablero_dibujado = game_logic.dibujar_tablero(tablero)
    mensaje = f"\n{tablero_dibujado}\n{mensaje_extra}"
    for jugador_socket in jugadores.values():
        enviar_mensaje(jugador_socket, mensaje)


def manejar_jugador(conn, ficha):
    global turno_actual

    enviar_mensaje(conn, f"¡Bienvenido! Eres el jugador '{ficha}'.")

    while True:
        try:
            datos = conn.recv(BUFFER_SIZE)
            if not datos:
                break

            mensaje = datos.decode("utf-8")

            if ficha != turno_actual:
                enviar_mensaje(conn, "Espera tu turno...")
                continue

            partes = mensaje.split(",")
            if len(partes) != 2:
                enviar_mensaje(
                    conn, "Error: Formato inválido. Usa fila,columna."
                )
                continue

            fila = int(partes[0].strip()) - 1
            columna = int(partes[1].strip()) - 1

            # Usamos la función procesar_jugada del nuevo game_logic.py
            resultado = game_logic.procesar_jugada(
                tablero, fila, columna, ficha, turno_actual
            )

            # Si la jugada no es válida (ej. casilla ocupada)
            if not resultado["valida"]:
                enviar_mensaje(conn, f"Error: {resultado['mensaje']}")
                continue

            # Si la jugada es válida, verificamos si el juego terminó
            if resultado["estado"] == "GANADOR":
                transmitir_tablero(
                    f"¡GANADOR! El jugador '{ficha}' ha ganado."
                )
                break
            elif resultado["estado"] == "EMPATE":
                transmitir_tablero("¡EMPATE! El tablero está lleno.")
                break
            else:
                # Actualizamos el turno y enviamos el tablero a ambos
                turno_actual = resultado["siguiente_turno"]
                transmitir_tablero(
                    f"Jugada aceptada. Turno del jugador '{turno_actual}'."
                )

        except ValueError:
            enviar_mensaje(conn, "Error: Debes ingresar números válidos.")
        except (ConnectionError, OSError):
            break

    print(f"[SERVIDOR] El jugador '{ficha}' se desconectó.")
    for s in jugadores.values():
        try:
            s.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        s.close()


def main():
    servidor = iniciar_servidor(HOST, PORT)

    try:
        # Aceptar al primer jugador (X)
        conn1, addr1 = servidor.accept()
        jugadores["X"] = conn1
        print(f"[SERVIDOR] Jugador 1 (X) conectado desde {addr1}.")
        enviar_mensaje(conn1, "Conectado. Esperando al segundo jugador...")

        # Aceptar al segundo jugador (O)
        conn2, addr2 = servidor.accept()
        jugadores["O"] = conn2
        print(f"[SERVIDOR] Jugador 2 (O) conectado desde {addr2}.")

        # Iniciar los hilos
        hilo_x = threading.Thread(
            target=manejar_jugador, args=(conn1, "X")
        )
        hilo_o = threading.Thread(
            target=manejar_jugador, args=(conn2, "O")
        )

        hilo_x.start()
        hilo_o.start()

        transmitir_tablero("¡Comienza la partida! Turno del jugador 'X'.")

        hilo_x.join()
        hilo_o.join()

    except KeyboardInterrupt:
        print("\n[SERVIDOR] Servidor apagado manualmente.")
    finally:
        for s in jugadores.values():
            s.close()
        servidor.close()
        print("[SERVIDOR] Conexiones cerradas.")


if __name__ == "__main__":
    main()
