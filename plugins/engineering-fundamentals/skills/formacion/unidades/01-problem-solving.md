---
id: 1
titulo: Problem Solving & Computational Thinking
modulo: I — Computational Foundations
track: core
prerrequisitos: []
curada: true
---

# 01 · Problem Solving & Computational Thinking

## Por qué importa en la era de la IA

La IA resuelve muy bien problemas bien planteados. El cuello de botella pasa a ser plantearlos: descomponer algo ambiguo en partes resolubles y saber qué condiciones tiene que cumplir la solución para poder verificarla. Quien no puede escribir el algoritmo en pseudocódigo tampoco puede juzgar si el código generado lo implementa.

## Temas

- Descomposición de problemas.
- Abstracción y reconocimiento de patrones.
- Algoritmos, pseudocódigo y control de flujo.
- Recursividad e iteración.
- Precondiciones, postcondiciones e invariantes.

## Criterio de skip (L3)

Puede transformar un problema ambiguo en un algoritmo verificable sin depender de una implementación existente.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Ante un problema nuevo, empieza a escribir código o a pedirle código a la IA sin poder describir los pasos. |
| L1 | Explica qué es un algoritmo, una precondición y un invariante con un ejemplo de libro. |
| L2 | Escribe pseudocódigo para un problema bien definido; necesita ayuda para descomponer uno ambiguo o para identificar casos borde. |
| L3 | Ante un problema ambiguo, hace las preguntas que lo acotan, lo descompone, escribe un algoritmo con pre/postcondiciones explícitas y puede argumentar por qué termina y por qué es correcto (invariante de ciclo). |
| L4 | Reconoce que un problema nuevo es una instancia de uno conocido (búsqueda, grafo, intervalos, scheduling), compara enfoques y enseña a otros a descomponer. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué es un invariante de ciclo? Dame uno para la búsqueda del máximo en una lista.
   - *Buscar:* propiedad que vale antes y después de cada iteración; "`max_actual` es el máximo de los elementos vistos hasta ahora".
2. **(L2)** Escribí en pseudocódigo cómo detectarías si una lista de reservas `(inicio, fin)` tiene algún solapamiento.
   - *Buscar:* ordenar por inicio y comparar vecinos; o el enfoque cuadrático explicando el costo. Que defina qué significa "solaparse" en los bordes.
3. **(L3)** "Necesito saber qué clientes están inactivos." Antes de escribir nada, ¿qué preguntas hacés y cómo lo convertís en un algoritmo verificable?
   - *Buscar:* definir inactivo (sin qué evento, en qué ventana, respecto de qué fecha), qué es un cliente (alta, baja), qué hacer con los clientes nuevos; postcondición explícita ("devuelve los clientes con alta anterior a X y sin transacciones en [X-90d, X]"); casos de prueba que surgen de la definición.
4. **(L3)** Escribí una función recursiva que aplane una lista anidada arbitraria. ¿Cuál es el caso base? ¿Por qué termina?
   - *Buscar:* caso base = elemento no-lista; termina porque cada llamada recibe una estructura estrictamente menos profunda. Bonus: el límite de recursión de Python con anidamientos profundos, y la versión iterativa con pila.
5. **(L4)** Te piden asignar 200 tareas a 10 personas balanceando la carga. ¿A qué problema conocido se parece y qué enfoques comparás?
   - *Buscar:* bin packing / scheduling en máquinas paralelas (NP-hard en general); heurística greedy (asignar la tarea más grande a la persona menos cargada, LPT) vs. óptimo exacto; cuándo alcanza "suficientemente bueno".

## Ejercicios

### E1 — Reasoning: trazar una búsqueda binaria [sin IA]

```python
def busqueda(xs, objetivo):
    lo, hi = 0, len(xs) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if xs[mid] == objetivo:
            return mid
        if xs[mid] < objetivo:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1
```

Con `xs = [3, 8, 15, 21, 34, 42, 57]` y `objetivo = 40`:

