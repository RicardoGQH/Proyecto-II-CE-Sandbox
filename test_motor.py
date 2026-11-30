"""Pruebas del motor del Sandbox. Ejecutar: python -m unittest -v test_motor"""
import unittest
from sandbox_motor import *

N = 20


def mundo(**cfg):
    base = dict(p_pasto=1.0, p_germinar=1.0, p_crecer=1.0, p_propagar=1.0,
                vida_fuego=(3, 3), vel_animal=1)
    base.update(cfg)
    return Mundo(N, semilla=1, **base)


def correr(w, k):
    for _ in range(k):
        w.paso()


def piso(w):
    for x in range(N):
        w.colocar(x, N - 1, PIEDRA)


class E4ElementosFisicos(unittest.TestCase):
    def test_01_arena_cae_hasta_el_piso(self):
        w = mundo()
        w.colocar(5, 0, ARENA)
        correr(w, 25)
        self.assertEqual(w.m[19][5], ARENA)
        self.assertEqual(w.contar(ARENA), 1)

    def test_02_arena_se_desliza_en_diagonal_ante_obstaculo(self):
        w = mundo()
        w.colocar(5, 19, PIEDRA)
        w.colocar(5, 0, ARENA)
        correr(w, 30)
        self.assertEqual(w.m[18][5], AIRE)
        self.assertIn(ARENA, (w.m[19][4], w.m[19][6]))

    def test_03_arena_se_hunde_en_agua(self):
        w = mundo()
        w.colocar(4, 19, PIEDRA)
        w.colocar(6, 19, PIEDRA)
        w.colocar(5, 19, AGUA)
        w.colocar(5, 18, ARENA)
        w.paso()
        self.assertEqual((w.m[19][5], w.m[18][5]), (ARENA, AGUA))

    def test_04_agua_se_acumula_en_recipiente(self):
        w = mundo()
        for x in range(8, 13):
            w.colocar(x, 19, PIEDRA)
        for y in (17, 18):
            w.colocar(8, y, PIEDRA)
            w.colocar(12, y, PIEDRA)
        for y in range(3):
            w.colocar(10, y, AGUA)
        correr(w, 80)
        self.assertEqual(sum(w.m[18][x] == AGUA for x in (9, 10, 11)), 3)
        self.assertEqual(w.contar(AGUA), 3)

    def test_05_agua_se_desborda_si_el_recipiente_se_llena(self):
        w = mundo()
        for x in range(8, 13):
            w.colocar(x, 19, PIEDRA)
        w.colocar(8, 18, PIEDRA)
        w.colocar(12, 18, PIEDRA)
        for y in range(6):
            w.colocar(10, y, AGUA)
        correr(w, 200)
        dentro = sum(w.m[18][x] == AGUA for x in (9, 10, 11))
        fuera = sum(w.m[y][x] == AGUA for y in range(N) for x in range(N) if x < 8 or x > 12)
        self.assertEqual(dentro, 3)
        self.assertGreaterEqual(fuera, 1)
        self.assertEqual(w.contar(AGUA), 6)

    def test_06_piedra_y_tierra_permanecen_fijas(self):
        w = mundo()
        w.colocar(5, 5, PIEDRA)
        w.colocar(7, 5, TIERRA)
        correr(w, 20)
        self.assertEqual((w.m[5][5], w.m[5][7]), (PIEDRA, TIERRA))

    def test_07_tierra_con_agua_se_vuelve_pasto_y_sin_agua_no(self):
        w = mundo()
        w.colocar(4, 19, PIEDRA)
        w.colocar(7, 19, PIEDRA)
        w.colocar(5, 19, TIERRA)
        w.colocar(6, 19, AGUA)
        w.colocar(12, 19, TIERRA)              # control sin agua
        correr(w, 3)
        self.assertEqual(w.m[19][5], PASTO)
        self.assertEqual(w.m[19][12], TIERRA)


