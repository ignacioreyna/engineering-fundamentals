---
id: 2
titulo: Data Structures & Algorithms
modulo: I — Computational Foundations
track: core
prerrequisitos: [1]
curada: false
---

# 02 · Data Structures & Algorithms

## Por qué importa en la era de la IA

El código generado suele funcionar con los datos de prueba y degradarse con los de producción: una búsqueda lineal dentro de un loop, una lista donde hacía falta un set. Detectar eso exige leer el código pensando en complejidad. Además, casi todo lo que viene después (índices, joins, particionamiento, embeddings) son estructuras de datos con otro nombre.

## Temas

- Arrays, linked lists, stacks y queues.
- Hash maps, sets, trees y graphs.
- Búsqueda y ordenamiento.
- Complejidad temporal y espacial.
- Big O y trade-offs entre memoria y cómputo.

## Criterio de skip (L3)

Puede elegir una estructura de datos adecuada y justificar su elección en términos de complejidad.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Usa listas para todo; no puede estimar cómo crece el tiempo de un programa con el tamaño de la entrada. |
| L1 | Describe las estructuras básicas y la notación Big O; sabe que un hash map busca en O(1) promedio. |
| L2 | Elige la estructura correcta en casos típicos (set para pertenencia, dict para lookup) cuando se le plantea; calcula la complejidad de un loop simple. |
| L3 | Lee un código ajeno, identifica el término dominante de su complejidad (incluidas operaciones ocultas como `in` sobre una lista dentro de un loop) y lo reescribe con la estructura adecuada, justificando memoria vs. tiempo. |
| L4 | Razona sobre el caso promedio vs. peor caso, constantes y localidad de memoria; sabe cuándo un O(n log n) le gana a un O(n) en la práctica; conecta estructuras con sistemas reales (B-tree en índices, heap en top-k, grafos en DAGs de orquestación). |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué complejidad tiene buscar un elemento en una lista, en un set y en una lista ordenada?
   - *Buscar:* O(n), O(1) promedio, O(log n) con búsqueda binaria.
2. **(L2)** ¿Cuál es la complejidad de este código y cómo lo mejorás? `for x in a: if x in b: out.append(x)` con `a` y `b` listas de n elementos.
   - *Buscar:* O(n·m) por el `in` sobre lista; convertir `b` a set → O(n + m) a costa de memoria O(m).
3. **(L3)** Necesitás los 10 productos más vendidos de un stream de 100 millones de ventas sin guardar todo en memoria. ¿Qué estructura usás y qué complejidad tiene?
   - *Buscar:* contar por producto en un dict (memoria O(productos distintos)) y luego un heap de tamaño 10: O(n + p log 10). Si los productos distintos tampoco entran en memoria: count-min sketch o heavy hitters aproximados (L4).
4. **(L3)** Las tareas de un pipeline tienen dependencias. ¿Cómo modelás el problema y cómo detectás un ciclo?
   - *Buscar:* grafo dirigido; orden topológico (Kahn o DFS); ciclo = no se pueden procesar todos los nodos con Kahn, o back-edge en DFS.
5. **(L4)** ¿Por qué las bases de datos usan B-trees y no árboles binarios balanceados para los índices?
   - *Buscar:* alto factor de ramificación → menos niveles → menos lecturas de disco/página; localidad. Conexión con la unidad 14.
6. **(L4)** Ordenar 1 TB de datos con 16 GB de RAM: ¿cómo?
   - *Buscar:* external merge sort: ordenar runs que entran en memoria, escribirlos y hacer un k-way merge con heap. Mencionar costo de I/O como dominante.

## Ejercicios

### E1 — Reasoning: estimar antes de medir [sin IA]

Dar 3 fragmentos cortos (loop anidado, `in` sobre lista dentro de un loop, sort + búsqueda binaria). Pedir el orden de complejidad de cada uno y estimar cuánto tardaría cada uno con n = 10⁶ si una operación simple tarda ~10 ns. Después, medir en el sandbox.

*Qué buscar:* identificar el término dominante, órdenes de magnitud razonables (O(n²) con n = 10⁶ son ~10¹² operaciones: horas, no segundos).

### E2 — Diagnosis: dedup lento

Mostrar una función que deduplica registros manteniendo el orden con `if r not in vistos: vistos.append(r)` y que tarda minutos con 200.000 registros. Pedir la causa y el fix.

*Qué buscar:* `in` sobre lista es O(n) → total O(n²); usar un set de claves (y que los registros sean hashables, ej. tuplas) manteniendo la lista para el orden.

### E3 — Implementation: LRU cache

Implementar una caché LRU con `get` y `put` en O(1). Se puede usar IA, pero la Defense pide explicar por qué cada operación es O(1).

*Qué buscar:* hash map + lista doblemente enlazada (o `OrderedDict` con `move_to_end`, explicando qué hace por dentro).

### E4 — Defense: memoria vs. tiempo

Sobre E2 o E3: si los registros son 500 millones y no entran en memoria, ¿qué cambia? ¿Qué sacrificarías?

*Qué buscar:* ordenar externamente y deduplicar vecinos, particionar por hash de la clave, estructuras probabilísticas (Bloom filter) aceptando falsos positivos; explicitar el trade-off.

## Recursos

- Thomas H. Cormen et al., *Introduction to Algorithms*.
- Steven Skiena, *The Algorithm Design Manual*.
- Robert Sedgewick y Kevin Wayne, *Algorithms*.
- Documentación de Python: "TimeComplexity" (wiki.python.org).

## Vehículos tecnológicos

Python (`dict`, `set`, `heapq`, `collections`, `bisect`), índices de bases de datos, DAGs de orquestadores (Airflow), DuckDB para medir.
