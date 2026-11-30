"""Demo mínima para ver el motor en acción. Ejecutar: python demo_tkinter.py
(La interfaz completa -guardar, cargar, rectángulo, configurar N- es de otro ámbito.)"""
import tkinter as tk
from sandbox_motor import *

COLORES = {AIRE: "#87ceeb", ARENA: "#e6cf8e", AGUA: "#2f7fe0", PIEDRA: "#808080",
           TIERRA: "#7a4a21", FUEGO: "#ff6a00", SEMILLA: "#c9a227", PASTO: "#3fae3a",
           PLANTA_1: "#a6e05a", PLANTA_2: "#4caf50", PLANTA_3: "#1b7a2f", ANIMAL: "#5c3317"}
HERRAMIENTAS = [("Arena", ARENA), ("Agua", AGUA), ("Piedra", PIEDRA), ("Tierra", TIERRA),
                ("Fuego", FUEGO), ("Semilla", SEMILLA), ("Planta", PLANTA_1),
                ("Animal", ANIMAL), ("Borrador", AIRE)]      # el pasto no es seleccionable
N, CELDA, MS = 40, 14, 60


class App:
    def __init__(self, raiz):
        self.w = Mundo(N)
        self.elemento = tk.IntVar(value=ARENA)
        self.pincel = tk.IntVar(value=2)
        barra = tk.Frame(raiz)
        barra.pack(fill="x")
        for texto, codigo in HERRAMIENTAS:
            tk.Radiobutton(barra, text=texto, value=codigo, variable=self.elemento,
                           indicatoron=False, padx=6).pack(side="left")
        tk.Scale(barra, from_=1, to=8, orient="horizontal", label="Pincel",
                 variable=self.pincel).pack(side="left", padx=8)
        tk.Button(barra, text="Limpiar", command=self.w.limpiar).pack(side="left")
        self.c = tk.Canvas(raiz, width=N * CELDA, height=N * CELDA, highlightthickness=0)
        self.c.pack()
        self.ids = [[self.c.create_rectangle(x * CELDA, y * CELDA, (x + 1) * CELDA, (y + 1) * CELDA,
                                             fill=COLORES[AIRE], width=0)
                     for x in range(N)] for y in range(N)]
        self.previo = [[AIRE] * N for _ in range(N)]
        self.c.bind("<Button-1>", self.dibujar)
        self.c.bind("<B1-Motion>", self.dibujar)
        self.ciclo()

    def dibujar(self, e):
        self.w.pintar(e.x // CELDA, e.y // CELDA, self.pincel.get(), self.elemento.get())

    def ciclo(self):
        self.w.paso()
        for y in range(N):
            for x in range(N):
                v = self.w.m[y][x]
                if v != self.previo[y][x]:
                    self.c.itemconfig(self.ids[y][x], fill=COLORES[v])
                    self.previo[y][x] = v
        self.c.after(MS, self.ciclo)


if __name__ == "__main__":
    raiz = tk.Tk()
    raiz.title("Sandbox de Elementos - demo")
    App(raiz)
    raiz.mainloop()
