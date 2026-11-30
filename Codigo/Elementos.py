
'''
Archivo destinado a albergar todos los elementos utilizados
introducción a la Programción
segundo semestre del 2026
Ricardo Gómez Quesada
Jesus Guerrero Zamora
'''
import pygame

#Parametros============================================================================================================
tamaño_ventana=(800,500)
fps=60
timer=pygame.time.Clock()
elemento=0
mundo=None              # instancia de sandbox_motor.Mundo (la crea Interfaz.py)
frames_por_paso=4       # el motor avanza 1 tick cada N frames (60 fps / 4 = 15 ticks por segundo)
pausado=False           # True = la simulación está detenida (se puede seguir pintando)
texto_error=""

#Colores===============================================================================================================
NEGRO = (0, 0, 0)
BLANCO = (255, 255, 255)
ROJO = (255, 0, 0)
VERDE = (0, 255, 0)
AZUL = (0, 0, 255)
AMARILLO = (255, 255, 0)
NARANJA = (255, 165, 0)
MORADO = (128, 0, 128)
GRIS = (128, 128, 128)
CELESTE = (135, 206, 235)
