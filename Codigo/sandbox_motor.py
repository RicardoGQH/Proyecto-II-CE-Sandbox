'''
Archivo destinado a comportamiento e interacciones entre los elementos
Introducción a la Programción
segundo semestre del 2026
Ricardo Gómez Quesada
Jesus Guerrero Zamora
'''
# INFORMACIÓN DEL ARCHIVO
# Archivo destinado a gestionar la lógica y las reglas de simulación del sandbox.
# Contiene la clase Mundo y los procesos físicos e interactivos de los elementos.

# LIBRERÍAS IMPORTADAS========================================================================================================
import random

# CONSTANTES Y CONFIGURACIÓN==================================================================================================

# ----------------------------- Códigos -----------------------------
AIRE, ARENA, AGUA, PIEDRA, TIERRA, FUEGO, SEMILLA, PASTO = range(8)
PLANTA_1, PLANTA_2, PLANTA_3, ANIMAL = 8, 9, 10, 11   # plantas: etapas 1, 2 y 3
CODIGOS = tuple(range(12))
PLANTAS = (PLANTA_1, PLANTA_2, PLANTA_3)
INFLAMABLES = (PASTO, SEMILLA) + PLANTAS
SOLIDOS_ESCALABLES = (ARENA, PIEDRA, TIERRA, PASTO, SEMILLA)
VECINOS = ((0, -1), (0, 1), (-1, 0), (1, 0))          # arriba, abajo, izquierda, derecha

CONFIG_DEFECTO = {
    "p_pasto": 0.15,         # prob. por tick de que tierra junto a agua pase a pasto
    "p_germinar": 0.20,      # prob. por tick de que una semilla sobre pasto germine
    "p_crecer": 0.10,        # prob. por tick de que una planta crezca una casilla
    "p_propagar": 0.25,      # prob. por tick de que el fuego encienda a un vecino inflamable
    "vida_fuego": (8, 16),   # duración (min, max) en ticks de una casilla de fuego
    "vel_animal": 3,         # el animal camina cada `vel_animal` ticks
    "comer_plantas": True,   # opcional: el animal come plantas
    "morir_fuego": True,     # opcional: el animal muere al tocar fuego
}


