---
id: 1
titulo: Problem Solving & Computational Thinking
modulo: I — Computational Foundations
track: core
prerrequisitos: []
curada: false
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

### E1 — Reasoning: trazar un algoritmo [sin IA]

Dar a la persona un algoritmo de pocas líneas en pseudocódigo (ej. búsqueda binaria con `lo <= hi` y `mid = (lo + hi) // 2`) y una entrada concreta. Pedir: los valores de `lo`, `hi`, `mid` en cada iteración, el resultado, y el invariante que lo hace correcto.

*Qué buscar:* traza correcta; invariante "si el elemento está, está en `[lo, hi]`"; ver qué pasa si se cambia `lo = mid + 1` por `lo = mid` (ciclo infinito).

### E2 — Diagnosis: off-by-one

Mostrar una función de ventana deslizante (ej. "suma de cada ventana de k elementos") con un error de borde en el rango del `for`. Pedir encontrar el input mínimo que la rompe y el fix.

*Qué buscar:* que pruebe con `k = len(lista)` y `k = 1`; que razone sobre el rango y no que pruebe al azar.

### E3 — Implementation: de ambiguo a especificado

Problema: "detectar sesiones de usuario a partir de un log de eventos `(user_id, timestamp)`". La persona debe primero escribir la especificación (qué es una sesión, parámetros, pre/postcondiciones, 5 casos de prueba con resultado esperado) y recién después implementarla, con IA si quiere.

*Qué buscar:* definición explícita (gap de inactividad de N minutos), qué pasa con eventos desordenados o del mismo timestamp, casos de prueba escritos antes del código. La implementación importa menos que la especificación.

### E4 — Defense: iterativo vs. recursivo

Sobre su solución de E3 o del aplanado recursivo: ¿cuándo cambiarías recursión por iteración? ¿Qué pasa con 100.000 niveles o 10 millones de eventos?

*Qué buscar:* límites de pila, memoria, legibilidad; la recursión expresa la estructura del problema y la iteración controla los recursos.

## Recursos

- George Pólya, *How to Solve It*.
- Jon Bentley, *Programming Pearls*.
- Harold Abelson y Gerald Jay Sussman, *Structure and Interpretation of Computer Programs*.
- Steven Skiena, *The Algorithm Design Manual*.

## Vehículos tecnológicos

Python, pseudocódigo, SQL (como lenguaje para expresar especificaciones sobre conjuntos).
