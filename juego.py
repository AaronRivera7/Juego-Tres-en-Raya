# Autor: Aaron Rivera


import tkinter as tk
from tkinter import messagebox

import game_logic


class InterfazTresEnRaya:
    """Ventana gráfica del modo local para dos jugadores."""

    def __init__(self, root):
        self.root = root
        self.root.title("Tres en Raya - 2 Jugadores")
        self.root.configure(bg="#0F172A")
        self.root.resizable(False, False)

        self.tablero = game_logic.crear_tablero()
        self.turno = "X"
        self.partida_activa = True
        self.linea_ganadora = None
        self.marcador = {"X": 0, "O": 0, "EMPATES": 0}
        self.botones = []

        self._construir_ventana()
        self._actualizar_tablero()

    def _construir_ventana(self):
        tk.Label(
            self.root,
            text="TRES EN RAYA",
            font=("Arial", 20, "bold"),
            fg="#F8FAFC",
            bg="#0F172A",
            pady=10,
        ).pack()

        frame_score = tk.Frame(self.root, bg="#1E293B", padx=10, pady=8)
        frame_score.pack(padx=16, pady=4, fill="x")

        self.lbl_x = tk.Label(
            frame_score, text="X: 0", font=("Arial", 11, "bold"), fg="#38BDF8", bg="#1E293B"
        )
        self.lbl_x.pack(side="left", expand=True)

        self.lbl_empates = tk.Label(
            frame_score, text="Empates: 0", font=("Arial", 11, "bold"), fg="#CBD5E1", bg="#1E293B"
        )
        self.lbl_empates.pack(side="left", expand=True)

        self.lbl_o = tk.Label(
            frame_score, text="O: 0", font=("Arial", 11, "bold"), fg="#FB7185", bg="#1E293B"
        )
        self.lbl_o.pack(side="left", expand=True)

        self.lbl_estado = tk.Label(
            self.root,
            text="Turno de 'X'",
            font=("Arial", 11, "bold"),
            fg="#F8FAFC",
            bg="#0F172A",
            pady=6,
        )
        self.lbl_estado.pack()

        frame_tablero = tk.Frame(self.root, bg="#1E293B", padx=12, pady=12)
        frame_tablero.pack(padx=16, pady=6)

        for r in range(3):
            fila_btns = []
            for c in range(3):
                btn = tk.Button(
                    frame_tablero,
                    text="",
                    font=("Arial", 24, "bold"),
                    width=4,
                    height=1,
                    bg="#334155",
                    fg="#FFFFFF",
                    activebackground="#475569",
                    activeforeground="#FFFFFF",
                    relief="flat",
                    command=self._crear_comando_casilla(r, c),
                )
                btn.grid(row=r, column=c, padx=5, pady=5, ipadx=6, ipady=8)
                fila_btns.append(btn)
            self.botones.append(fila_btns)

        frame_botones = tk.Frame(self.root, bg="#0F172A", padx=16, pady=10)
        frame_botones.pack(fill="x", pady=6)

        tk.Button(
            frame_botones,
            text="Nueva partida",
            font=("Arial", 10, "bold"),
            bg="#2563EB",
            fg="#FFFFFF",
            activebackground="#1D4ED8",
            activeforeground="#FFFFFF",
            relief="flat",
            padx=12,
            pady=7,
            command=self.nueva_partida,
        ).pack(side="left", expand=True, padx=4)

        tk.Button(
            frame_botones,
            text="Reiniciar marcador",
            font=("Arial", 10, "bold"),
            bg="#334155",
            fg="#FFFFFF",
            activebackground="#475569",
            activeforeground="#FFFFFF",
            relief="flat",
            padx=12,
            pady=7,
            command=self.reiniciar_marcador,
        ).pack(side="left", expand=True, padx=4)

    def _crear_comando_casilla(self, fila, col):
        def al_pulsar():
            self.jugar_casilla(fila, col)

        return al_pulsar

    def _actualizar_tablero(self):
        self.lbl_x.configure(text="X: " + str(self.marcador["X"]))
        self.lbl_o.configure(text="O: " + str(self.marcador["O"]))
        self.lbl_empates.configure(text="Empates: " + str(self.marcador["EMPATES"]))

        r = 0
        while r < 3:
            c = 0
            while c < 3:
                celda = self.tablero[r][c]
                btn = self.botones[r][c]
                es_ganadora = False

                if self.linea_ganadora is not None:
                    for coord in self.linea_ganadora:
                        if coord[0] == r and coord[1] == c:
                            es_ganadora = True
                            break

                if es_ganadora:
                    btn.configure(text=celda, fg="#FFFFFF", bg="#15803D", state="disabled")
                elif celda == "X":
                    btn.configure(text="X", fg="#38BDF8", bg="#1E293B", state="disabled")
                elif celda == "O":
                    btn.configure(text="O", fg="#FB7185", bg="#1E293B", state="disabled")
                else:
                    btn.configure(
                        text=celda,
                        fg="#94A3B8",
                        bg="#334155",
                        state="normal" if self.partida_activa else "disabled",
                    )

                c = c + 1
            r = r + 1

    def _revisar_fin_o_turno(self):
        if game_logic.hay_ganador(self.tablero, self.turno):
            self.partida_activa = False
            self.linea_ganadora = game_logic.obtener_linea_ganadora(self.tablero, self.turno)
            self.marcador[self.turno] = self.marcador[self.turno] + 1
            mensaje = "¡GANADOR! El jugador '" + self.turno + "' ha ganado."
            self.lbl_estado.configure(text=mensaje, fg="#4ADE80")
            self._actualizar_tablero()
            messagebox.showinfo("Fin de la partida", mensaje)
            return True

        if game_logic.hay_empate(self.tablero):
            self.partida_activa = False
            self.marcador["EMPATES"] = self.marcador["EMPATES"] + 1
            mensaje = "¡EMPATE! El tablero está lleno."
            self.lbl_estado.configure(text=mensaje, fg="#FACC15")
            self._actualizar_tablero()
            messagebox.showinfo("Fin de la partida", mensaje)
            return True

        self.turno = game_logic.cambiar_turno(self.turno)
        self.lbl_estado.configure(text="Turno del jugador '" + self.turno + "'.", fg="#F8FAFC")
        self._actualizar_tablero()
        return False

    def jugar_casilla(self, fila, col):
        if not self.partida_activa:
            return

        if not game_logic.es_jugada_valida(self.tablero, fila, col):
            messagebox.showwarning("Jugada inválida", "La casilla ya está ocupada o fuera de rango.")
            return

        colocada = game_logic.colocar_ficha(self.tablero, fila, col, self.turno)
        if not colocada:
            messagebox.showwarning("Jugada inválida", "No se pudo colocar la ficha.")
            return

        self._revisar_fin_o_turno()

    def nueva_partida(self):
        self.tablero = game_logic.crear_tablero()
        self.turno = "X"
        self.partida_activa = True
        self.linea_ganadora = None
        self.lbl_estado.configure(text="Turno del jugador 'X'.", fg="#F8FAFC")
        self._actualizar_tablero()

    def reiniciar_marcador(self):
        self.marcador = {"X": 0, "O": 0, "EMPATES": 0}
        self.nueva_partida()


def main():
    root = tk.Tk()
    InterfazTresEnRaya(root)
    root.mainloop()


if __name__ == "__main__":
    main()