1. Escribí `lo`, `hi`, `mid` y `xs[mid]` en cada iteración, y el resultado.
2. ¿Cuál es el invariante que hace correcto al algoritmo?
3. Si se cambia `lo = mid + 1` por `lo = mid`, ¿qué pasa con esta misma entrada?

#### Clave

1. Traza:

   | Iteración | lo | hi | mid | xs[mid] | Acción |
   |-----------|----|----|-----|---------|--------|
   | 1 | 0 | 6 | 3 | 21 | 21 < 40 → lo = 4 |
   | 2 | 4 | 6 | 5 | 42 | 42 > 40 → hi = 4 |
   | 3 | 4 | 4 | 4 | 34 | 34 < 40 → lo = 5 |

   Con lo = 5 > hi = 4 sale del loop y devuelve -1.
2. Invariante: "si `objetivo` está en `xs`, está en `xs[lo..hi]`". Vale al inicio (todo el rango) y cada rama lo preserva porque `xs` está ordenada. Termina porque `hi - lo` decrece estrictamente en cada iteración.
3. Ciclo infinito: en la iteración 4 queda `lo = hi = 4`, `mid = 4`, 34 < 40, `lo = mid = 4`, y el estado no cambia nunca más. Con `lo = mid` el rango deja de achicarse cuando `hi - lo <= 1`.

- **L3:** traza correcta, invariante enunciado y el ciclo infinito explicado por "el rango no decrece".
- **L4:** además argumenta terminación en general (función de variante `hi - lo`) y nota que la versión rota también cuelga buscando cualquier valor mayor al último `xs[mid]` cuando el rango queda de uno o dos elementos.

**Repregunta:** con el código original salvo `hi = mid - 1` cambiado por `hi = mid`, ¿qué pasa buscando 40? ¿Y buscando 100? → **Esperado:** con 40 cuelga: llega a `lo = hi = 5`, `xs[5] = 42 > 40`, `hi = mid = 5` y el estado no cambia. Con 100 devuelve -1, porque siempre toma la rama `lo = mid + 1`, que sí achica el rango. La rama que no excluye `mid` rompe la terminación solo cuando se ejecuta con `lo == hi` (verificado ejecutando).

### E2 — Diagnosis: suma móvil de ventas

El reporte de ventas con suma móvil de 7 días nunca muestra el último día. La función:

```python
def sumas_ventana(xs, k):
    res = []
    for i in range(len(xs) - k):
        res.append(sum(xs[i:i + k]))
    return res
```

Pedidos: (a) el input más chico que demuestra el bug, (b) la causa, (c) el fix, (d) las precondiciones que debería declarar la función.

#### Clave

- (a) `sumas_ventana([5], 1)` devuelve `[]` y debería devolver `[5]`. También `sumas_ventana([1, 2, 3, 4], 2)` devuelve `[3, 5]` en vez de `[3, 5, 7]`.
- (b) Hay `len(xs) - k + 1` ventanas; el `range` genera una menos. La última ventana empieza en `len(xs) - k`, que `range` excluye.
- (c) `range(len(xs) - k + 1)`.
- (d) `1 <= k <= len(xs)`. Sin esa precondición, con el fix y `k = 0` devuelve `[0, 0, 0]` para una lista de 2 elementos, que no tiene sentido; con `k > len(xs)` devuelve `[]`.
- **L3:** encuentra el input mínimo razonando sobre la cantidad de ventanas (no probando al azar) y declara la precondición.
- **L4:** además señala que `sum(xs[i:i+k])` es O(n·k) y propone la suma acumulada O(n) (sumar el que entra y restar el que sale).

**Repregunta:** `xs` trae una venta por día, pero los días sin ventas no aparecen en la lista. Con el fix, ¿cada valor sigue siendo "la suma de los últimos 7 días"? → **Esperado:** no: la ventana es de 7 *posiciones*, no de 7 días de calendario; con huecos abarca más de 7 días. Hay que completar las fechas faltantes con 0 o ventanear por rango de fechas (en SQL, `RANGE` sobre la fecha en vez de `ROWS`).

