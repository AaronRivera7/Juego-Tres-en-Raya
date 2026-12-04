# Autor: Sebastian Castillo

import socket
import sys


HOST = "192.168.50.11"
PORT = 5000
BUFFER_SIZE = 1024


#Crea el socket y se conecta al servidor
def conectar_servidor(host, port):
    cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    cliente.settimeout(10)

    try:
        cliente.connect((host, port))
        print(f"[CLIENTE] Conectado al servidor {host}:{port}")
        return cliente
    except ConnectionRefusedError:
        print("[CLIENTE] Error: Servidor rechazó la conexión.")
        print("Verifica que server.py esté ejecutándose.")
        sys.exit(1)
    except TimeoutError:
        print("[CLIENTE] Error: Tiempo de espera agotado.")
        print("Verifica la IP y que las máquinas se hagan ping.")
        sys.exit(1)
    except Exception as e:
        print(f"[CLIENTE] Error inesperado: {e}")
        sys.exit(1)

#Envía un mensaje al servidor codificado en UTF-8.
def enviar_mensaje(socket_cliente, mensaje):
    socket_cliente.sendall(mensaje.encode("utf-8"))

#Recibe un mensaje del servidor y lo decodifica.
def recibir_mensaje(socket_cliente):
    try:
        datos = socket_cliente.recv(BUFFER_SIZE)
        if not datos:
            return None
        return datos.decode("utf-8")
    except ConnectionResetError:
        return None


def pedir_jugada():
    """Pide una jugada válida en formato fila,columna."""
    while True:
        entrada = input("\nIngresa tu jugada (fila,columna): ").strip()

        # Validar que tenga una coma
        partes = entrada.split(",")
        if len(partes) != 2:
            print("X Formato inválido. Usa fila,columna (ej: 1,2).")
            continue

        try:
            # Convertir a números enteros
            fila = int(partes[0].strip())
            columna = int(partes[1].strip())
        except ValueError:
            print("X Error: Debes ingresar números, no letras.")
            continue

        # Validar que estén en el rango del tablero
        if not (1 <= fila <= 3 and 1 <= columna <= 3):
            print("X Error: Fila y columna deben estar entre 1 y 3.")
            continue

        return fila, columna


# Lógica del clientee

#Búcles 
def jugar(cliente):
    
    print("\n--- ¡Bienvenido al juego! ---")
    print("Esperando instrucciones o inicio de partida...\n")

    while True:
        fila, columna = pedir_jugada()
        enviar_mensaje(cliente, f"{fila},{columna}")
        respuesta = recibir_mensaje(cliente)

        if respuesta is None:
            print("\n[CLIENTE] El servidor cerró la conexión.")
            break

        print("\n--- RESPUESTA DEL SERVIDOR ---")
        print(respuesta)
        print("------------------------------")

        respuesta_mayus = respuesta.upper()
        if (
            "Ganador" in respuesta_mayus
            or "Empate" in respuesta_mayus
            or "Fin" in respuesta_mayus
        ):
            print("\n[CLIENTE] La partida ha finalizado.")
            break

#Cliente en el juego
def main():
    print("Iniciando cliente del juego...")
    cliente = conectar_servidor(HOST, PORT)

    try:
        jugar(cliente)
    except KeyboardInterrupt:
        print("\n[CLIENTE] Juego interrumpido por el usuario.")
    finally:
        cliente.close()
        print("[CLIENTE] Conexión cerrada correctamente.")


if __name__ == "__main__":
    main()