class E5FuegoPastoInteracciones(unittest.TestCase):
    def test_08_fuego_convierte_pasto_en_tierra_de_forma_progresiva(self):
        w = mundo()
        for x in range(5, 10):
            w.m[19][x] = PASTO
        w.colocar(5, 18, FUEGO)
        w.paso()
        self.assertGreaterEqual(w.contar(PASTO), 3)    # aún no arde todo
        correr(w, 30)
        self.assertEqual([w.m[19][x] for x in range(5, 10)], [TIERRA] * 5)
        self.assertEqual(w.contar(FUEGO), 0)

    def test_09_agua_extingue_el_fuego(self):
        w = mundo(vida_fuego=(50, 50))
        for p in ((4, 11), (6, 11), (5, 12)):
            w.colocar(*p, PIEDRA)
        w.colocar(5, 11, AGUA)
        w.colocar(5, 10, FUEGO)
        w.paso()
        self.assertEqual(w.m[10][5], AIRE)

    def test_10_fuego_tiene_duracion_limitada(self):
        w = mundo(vida_fuego=(5, 5))
        w.colocar(5, 10, FUEGO)
        correr(w, 4)
        self.assertEqual(w.m[10][5], FUEGO)
        w.paso()
        self.assertEqual(w.m[10][5], AIRE)

    def test_11_fuego_quema_plantas_y_no_toca_piedra(self):
        w = mundo(vida_fuego=(6, 6))
        w.m[19][5] = PASTO
        w.m[18][5] = PLANTA_1
        w.m[17][5] = PLANTA_2
        w.colocar(4, 19, PIEDRA)
        w.colocar(4, 18, FUEGO)
        correr(w, 30)
        self.assertEqual((w.m[18][5], w.m[17][5]), (AIRE, AIRE))
        self.assertEqual((w.m[19][5], w.m[19][4]), (TIERRA, PIEDRA))

    def test_12_ciclo_pasto_fuego_tierra_agua_pasto(self):
        w = mundo()
        for p in ((4, 19), (7, 19)):
            w.colocar(*p, PIEDRA)
        w.m[19][5] = PASTO
        w.colocar(5, 18, FUEGO)
        correr(w, 10)
        self.assertEqual(w.m[19][5], TIERRA)
        w.colocar(6, 19, AGUA)
        correr(w, 3)
        self.assertEqual(w.m[19][5], PASTO)


class E6Plantas(unittest.TestCase):
    def test_13_semilla_germina_solo_sobre_pasto(self):
        w = mundo()
        w.m[19][5] = PASTO
        w.m[19][10] = TIERRA
        w.colocar(5, 10, SEMILLA)
        w.colocar(10, 10, SEMILLA)
        correr(w, 25)
        self.assertEqual(w.m[18][5], PLANTA_1)
        self.assertEqual(w.m[18][10], SEMILLA)

    def test_14_crece_en_3_etapas_y_se_detiene(self):
        w = mundo()
        w.m[19][5] = PASTO
        w.m[18][5] = PLANTA_1
        correr(w, 1)
        self.assertEqual((w.m[18][5], w.m[17][5], w.m[16][5]), (PLANTA_1, PLANTA_2, AIRE))
        correr(w, 1)
        self.assertEqual(w.m[16][5], PLANTA_3)
        correr(w, 20)
        self.assertEqual((w.m[18][5], w.m[17][5], w.m[16][5], w.m[15][5]),
                         (PLANTA_1, PLANTA_2, PLANTA_3, AIRE))

    def test_15_sin_espacio_no_crece(self):
        w = mundo()
        w.m[19][5] = PASTO
        w.m[18][5] = PLANTA_1
        w.colocar(5, 17, PIEDRA)
        correr(w, 20)
        self.assertEqual((w.m[18][5], w.m[17][5]), (PLANTA_1, PIEDRA))

    def test_16_exportar_importar_conserva_etapas_y_fuego(self):
        w = mundo()
        w.m[19][5], w.m[18][5], w.m[17][5], w.m[16][5] = PASTO, PLANTA_1, PLANTA_2, PLANTA_3
        w.m[19][9] = PASTO
        w.colocar(9, 19, FUEGO)
        w.colocar(2, 18, ANIMAL)
        w.dir_animal[(2, 18)] = -1
        datos = w.exportar()
        w2 = mundo()
        w2.importar(datos)
        self.assertEqual(w2.m, w.m)
        self.assertEqual(w2.resto[19][9], TIERRA)
        self.assertEqual(w2.dir_animal, {(2, 18): -1})

    def test_17_importar_invalido_lanza_error_sin_alterar_el_mundo(self):
        w = mundo()
        w.colocar(3, 3, PIEDRA)
        for malo in ({}, {"n": 20, "matriz": [[0] * 5]}, {"n": 20, "matriz": [[99] * 20] * 20},
                     {"n": 7, "matriz": []}):
            with self.assertRaises(ValueError):
                w.importar(malo)
        self.assertEqual(w.m[3][3], PIEDRA)