### E3 — Implementation: de "sesiones" a especificación

Problema: "a partir de un log de eventos `(user_id, timestamp)`, calcular las sesiones de cada usuario". Antes de escribir código:

1. Escribí la especificación: qué es una sesión, parámetros, precondiciones y postcondición (qué devuelve).
2. Escribí al menos 5 casos de prueba con su resultado esperado.

Recién después implementala (con IA si querés) y hacé pasar los casos.

#### Clave

Especificación de referencia (otras son válidas si son explícitas):

- Una sesión es una secuencia de eventos del mismo usuario donde la distancia entre eventos consecutivos es **menor o igual** a un `gap` (parámetro, default 30 minutos).
- Entrada: eventos en cualquier orden, posiblemente con timestamps repetidos. Salida: lista de `(user_id, inicio, fin)` ordenada.
- Los usuarios no se mezclan; eventos con el mismo timestamp caen en la misma sesión.

Casos (gap = 30 min), verificados con la implementación de referencia:

| Caso | Entrada | Sesiones esperadas |
|------|---------|--------------------|
| Vacío | `[]` | `[]` |
| Un evento | `a 10:00` | `a 10:00-10:00` |
| Borde exacto | `a 10:00, a 10:30` | `a 10:00-10:30` (una sesión, por el `<=`) |
| Borde + 1 | `a 10:00, a 10:31` | dos sesiones |
| Desordenado | `a 10:20, a 10:00, a 11:00` | `a 10:00-10:20`, `a 11:00-11:00` |
| Mismo ts | `a 10:00, a 10:00` | `a 10:00-10:00` |
| Dos usuarios intercalados | `a 10:00, b 10:10, a 10:45` | `a 10:00-10:00`, `a 10:45-10:45`, `b 10:10-10:10` |

Implementación de referencia: ordenar por `(user_id, ts)`, recorrer guardando la sesión abierta por usuario y cerrarla cuando `ts - ultimo > gap`.

- **L3:** la especificación decide explícitamente el borde (`<` vs `<=`), el desorden y la separación por usuario, y los casos se escribieron antes del código.
- **L4:** además discute qué pasa con un usuario cuya sesión cruza la medianoche o el límite de una corrida incremental (conexión con la unidad 16).

### E4 — Defense: recursión o iteración

```python
def aplanar(x):
    if not isinstance(x, list):
        return [x]
    out = []
    for e in x:
        out.extend(aplanar(e))
    return out
```

Preguntas: ¿cuál es el caso base y por qué termina? ¿Qué pasa con una lista anidada 100.000 niveles? ¿Cuándo cambiarías a iteración y cómo?

#### Clave

Puntos que una buena respuesta cubre:

- Caso base: un elemento que no es lista. Termina porque cada llamada recibe una estructura estrictamente menos profunda.
- Con 100.000 niveles falla con `RecursionError` (en CPython el límite por defecto es 1000, consultable con `sys.getrecursionlimit()`). Subir el límite es frágil: puede reventar la pila del proceso.
- Versión iterativa con pila explícita de iteradores: maneja 100.000 niveles sin problema y preserva el orden. Verificado: devuelve los 100.000 elementos en orden.
- La recursión expresa mejor la estructura del problema; la iteración da control sobre los recursos. Se cambia cuando la profundidad depende de datos externos y no está acotada.
- **L4:** menciona que Python no optimiza la recursión de cola y que la misma tensión aparece en SQL con CTEs recursivas (límites de profundidad).

## Recursos

- George Pólya, *How to Solve It*.
- Jon Bentley, *Programming Pearls*.
- Harold Abelson y Gerald Jay Sussman, *Structure and Interpretation of Computer Programs*.
- Steven Skiena, *The Algorithm Design Manual*.

## Vehículos tecnológicos

Python, pseudocódigo, SQL (como lenguaje para expresar especificaciones sobre conjuntos).
