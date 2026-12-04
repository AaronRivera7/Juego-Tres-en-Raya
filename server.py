# Autor: Sebastian Castillo

import socket
import sys
import threading
import game_logic



HOST = "192.168.50.10"
PORT = 5000
BUFFER_SIZE = 1024


tablero = game_logic.crear_tablero()
turno_actual = "X"
jugadores = {}





def iniciar_servidor(host, port):
    """Crea el socket principal y deja al servidor escuchando."""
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
    """Envía un mensaje a un cliente."""
    try:
        conn.sendall(mensaje.encode("utf-8"))
    except OSError:
        pass


def transmitir_tablero(mensaje_extra=""):
    """Envía el estado actual del tablero a TODOS los jugadores."""
    tablero_dibujado = game_logic.dibujar_tablero(tablero)
    mensaje = f"\n{tablero_dibujado}\n{mensaje_extra}"
    for jugador_socket in jugadores.values():
        enviar_mensaje(jugador_socket, mensaje)




def manejar_jugador(conn, ficha):
    """Esta función se ejecuta en un hilo para cada jugador."""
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
                enviar_mensaje(conn, "Error: Formato inválido. Usa fila,columna.")
                continue

            fila = int(partes[0].strip()) - 1
            columna = int(partes[1].strip()) - 1

            if not game_logic.es_jugada_valida(tablero, fila, columna):
                enviar_mensaje(conn, "Error: Casilla ocupada o fuera de rango.")
                continue

            game_logic.colocar_ficha(tablero, fila, columna, ficha)

            if game_logic.hay_ganador(tablero, ficha):
                transmitir_tablero(f"¡GANADOR! El jugador '{ficha}' ha ganado.")
                break
            elif game_logic.hay_empate(tablero):
                transmitir_tablero("¡EMPATE! El tablero está lleno.")
                break
            else:
                turno_actual = "O" if turno_actual == "X" else "X"
                transmitir_tablero(f"Turno del jugador '{turno_actual}'.")

        except ValueError:
            enviar_mensaje(conn, "Error: Debes ingresar números válidos.")
        except ConnectionResetError:
            break

    print(f"[SERVIDOR] El jugador '{ficha}' se desconectó.")
    for s in jugadores.values():
        s.close()
    sys.exit(0)


def main():
    """Función principal del servidor."""
    servidor = iniciar_servidor(HOST, PORT)

    try:

        conn1, addr1 = servidor.accept()
        jugadores["X"] = conn1
        print(f"[SERVIDOR] Jugador 1 (X) conectado desde {addr1}.")
        enviar_mensaje(conn1, "Conectado. Esperando al segundo jugador...")

        conn2, addr2 = servidor.accept()
        jugadores["O"] = conn2
        print(f"[SERVIDOR] Jugador 2 (O) conectado desde {addr2}.")

        hilo_x = threading.Thread(target=manejar_jugador, args=(conn1, "X"))
        hilo_o = threading.Thread(target=manejar_jugador, args=(conn2, "O"))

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