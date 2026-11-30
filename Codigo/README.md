# Proyecto-II-CE-Sandbox
Este repositorio es creado con el objetivo de poder realizar un trabajo en grupo de manera exitosa, para así poder completar el segundo proyecto de introduccion a la programaciión, el cual consiste en un sandbox creado a partir de objetos y matrizes

# INICIAR EL JUEGO
Para iniciar el juego y que las imagenes funcionen, se debe de iniciar el juego abriendo la carpeta desde vscode
# Sandbox de Elementos — Documentación técnica (Estudiante B)

Proyecto II · Introducción a la Programación · Ámbitos E4, E5, E6 y sus pruebas

## Archivos

| Archivo | Descripción |
|---|---|
| `sandbox_motor.py` | Motor de simulación (clase `Mundo`) |
| `test_motor.py` | 27 pruebas unitarias |
| `demo_tkinter.py` | Demo visual mínima con Tkinter |

## Cómo ejecutar

Con los tres archivos en la misma carpeta:

```
python demo_tkinter.py              # demo visual
python -m unittest -v test_motor    # pruebas
```

## 1. Alcance

| Ámbito | Contenido |
|---|---|
| E4 | Arena, agua, piedra, tierra |
| E5 | Fuego, pasto e interacciones entre elementos |
| E6 | Plantas y animales (el animal ocupa **una sola casilla**) |
| E7 | Esta documentación y las pruebas |

Guardar/cargar archivos, pincel con interfaz, rectángulo y configuración de N son de otros ámbitos; el motor solo ofrece `exportar()`, `importar()`, `colocar()`, `pintar()` y `limpiar()`.

## 2. Códigos de la matriz

La matriz `m[y][x]` es la fuente de verdad. No se añadieron códigos nuevos.

| Código | Elemento | Código | Elemento |
|---|---|---|---|
| 0 | Aire | 6 | Semilla |
| 1 | Arena | 7 | Pasto (no seleccionable) |
| 2 | Agua | 8 | Planta etapa 1 |
| 3 | Piedra | 9 | Planta etapa 2 |
| 4 | Tierra | 10 | Planta etapa 3 |
| 5 | Fuego | 11 | Animal terrestre |

### Datos auxiliares

Una casilla guarda un solo código, así que el fuego y el animal necesitan datos extra:

| Dato | Para qué sirve |
|---|---|
| `vida[y][x]` | Ticks que le quedan a cada casilla de fuego |
| `resto[y][x]` | Qué queda al apagarse: `TIERRA` si ardía pasto, si no `AIRE` |
| `dir_animal` | `{(x, y): +1 \| -1}` dirección de cada animal |

La etapa de una planta **no** necesita dato extra: está en el código (8, 9, 10).

### Formato de `exportar()` (JSON)

```
{"n": 40,
 "matriz": [[0, 0, ...], ...],        // N filas de N códigos
 "fuego": [[x, y, vida, resto], ...],
 "animales": [[x, y, dir], ...]}
```

`importar()` valida todo antes de modificar el mundo y lanza `ValueError` si el archivo es inválido (N fuera de 20–100, matriz no cuadrada, códigos desconocidos, datos fuera de la matriz).

## 3. Un tick de simulación

`Mundo.paso()` ejecuta cuatro fases en este orden:

1. **Física** (abajo → arriba): arena, agua y semillas. Cada casilla se mueve a lo sumo una vez por tick.
2. **Reacciones** (arriba → abajo): tierra → pasto y crecimiento de plantas.
3. **Fuego**: apagado, duración y propagación.
4. **Animales**: muerte por fuego, gravedad y caminata.

Las probabilidades y duraciones están en `CONFIG_DEFECTO` y se pueden cambiar al crear el mundo.

## 4. Reglas por elemento (E4)

| Elemento | Regla |
|---|---|
| Arena | Cae si abajo hay aire. Si hay obstáculo, baja en diagonal (exige que el lado y la diagonal estén libres). Extra: se hunde en el agua intercambiando posición. |
| Agua | Cae; si no puede, baja en diagonal; si no, fluye al lado libre. Se acumula en recipientes y se desborda al llenarse. |
| Piedra | Fija. Obstáculo para todos. |
| Tierra | Fija. Con agua en una casilla vecina pasa a pasto (ver sección 5). |

## 5. Fuego, pasto e interacciones (E5)

| Interacción | Regla |
|---|---|
| Tierra + agua | Tierra con agua en alguno de sus 4 vecinos → pasto con prob. `p_pasto` por tick. El agua no se consume. |
| Fuego + pasto | El fuego (4 vecinos) enciende pasto con prob. `p_propagar` por tick: avanza **una casilla por tick**, de forma progresiva. Al apagarse, esa casilla queda como tierra. |
| Fuego + plantas y semillas | También son inflamables; al apagarse quedan en aire. |
| Piedra, tierra, arena, agua | No son inflamables. |
| Duración | Cada casilla de fuego dura `vida_fuego` ticks (aleatorio entre min y max) y luego se apaga. |
| Agua + fuego | Fuego con agua en un vecino se apaga en ese tick. |
| Lo recién encendido | Empieza a propagar hasta el siguiente tick (evita cadenas instantáneas). |