class E6Animales(unittest.TestCase):
    def test_18_animal_ocupa_una_sola_casilla(self):
        w = mundo()
        piso(w)
        w.colocar(2, 18, ANIMAL)
        for _ in range(40):
            w.paso()
            self.assertEqual(w.contar(ANIMAL), 1)

    def test_19_camina_de_izquierda_a_derecha(self):
        w = mundo()
        piso(w)
        w.colocar(2, 18, ANIMAL)
        correr(w, 5)
        self.assertEqual(w.m[18][7], ANIMAL)

    def test_20_gravedad_cae_hasta_el_piso(self):
        w = mundo(vel_animal=1000)
        piso(w)
        w.colocar(5, 3, ANIMAL)
        correr(w, 20)
        self.assertEqual(w.m[18][5], ANIMAL)

    def test_21_evita_entrar_al_agua(self):
        w = mundo()
        piso(w)
        for x in (8, 9):
            w.colocar(x, 18, AGUA)
        w.colocar(7, 18, PIEDRA)
        w.colocar(10, 18, PIEDRA)
        w.colocar(2, 18, ANIMAL)
        for _ in range(80):
            w.paso()
            pos = [(x, y) for y in range(N) for x in range(N) if w.m[y][x] == ANIMAL]
            self.assertEqual(len(pos), 1)
            self.assertLessEqual(pos[0][0], 7)
        self.assertEqual(w.contar(AGUA), 2)

    def test_22_no_atraviesa_solidos(self):
        w = mundo()
        piso(w)
        for y in (16, 17, 18):
            w.colocar(8, y, PIEDRA)
        w.colocar(2, 18, ANIMAL)
        for _ in range(60):
            w.paso()
            xs = [x for y in range(N) for x in range(N) if w.m[y][x] == ANIMAL]
            self.assertLessEqual(xs[0], 7)
        self.assertEqual(w.contar(PIEDRA), N + 3)

    def test_23_sube_escalon_de_una_casilla(self):
        w = mundo()
        piso(w)
        w.colocar(8, 18, PIEDRA)
        w.colocar(2, 18, ANIMAL)
        correr(w, 12)
        self.assertGreaterEqual(max(x for y in range(N) for x in range(N) if w.m[y][x] == ANIMAL), 9)

    def test_24_siempre_dentro_de_la_matriz(self):
        w = mundo()
        piso(w)
        w.colocar(2, 18, ANIMAL)
        for _ in range(200):
            w.paso()
            self.assertEqual(w.contar(ANIMAL), 1)

    def test_25_opcional_come_plantas(self):
        for comer in (True, False):
            w = mundo(comer_plantas=comer)
            piso(w)
            w.m[19][6] = PASTO
            w.m[18][6] = PLANTA_1
            w.colocar(5, 18, ANIMAL)
            w.paso()
            self.assertEqual(w.m[18][6], AIRE if comer else PLANTA_1)

    def test_26_opcional_muere_al_tocar_fuego(self):
        for muere in (True, False):
            w = mundo(morir_fuego=muere, vida_fuego=(50, 50))
            piso(w)
            w.colocar(5, 18, ANIMAL)
            w.colocar(6, 18, FUEGO)
            w.paso()
            self.assertEqual(w.contar(ANIMAL), 0 if muere else 1)

    def test_27_colocar_fuera_de_rango_no_falla(self):
        w = mundo()
        self.assertFalse(w.colocar(-1, 5, ARENA))
        self.assertFalse(w.colocar(5, N, ARENA))
        w.pintar(0, 0, 5, ARENA)               # pincel recortado en la esquina
        self.assertEqual(w.contar(ARENA), 9)


if __name__ == "__main__":
    unittest.main(verbosity=2)
