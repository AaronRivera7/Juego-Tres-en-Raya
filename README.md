# Tres en Raya

Proyecto integrador de primer nivel · Lógica de Programación · UIDE · Paralelo B

Juego por turnos para dos jugadores con modo local y, más adelante, modo multijugador cliente-servidor en red LAN.



# Cómo ejecutarlo

# Modo local (interfaz gráfica)
Asegúrate de tener `game_logic.py` y `juego.py` en la misma carpeta y ejecuta:

``bash
python juego.py 


## Funciones del proyecto y relación con la Fase 2

| Función | Archivo | Recibe | Devuelve | Diagrama de la Fase 2 |
| :--- | :--- | :--- | :--- | :--- |
| `crear_tablero()` | `game_logic.py` | Nada | Matriz 2D de `3x3` con casillas `"1"` a `"9"` | DF1 / Inicialización del tablero |
| `dibujar_tablero(tablero)` | `game_logic.py` | `tablero` (matriz 2D `3x3`) | `str` con el tablero formateado en filas y columnas | DF1 / Visualización del tablero |
| `es_jugada_valida(tablero, fila, columna)` | `game_logic.py` | `tablero`, `fila`, `columna` | `bool` (`True` si está en rango y libre, `False` si no) | `DF2_validacion.rap` |
| `colocar_ficha(tablero, fila, columna, ficha)` | `game_logic.py` | `tablero`, `fila`, `columna`, `ficha` (`"X"` u `"O"`) | `bool` (`True` si colocó la ficha, `False` si no) | `DF2_validacion.rap` |
| `hay_ganador(tablero, ficha)` | `game_logic.py` | `tablero`, `ficha` (`"X"` u `"O"`) | `bool` (`True` si hay 3 en línea, `False` si no) | `DF3_fin.rap` |
| `hay_empate(tablero)` | `game_logic.py` | `tablero` (matriz 2D `3x3`) | `bool` (`True` si no hay ganador y las 9 casillas están ocupadas) | `DF3_fin.rap` |
| `obtener_linea_ganadora(tablero, ficha)` | `game_logic.py` | `tablero`, `ficha` | Lista de 3 coordenadas `(fila, col)` o `None` | `DF3_fin.rap` |
| `cambiar_turno(turno_actual)` | `game_logic.py` | `turno_actual` (`"X"` u `"O"`) | `"O"` si era `"X"`, o `"X"` si era `"O"` | `DF2_validacion.rap` |
| `procesar_jugada(tablero, fila, columna, ficha, turno_actual)` | `game_logic.py` | `tablero`, `fila`, `columna`, `ficha`, `turno_actual` | `dict` con estado (`GANADOR`, `EMPATE`, `CONTINUA`, `INVALIDA`), turno y mensaje | `DF2_validacion.rap` y `DF3_fin.rap` |
| `buscar_jugada_maquina(tablero, ficha_maquina)` | `game_logic.py` | `tablero`, `ficha_maquina` | Tupla `(fila, col)` elegida o `None` | Modo local vs. máquina |

# Del diseño al código

| Cambios desde la Fase 3|
|---|
| Se reemplazaron las variables sueltas por celda por una matriz 2D (lista de 3x3) en game_logic.py, eliminando input() y print() del módulo de lógica.

Se implementó la interfaz gráfica en juego.py con tkinter para jugar en modo local (2 jugadores y contra máquina), mostrando turnos, marcador, jugadas inválidas, ganador y empate.

Se mantuvieron y sincronizaron las funciones de game_logic.py utilizadas por el modo multijugador en red. |

## Video explicativo

[https://www.youtube.com/watch?v=jBXYy0plol0] (máximo 5 minutos: el menú, la validación con una jugada inválida, el fin de la partida y cómo
tradujimos un diagrama a código).

### Uso de IA

| Herramienta | Para qué la usamos | Qué revisamos o cambiamos nosotros |
|---|---|---|
| [Gemini] | [Correciones al momento de redactar el código y organizar la lógica del juego ] | [Cambiamos lógica dentro del código  y especificamos de una forma más sencilla] |
| [ Claude Anthropic] | [Nos ayudo a probar la interfaz del juego y explicar el uso de diccionarios y tuplas al revisar nuestro código de Python ] | [Comprobados la salida en la interfaz] |