Ciclo posible: pasto → (fuego) → tierra → (agua) → pasto.

## 6. Plantas (E6)

- **Semilla**: cae en línea recta. Si debajo hay pasto, germina con prob. `p_germinar` y su casilla pasa a código 8. Sobre cualquier otro material no germina.
- **Crecimiento**: la planta es una columna que crece hacia arriba una casilla a la vez con prob. `p_crecer`: base (8) → segmento (9) → copa (10). Tres etapas con color distinto, máximo 3 casillas de alto.
- **Se detiene** al llegar a la copa (10) o si la casilla de arriba no está libre.
- **Soporte**: una casilla de planta con aire o agua debajo se desprende (desaparece). Así, si se borra o se come la base, la planta cae.
- **Guardado**: la etapa está en el código, por lo que `exportar()` la conserva sin datos extra.

## 7. Animales (E6)

- **Una sola casilla** (código 11). Todas las reglas actualizan esa casilla.
- **Gravedad**: cae mientras haya aire debajo (cada tick).
- **Caminata**: cada `vel_animal` ticks avanza una casilla. Empieza hacia la **derecha**.
- **Obstáculos**: si el frente es sólido, sube un escalón de 1 casilla si hay espacio; si no puede, da media vuelta. Así patrulla de izquierda a derecha y regresa al topar con un obstáculo o el borde.
- **Agua y fuego**: no avanza si, al dar el paso, terminaría cayendo al agua o al fuego; da media vuelta.
- **Dentro de la matriz**: el borde cuenta como obstáculo.
- **Opcional (+10)**: `comer_plantas` (elimina la casilla de planta que tiene enfrente) y `morir_fuego` (desaparece si toca fuego). Ambos activos por defecto y desactivables.

## 8. Pruebas

Se ejecutan con `python -m unittest -v test_motor`. Para que sean deterministas se usan probabilidades de 1.0 y semilla fija. **Resultado: 27 pruebas, 27 correctas.**

| # | Ámbito | Qué comprueba |
|---|---|---|
| 01 | E4 | La arena cae hasta el piso |
| 02 | E4 | La arena se desliza en diagonal ante un obstáculo |
| 03 | E4 | La arena se hunde en el agua |
| 04 | E4 | El agua se acumula en un recipiente (3 de 3 casillas) |
| 05 | E4 | El agua se desborda al llenarse (6 de agua: 3 dentro, resto fuera) |
| 06 | E4 | Piedra y tierra permanecen fijas |
| 07 | E4/E5 | Tierra con agua → pasto; tierra sin agua no cambia |
| 08 | E5 | El fuego convierte pasto en tierra de forma progresiva |
| 09 | E5 | El agua extingue el fuego |
| 10 | E5 | El fuego dura exactamente `vida_fuego` ticks |
| 11 | E5 | El fuego quema plantas; la piedra no se toca |
| 12 | E5 | Ciclo pasto → tierra → pasto |
| 13 | E6 | La semilla germina solo sobre pasto |
| 14 | E6 | Crece en 3 etapas (8, 9, 10) y se detiene |
| 15 | E6 | Sin espacio arriba, no crece |
| 16 | E6 | `exportar`/`importar` conservan etapas, fuego y dirección del animal |
| 17 | E6 | Un archivo inválido lanza `ValueError` y no altera el mundo |
| 18 | E6 | El animal ocupa una sola casilla en todo momento |
| 19 | E6 | Camina de izquierda a derecha |
| 20 | E6 | Gravedad: cae hasta el piso |
| 21 | E6 | No entra al agua (80 ticks, el agua no cambia) |
| 22 | E6 | No atraviesa sólidos (pared de 3 casillas) |
| 23 | E6 | Sube un escalón de 1 casilla |
| 24 | E6 | Permanece dentro de la matriz (200 ticks) |
| 25 | E6 | Opcional: come plantas (activado y desactivado) |
| 26 | E6 | Opcional: muere al tocar fuego (activado y desactivado) |
| 27 | E6 | Colocar fuera de rango no falla; el pincel se recorta en el borde |

**Rendimiento** (prueba de humo): 100 ticks en una matriz de 100 × 100 con agua y arena tardaron 0,19 s en total (unos 2 ms por tick).

## 9. Limitaciones conocidas

- El agua parcial sobre una superficie puede oscilar de lado a lado (no hay presión ni nivelación).
- Un animal parado sobre agua que aparece debajo de él no se hunde: solo gira.
- Al cargar un mapa, la dirección de un animal sin dato guardado es hacia la derecha.
- Un fuego sin datos auxiliares en el archivo recibe una duración nueva y deja aire al apagarse.
