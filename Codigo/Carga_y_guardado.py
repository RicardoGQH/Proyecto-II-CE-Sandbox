'''
Archivo destinado a el sistema de guardado del proyecto
introducción a la Programción
segundo semestre del 2026
Ricardo Gómez Quesada
Jesus Guerrero Zamora
'''

#Librerias importadas============================================================================================================
import tkinter as tk
from tkinter import filedialog
from Elementos import *
import random
import json

#Funciones=======================================================================================================================
#Funcion que carga un mundo guardado
#entradas: la funcion como tal no tiene, pero se debe ingresar un archivo
#salidas: un diccionario con el formato de Mundo.exportar() (n, matriz, fuego, animales), o None si se cancela.
#         Si el archivo antiguo solo contenia una matriz (lista de listas) se convierte al formato nuevo.
#         Lanza ValueError si el archivo no se puede leer o no es JSON valido.
#efectos: ninguno sobre el mundo; quien llama debe pasar el diccionario a Mundo.importar()
def cargar_matriz():
    ventana = tk.Tk()
    ventana.withdraw()
    ventana.attributes("-topmost", True)
    ruta = filedialog.askopenfilename(title="Selecciona una matriz", filetypes=[("JSON", "*.json"), ("Todos", "*.*")])

    ventana.destroy()

    if not ruta:            # el usuario canceló
        return None

    try:
        with open(ruta, encoding="utf-8") as f:
            datos = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        raise ValueError(f"no se pudo leer el archivo: {e}") from e

    if isinstance(datos, list):     # formato antiguo: solo la matriz
        datos = {"n": len(datos), "matriz": datos}
    return datos
    
#funcion que guarda un mundo
#entradas: el mundo (objeto Mundo de sandbox_motor) que se quiere guardar
#salidas: True si se guardo, False si el usuario cancelo
#efectos: se crea un archivo json con mundo.exportar() (matriz + fuego + animales) para ser cargado posteriormente

def guardar_matriz(mundo):
    ventana = tk.Tk()
    ventana.withdraw()
    ventana.attributes("-topmost", True)
    ruta = filedialog.asksaveasfilename(title="Guardar matriz como",defaultextension=".json", filetypes=[("JSON", "*.json")])
    ventana.destroy()

    if not ruta:            # el usuario canceló
        return False

    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(mundo.exportar(), f)
    return True