# CLASES========================================================================================================================
# Descripción: Representa el mundo del sandbox y administra su matriz, configuración y simulación.
# Entradas: n (dimensión), semilla (opcional) y opciones de configuración.
# Salidas: Un objeto Mundo con la matriz y los datos auxiliares inicializados.
# Efectos: Gestiona el estado completo de los elementos y ejecuta sus reglas de comportamiento.
class Mundo:
    # Descripción: Inicializa el mundo y configura los parámetros de la simulación.
    # Entradas: n (int): dimensión de la matriz; semilla (opcional): valor para controlar la aleatoriedad; opciones: configuraciones adicionales.
    # Salidas: Ninguna.
    # Efectos: Crea la configuración, el generador aleatorio, el contador de ticks y la matriz inicial.
    def __init__(self, n=40, semilla=None, **opciones):
        if not isinstance(n, int) or not 20 <= n <= 100:
            raise ValueError("N debe ser un entero entre 20 y 100")
        desconocidas = set(opciones) - set(CONFIG_DEFECTO)
        if desconocidas:
            raise TypeError(f"Opciones desconocidas: {sorted(desconocidas)}")
        self.cfg = dict(CONFIG_DEFECTO)
        self.cfg.update(opciones)
        self.rng = random.Random(semilla)
        self.ticks = 0
        self._reiniciar(n)

    # Descripción: Crea o restablece las matrices y los datos auxiliares del mundo.
    # Entradas: n (int): dimensión de la matriz.
    # Salidas: Ninguna.
    # Efectos: Reinicia la matriz de elementos, la duración y los restos del fuego, y las direcciones de los animales.
    def _reiniciar(self, n):
        self.n = n
        self.m = [[AIRE] * n for _ in range(n)]
        self.vida = [[0] * n for _ in range(n)]
        self.resto = [[AIRE] * n for _ in range(n)]
        self.dir_animal = {}

    # UTILIDADES=================================================================================================================
    # Descripción: Comprueba si una coordenada pertenece a los límites de la matriz.
    # Entradas: x e y (int): coordenadas de la casilla.
    # Salidas: True si la coordenada está dentro del mundo; False en caso contrario.
    # Efectos: Ninguno.
    def dentro(self, x, y):
        return 0 <= x < self.n and 0 <= y < self.n

    # Descripción: Obtiene el código almacenado en una casilla.
    # Entradas: x e y (int): coordenadas de la casilla.
    # Salidas: El código del elemento o None si la coordenada está fuera de la matriz.
    # Efectos: Ninguno.
    def valor(self, x, y):
        """Código de la casilla, o None si está fuera de la matriz."""
        return self.m[y][x] if self.dentro(x, y) else None

    # Descripción: Comprueba si alguna de las casillas vecinas contiene un elemento determinado.
    # Entradas: x e y (int): coordenadas de la casilla; codigo (int): elemento que se desea buscar.
    # Salidas: True si encuentra el código entre los vecinos; False en caso contrario.
    # Efectos: Ninguno.
    def _toca(self, x, y, codigo):
        return any(self.valor(x + dx, y + dy) == codigo for dx, dy in VECINOS)

    # Descripción: Genera una duración aleatoria para una nueva casilla de fuego.
    # Entradas: Ninguna.
    # Salidas: Un entero dentro del intervalo configurado para la duración del fuego.
    # Efectos: Utiliza el generador aleatorio del mundo.
    def _vida_nueva(self):
        return self.rng.randint(*self.cfg["vida_fuego"])

    # Descripción: Cuenta cuántas casillas contienen un código determinado.
    # Entradas: codigo (int): código del elemento que se desea contar.
    # Salidas: Cantidad de casillas que contienen ese código.
    # Efectos: Ninguno.
    def contar(self, codigo):
        return sum(fila.count(codigo) for fila in self.m)

    # EDICIÓN====================================================================================================================
    # Descripción: Coloca un elemento en una coordenada y mantiene coherentes los datos auxiliares.
    # Entradas: x e y (int): coordenadas; codigo (int): código del elemento que se desea colocar.
    # Salidas: True si se realizó la operación; False si la coordenada o el código no son válidos.
    # Efectos: Actualiza la matriz y, cuando corresponde, los datos auxiliares del fuego o la dirección del animal.
    def colocar(self, x, y, codigo):
        """Pone `codigo` en (x, y) manteniendo coherentes los datos auxiliares."""
        if not self.dentro(x, y) or codigo not in CODIGOS:
            return False
        anterior = self.m[y][x]
        if anterior == ANIMAL:
            self.dir_animal.pop((x, y), None)
        if codigo == FUEGO:
            if anterior != FUEGO:
                self.resto[y][x] = TIERRA if anterior == PASTO else AIRE
            self.vida[y][x] = self._vida_nueva()
        elif anterior == FUEGO:
            self.vida[y][x] = 0
            self.resto[y][x] = AIRE
        self.m[y][x] = codigo
        return True

    # Descripción: Aplica un pincel cuadrado centrado en una casilla.
    # Entradas: cx y cy (int): coordenadas centrales; tam (int): tamaño del pincel; codigo (int): elemento que se colocará.
    # Salidas: Ninguna.
    # Efectos: Modifica las casillas cubiertas por el pincel que se encuentren dentro de la matriz.
    def pintar(self, cx, cy, tam, codigo):
        """Pincel cuadrado de `tam` x `tam` centrado en (cx, cy), recortado a la matriz."""
        desde = -(tam // 2)
        for dy in range(desde, desde + tam):
            for dx in range(desde, desde + tam):
                self.colocar(cx + dx, cy + dy, codigo)

    # Descripción: Limpia el mundo y reinicia el contador de simulación.
    # Entradas: Ninguna.
    # Salidas: Ninguna.
    # Efectos: Restablece la matriz y todos los datos auxiliares a sus valores iniciales.
    def limpiar(self):
        self._reiniciar(self.n)
        self.ticks = 0

    # SIMULACIÓN================================================================================================================
    # Descripción: Ejecuta un ciclo completo de la simulación.
    # Entradas: Ninguna.
    # Salidas: Ninguna.
    # Efectos: Incrementa los ticks y ejecuta la física, las reacciones, el comportamiento del fuego y el de los animales.
    def paso(self):
        self.ticks += 1
        self._movido = set()
        self._fisica()
        self._reacciones()
        self._fuego()
        self._animales()

    # ---- E4: arena, agua, semillas (de abajo hacia arriba) ----
    # Descripción: Actualiza el movimiento de arena, agua y semillas.
    # Entradas: Ninguna; utiliza la matriz y el estado actual del mundo.
    # Salidas: Ninguna.
    # Efectos: Mueve los elementos según sus reglas físicas y evita procesar dos veces una casilla movida durante el mismo tick.
    def _fisica(self):
        n, m = self.n, self.m
        izq_der = self.ticks % 2 == 0          # alterna el sentido para evitar sesgos
        for y in range(n - 1, -1, -1):
            for x in (range(n) if izq_der else range(n - 1, -1, -1)):
                if (x, y) in self._movido:
                    continue
                c = m[y][x]
                if c == ARENA:
                    self._arena(x, y)
                elif c == AGUA:
                    self._agua(x, y)
                elif c == SEMILLA:
                    self._semilla(x, y)

    # Descripción: Traslada el contenido de una casilla a otra.
    # Entradas: x e y (int): coordenadas de origen; nx y ny (int): coordenadas de destino.
    # Salidas: Ninguna.
    # Efectos: Intercambia los valores de las dos casillas y registra las posiciones como movidas.
    def _mover(self, x, y, nx, ny):
        m = self.m
        m[ny][nx], m[y][x] = m[y][x], m[ny][nx]
        self._movido.add((nx, ny))
        self._movido.add((x, y))

    # Descripción: Devuelve los dos sentidos laterales en un orden aleatorio.
    # Entradas: Ninguna.
    # Salidas: Lista con los desplazamientos -1 y 1 en orden aleatorio.
    # Efectos: Modifica el orden de la lista mediante el generador aleatorio.
    def _lados(self):
        lados = [-1, 1]
        self.rng.shuffle(lados)
        return lados

    # Descripción: Aplica las reglas de caída y desplazamiento diagonal de la arena.
    # Entradas: x e y (int): coordenadas de la casilla de arena.
    # Salidas: Ninguna.
    # Efectos: Puede mover la arena hacia abajo o en diagonal si encuentra espacio disponible.
    def _arena(self, x, y):
        abajo = self.valor(x, y + 1)
        if abajo in (AIRE, AGUA):              # cae (y se hunde en el agua)
            self._mover(x, y, x, y + 1)
            return
        if abajo is None:
            return
        for dx in self._lados():               # diagonal si hay obstáculo debajo
            if self.valor(x + dx, y) == AIRE and self.valor(x + dx, y + 1) == AIRE:
                self._mover(x, y, x + dx, y + 1)
                return

    # Descripción: Aplica las reglas de caída, desplazamiento diagonal y flujo lateral del agua.
    # Entradas: x e y (int): coordenadas de la casilla de agua.
    # Salidas: Ninguna.
    # Efectos: Puede mover el agua hacia abajo, en diagonal o lateralmente.
    def _agua(self, x, y):
        if self.valor(x, y + 1) == AIRE:       # cae
            self._mover(x, y, x, y + 1)
            return
        lados = self._lados()
        for dx in lados:                       # diagonal
            if self.valor(x + dx, y) == AIRE and self.valor(x + dx, y + 1) == AIRE:
                self._mover(x, y, x + dx, y + 1)
                return
        for dx in lados:                       # fluye lateralmente
            if self.valor(x + dx, y) == AIRE:
                self._mover(x, y, x + dx, y)
                return

    # Descripción: Actualiza el comportamiento de una semilla según la casilla inferior.
    # Entradas: x e y (int): coordenadas de la semilla.
    # Salidas: Ninguna.
    # Efectos: Mueve la semilla hacia abajo si hay aire o puede convertirla en la primera etapa de planta sobre pasto.
    def _semilla(self, x, y):
        abajo = self.valor(x, y + 1)
        if abajo == AIRE:
            self._mover(x, y, x, y + 1)
        elif abajo == PASTO and self.rng.random() < self.cfg["p_germinar"]:
            self.m[y][x] = PLANTA_1

    # ---- E5/E6: tierra->pasto y plantas ----
    # Descripción: Actualiza la conversión de tierra en pasto y el crecimiento de las plantas.
    # Entradas: Ninguna; utiliza la matriz y las probabilidades configuradas.
    # Salidas: Ninguna.
    # Efectos: Modifica las casillas de tierra cercanas al agua y procesa las etapas de crecimiento de las plantas.
    def _reacciones(self):
        n, m = self.n, self.m
        for y in range(n):                     # de arriba hacia abajo
            for x in range(n):
                c = m[y][x]
                if c == TIERRA:
                    if self._toca(x, y, AGUA) and self.rng.random() < self.cfg["p_pasto"]:
                        m[y][x] = PASTO
                elif c in PLANTAS:
                    self._planta(x, y)

    # Descripción: Aplica las reglas de soporte y crecimiento de una planta.
    # Entradas: x e y (int): coordenadas de la planta.
    # Salidas: Ninguna.
    # Efectos: Elimina la planta si pierde su soporte o puede hacerla crecer una etapa hacia arriba.
    def _planta(self, x, y):
        if self.valor(x, y + 1) in (AIRE, AGUA):   # sin soporte: se desprende
            self.m[y][x] = AIRE
            return
        c = self.m[y][x]
        if (c < PLANTA_3 and self.valor(x, y - 1) == AIRE
                and self.rng.random() < self.cfg["p_crecer"]):
            self.m[y - 1][x] = c + 1               # crece hacia arriba: 8 -> 9 -> 10

    # ---- E5: fuego ----
    # Descripción: Actualiza la duración, extinción y propagación de las casillas de fuego.
    # Entradas: Ninguna; utiliza la matriz y los datos auxiliares del fuego.
    # Salidas: Ninguna.
    # Efectos: Reduce la duración del fuego, lo apaga al agotarse o al tocar agua, y puede encender elementos inflamables vecinos.
    def _fuego(self):
        n, m = self.n, self.m
        fuegos = [(x, y) for y in range(n) for x in range(n) if m[y][x] == FUEGO]
        for x, y in fuegos:                    # lista previa: lo recién encendido espera al próximo tick
            if self._toca(x, y, AGUA):
                self._apagar(x, y)
                continue
            self.vida[y][x] -= 1
            if self.vida[y][x] <= 0:
                self._apagar(x, y)
                continue
            for dx, dy in VECINOS:
                nx, ny = x + dx, y + dy
                if (self.valor(nx, ny) in INFLAMABLES
                        and self.rng.random() < self.cfg["p_propagar"]):
                    self._encender(nx, ny)

    # Descripción: Convierte una casilla inflamable en fuego y registra sus datos auxiliares.
    # Entradas: x e y (int): coordenadas de la casilla que se encenderá.
    # Salidas: Ninguna.
    # Efectos: Guarda qué elemento quedará al apagarse, asigna una duración y cambia el contenido de la matriz a fuego.
    def _encender(self, x, y):
        self.resto[y][x] = TIERRA if self.m[y][x] == PASTO else AIRE
        self.vida[y][x] = self._vida_nueva()
        self.m[y][x] = FUEGO

    # Descripción: Apaga una casilla de fuego y restaura el elemento que había debajo.
    # Entradas: x e y (int): coordenadas de la casilla de fuego.
    # Salidas: Ninguna.
    # Efectos: Restaura el contenido registrado y reinicia los datos auxiliares del fuego.
    def _apagar(self, x, y):
        self.m[y][x] = self.resto[y][x]
        self.resto[y][x] = AIRE
        self.vida[y][x] = 0

    # ---- E6: animales (una sola casilla, código 11) ----
    # Descripción: Procesa el comportamiento de todos los animales presentes en el mundo.
    # Entradas: Ninguna; utiliza la matriz, los ticks y la configuración.
    # Salidas: Ninguna.
    # Efectos: Determina si corresponde caminar y actualiza cada animal que todavía no se haya movido en el ciclo.
    def _animales(self):
        n, m = self.n, self.m
        camina = self.ticks % self.cfg["vel_animal"] == 0
        self._movido_a = set()
        for x, y in [(x, y) for y in range(n) for x in range(n) if m[y][x] == ANIMAL]:
            if (x, y) not in self._movido_a and m[y][x] == ANIMAL:
                self._animal(x, y, camina)

    # Descripción: Actualiza el comportamiento individual de un animal.
    # Entradas: x e y (int): coordenadas del animal; camina (bool): indica si puede avanzar horizontalmente en este tick.
    # Salidas: Ninguna.
    # Efectos: Puede morir al tocar fuego, caer por gravedad, caminar, comer plantas, subir un escalón o cambiar de dirección.
    def _animal(self, x, y, camina):
        if self.cfg["morir_fuego"] and self._toca(x, y, FUEGO):
            self.colocar(x, y, AIRE)           # muere (opcional)
            return
        if self.valor(x, y + 1) == AIRE:       # gravedad
            self._mover_animal(x, y, x, y + 1)
            return
        if not camina:
            return
        d = self.dir_animal.get((x, y), 1)     # por defecto va hacia la derecha
        nx = x + d
        f = self.valor(nx, y)
        if f == AIRE:
            if self._aterrizaje(nx, y) not in (AGUA, FUEGO):   # no caer al agua ni al fuego
                self._mover_animal(x, y, nx, y, d)
                return
        elif f in PLANTAS and self.cfg["comer_plantas"]:
            self.m[y][nx] = AIRE               # come la casilla de planta (opcional)
            return
        elif f in SOLIDOS_ESCALABLES:          # sube un escalón de 1 casilla
            if self.valor(x, y - 1) == AIRE and self.valor(nx, y - 1) == AIRE:
                self._mover_animal(x, y, nx, y - 1, d)
                return
        self.dir_animal[(x, y)] = -d           # obstáculo, borde, agua o fuego: da media vuelta

    # Descripción: Busca el primer elemento sólido situado debajo de una coordenada.
    # Entradas: x e y (int): coordenadas desde las que se inicia la búsqueda.
    # Salidas: Código del primer elemento distinto de aire encontrado; PIEDRA si se alcanza el borde inferior.
    # Efectos: Ninguno.
    def _aterrizaje(self, x, y):
        """Código de la primera casilla no vacía bajo (x, y); PIEDRA si es el borde inferior."""
        for yy in range(y + 1, self.n):
            if self.m[yy][x] != AIRE:
                return self.m[yy][x]
        return PIEDRA

    # Descripción: Traslada un animal a otra casilla y conserva su dirección.
    # Entradas: x e y (int): coordenadas de origen; nx y ny (int): coordenadas de destino; d (opcional): dirección horizontal.
    # Salidas: Ninguna.
    # Efectos: Actualiza la matriz, el diccionario de direcciones y el registro de animales movidos.
    def _mover_animal(self, x, y, nx, ny, d=None):
        d = self.dir_animal.pop((x, y), 1) if d is None else d
        self.dir_animal.pop((x, y), None)
        self.m[y][x] = AIRE
        self.m[ny][nx] = ANIMAL
        self.dir_animal[(nx, ny)] = d
        self._movido_a.add((nx, ny))

    # GUARDADO===================================================================================================================
    # Descripción: Prepara los datos del mundo para guardarlos en un archivo.
    # Entradas: Ninguna.
    # Salidas: Un diccionario serializable con la dimensión, la matriz y los datos auxiliares del fuego y los animales.
    # Efectos: Crea copias de los datos necesarios sin modificar el mundo.
    def exportar(self):
        """Diccionario serializable (JSON) con matriz, N y datos auxiliares."""
        n = self.n
        return {
            "n": n,
            "matriz": [fila[:] for fila in self.m],
            "fuego": [[x, y, self.vida[y][x], self.resto[y][x]]
                      for y in range(n) for x in range(n) if self.m[y][x] == FUEGO],
            "animales": [[x, y, d] for (x, y), d in self.dir_animal.items()
                         if self.m[y][x] == ANIMAL],
        }

    # Descripción: Carga en el mundo los datos obtenidos mediante exportar().
    # Entradas: datos (dict): información del mundo que se desea cargar.
    # Salidas: Ninguna. Lanza ValueError si los datos no son válidos.
    # Efectos: Valida la dimensión, la matriz y los datos auxiliares; después reconstruye el estado del mundo.
    def importar(self, datos):
        """Carga un diccionario de exportar(). Lanza ValueError si es inválido (no modifica el mundo)."""
        try:
            n = datos["n"]
            matriz = datos["matriz"]
            if not isinstance(n, int) or not 20 <= n <= 100:
                raise ValueError("N fuera de rango")
            if len(matriz) != n or any(len(f) != n for f in matriz):
                raise ValueError("la matriz no es N x N")
            if any(type(c) is not int or c not in CODIGOS for f in matriz for c in f):
                raise ValueError("hay códigos desconocidos")
            fuego = [(int(x), int(y), int(v), int(r)) for x, y, v, r in datos.get("fuego", [])]
            animales = [(int(x), int(y), int(d)) for x, y, d in datos.get("animales", [])]
            if any(not (0 <= x < n and 0 <= y < n) for x, y, *_ in fuego + animales):
                raise ValueError("datos auxiliares fuera de la matriz")
        except (KeyError, TypeError) as e:
            raise ValueError(f"archivo inválido: {e}") from e
        self._reiniciar(n)
        self.m = [fila[:] for fila in matriz]
        for x, y, v, r in fuego:
            if self.m[y][x] == FUEGO:
                self.vida[y][x] = max(1, v)
                self.resto[y][x] = r if r in (AIRE, TIERRA) else AIRE
        for y in range(n):                     # fuego sin datos auxiliares: valores por defecto
            for x in range(n):
                if self.m[y][x] == FUEGO and self.vida[y][x] == 0:
                    self.vida[y][x] = self._vida_nueva()
        for x, y, d in animales:
            if self.m[y][x] == ANIMAL:
                self.dir_animal[(x, y)] = -1 if d < 0 else 1
