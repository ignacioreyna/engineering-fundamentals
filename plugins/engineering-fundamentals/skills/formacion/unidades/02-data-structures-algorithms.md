---
id: 2
titulo: Data Structures & Algorithms
modulo: I — Computational Foundations
track: core
prerrequisitos: [1]
curada: true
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

Para cada fragmento, con `n = 10**6` elementos en `a` y en `b`, dar el orden de complejidad y estimar el tiempo suponiendo que una operación simple tarda ~10 ns:

```python
# (A)
pares = 0
for x in a:
    for y in b:
        if x == y:
            pares += 1

# (B)
comunes = [x for x in a if x in b]          # a y b son listas

# (C)
b_ordenada = sorted(b)
comunes = [x for x in a if bisect_contains(b_ordenada, x)]   # búsqueda binaria
```

#### Clave

- (A) O(n²): 10¹² operaciones → ~10⁴ s, unas 2,8 horas.
- (B) También O(n²): `x in b` sobre una lista recorre `b`. Es el caso que más se escapa en code review porque se ve como una línea.
- (C) O(n log n): ordenar + n búsquedas de log₂(10⁶) ≈ 20 pasos → ~2·10⁷ operaciones → ~0,2 s.
- Si se mide en Python las constantes son mayores (una operación de bytecode cuesta más que 10 ns), pero la relación entre los tres se mantiene: A y B son inviables, C termina en segundos. Un `set(b)` lleva (B) a O(n) promedio.
- **L3:** identifica que (B) es cuadrática y estima órdenes de magnitud correctos.
- **L4:** compara (C) con un set (O(n) promedio pero más memoria y peor localidad) y explica cuándo convendría cada uno.

**Repregunta:** alguien "arregla" (B) así: `comunes = [x for x in a if x in set(b)]`. ¿Qué complejidad tiene? → **Esperado:** sigue siendo O(n²): la condición se evalúa por cada `x`, así que `set(b)` se reconstruye n veces (O(n) cada una). Hay que construir el set una vez fuera de la comprensión. Verificado ejecutando: al duplicar n el tiempo crece ~x3-4, con el set afuera crece ~x2.

### E2 — Diagnosis: deduplicación de registros

Esta función tarda varios minutos con 200.000 registros:

```python
def dedup(registros):
    vistos = []
    salida = []
    for r in registros:
        clave = (r["user_id"], r["fecha"])
        if clave not in vistos:
            vistos.append(clave)
            salida.append(r)
    return salida
```

Pedidos: causa, complejidad, fix, y cómo verificarías que el fix no cambia el resultado.

#### Clave

- `clave not in vistos` es O(len(vistos)) sobre una lista → total O(n²).
- Medido: con 5.000, 10.000 y 20.000 registros tarda ~0,16 s, ~0,66 s y ~2,8 s (x4 al duplicar n, la firma de lo cuadrático). Extrapolado a 200.000: ~280 s.
- Fix: `vistos = set()` y `vistos.add(clave)`, manteniendo `salida` como lista para preservar el orden. Con 20.000 registros baja a ~6 ms. Funciona porque la clave es una tupla hasheable; si fuera el dict entero, no.
- Verificación: comparar la salida vieja y la nueva sobre los mismos datos (`assert dedup(r) == dedup_set(r)`) con datos que tengan duplicados.
- **L3:** causa, fix y verificación de equivalencia.
- **L4:** además mide el crecimiento para confirmar la hipótesis en vez de asumirla, y menciona el costo en memoria del set.

**Repregunta:** ahora, por cada `(user_id, fecha)` hay que quedarse con el registro de `ts` más reciente, no con el primero. ¿Cómo cambia la estructura y la complejidad? → **Esperado:** un `dict` clave → registro, reemplazando si `r["ts"]` es mayor: sigue siendo O(n) promedio con una pasada. El set ya no alcanza porque hay que guardar el registro, no solo la clave. Tiene que decidir el orden de salida (el dict conserva el orden de primera aparición de cada clave) y qué hacer con empates de `ts`.

### E3 — Implementation: caché LRU en O(1)

Implementar `LRU(capacidad)` con `get(k)` (devuelve -1 si no está) y `put(k, v)`, ambas en O(1). Se puede usar IA. Debe pasar esta secuencia con capacidad 2:

```
put(1,1); put(2,2); get(1); put(3,3); get(2); put(4,4); get(1); get(3); get(4); put(3,30); put(5,5); get(4); get(3)
```

#### Clave

- Resultados esperados de los `get`, en orden: `1, -1, -1, 3, 4, -1, 30`. Verificado con dos implementaciones.
- Implementación clásica: dict de clave → nodo + lista doblemente enlazada con centinelas. `get` mueve el nodo al frente; `put` inserta al frente y, si se pasa de capacidad, saca el nodo del final. Todas las operaciones de la lista son O(1) porque el dict da acceso directo al nodo.
- Alternativa válida: `collections.OrderedDict` con `move_to_end` y `popitem(last=False)`, siempre que la persona explique que por dentro es lo mismo (dict + lista doblemente enlazada).
- **L3:** pasa la secuencia y explica por qué cada operación es O(1).
- **L4:** discute por qué un dict solo no alcanza (no sabe cuál es el menos usado sin recorrer) y alternativas de política (LFU, TTL).

### E4 — Defense: cuando no entra en memoria

Volviendo a E2: ahora son 500 millones de registros y no entran en memoria. ¿Qué cambia y qué sacrificarías?

#### Clave

Puntos que una buena respuesta cubre:

- Estimación: en Python, un set de tuplas cuesta del orden de 100+ bytes por entrada (medido: ~117 bytes con tuplas `(int, str)` y strings compartidos). 500 millones → más de 50 GB solo en claves.
- Opciones:
  - **Ordenamiento externo** y deduplicar comparando vecinos: O(n log n), dominado por I/O.
  - **Particionar por hash de la clave** en k archivos que entren en memoria y deduplicar cada uno con un set: dos pasadas, es lo que hace un motor distribuido.
  - **Delegarlo a un motor** (`select distinct` o `qualify row_number() ...` en DuckDB o Snowflake), que hace spill a disco.
  - **Bloom filter:** menos memoria, pero con falsos positivos descarta registros únicos. En dedup eso es pérdida de datos, así que solo vale si se acepta.
- **L3:** estima la memoria y propone al menos una opción correcta.
- **L4:** compara opciones por costo de I/O y garantías, y descarta Bloom filter por la razón correcta.

## Recursos

- Thomas H. Cormen et al., *Introduction to Algorithms*.
- Steven Skiena, *The Algorithm Design Manual*.
- Robert Sedgewick y Kevin Wayne, *Algorithms*.
- Documentación de Python: "TimeComplexity" (wiki.python.org).

## Vehículos tecnológicos

Python (`dict`, `set`, `heapq`, `collections`, `bisect`), índices de bases de datos, DAGs de orquestadores (Airflow), DuckDB para medir.
