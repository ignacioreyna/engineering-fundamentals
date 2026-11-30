---
id: 3
titulo: Programming Paradigms
modulo: I — Computational Foundations
track: core
prerrequisitos: [1]
curada: false
---

# 03 · Programming Paradigms

## Por qué importa en la era de la IA

La IA escribe en el estilo que le pidas, o en el estilo promedio del lenguaje si no le pedís nada. Elegir el paradigma adecuado (una transformación pura en lugar de un objeto con estado, una consulta declarativa en lugar de un loop) es una decisión de diseño que el modelo no toma por vos. Además, los paradigmas son la puerta a herramientas centrales en datos: SQL es declarativo y Spark es funcional.

## Temas

- Programación imperativa.
- Programación funcional.
- Programación orientada a objetos.
- Programación declarativa.
- Mutabilidad, estado y side effects.
- Composición de funciones y higher-order functions.

## Criterio de skip (L3)

Puede resolver un mismo problema utilizando distintos paradigmas y explicar las ventajas y limitaciones de cada uno.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Escribe todo en un único estilo sin saber que hay alternativas; no identifica un side effect. |
| L1 | Nombra los paradigmas y da un ejemplo de cada uno; define función pura. |
| L2 | Usa `map`/`filter`/comprensiones y clases correctamente; necesita ayuda para detectar estado compartido problemático. |
| L3 | Reescribe una solución imperativa como funcional o declarativa (y viceversa) manteniendo el comportamiento; identifica side effects y mutaciones que causan bugs; explica qué gana y qué pierde en cada versión. |
| L4 | Elige el paradigma según el problema (transformaciones de datos → funcional/declarativo; entidades con ciclo de vida → objetos) y explica por qué los motores distribuidos exigen funciones puras y datos inmutables. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué es una función pura? Dame un ejemplo de una que no lo es.
   - *Buscar:* mismo input → mismo output, sin side effects; ejemplos: lee la hora, escribe a disco, modifica un argumento.
2. **(L2)** ¿Qué imprime este código y por qué? `def agregar(x, lista=[]): lista.append(x); return lista` llamado dos veces con `agregar(1)` y `agregar(2)`.
   - *Buscar:* `[1]` y luego `[1, 2]`: el default mutable se evalúa una vez al definir la función.
3. **(L3)** Mostrá cómo calcular el total de ventas por cliente de forma imperativa, funcional y declarativa (SQL). ¿Cuál preferís y por qué?
   - *Buscar:* loop con dict acumulador; `reduce`/`groupby`; `GROUP BY`. La declarativa delega el *cómo* al motor (que puede paralelizar u optimizar); la imperativa da control fino.
4. **(L3)** ¿Por qué Spark exige que las funciones que pasás a `map` no dependan de variables mutables del driver?
   - *Buscar:* se serializan y ejecutan en otros procesos/máquinas; la mutación no se propaga y los reintentos re-ejecutan la función, así que tiene que ser determinística y sin side effects.
5. **(L4)** ¿Cuándo un diseño orientado a objetos es mejor que uno funcional, y cuándo es peor?
   - *Buscar:* objetos para encapsular invariantes de entidades con estado y comportamiento; funcional para pipelines de transformación, concurrencia y testeo. Mencionar que se combinan (core funcional, borde imperativo).

## Ejercicios

### E1 — Reasoning: predecir mutaciones [sin IA]

Dar un fragmento con aliasing (dos variables que apuntan a la misma lista o dict, una función que modifica su argumento) y pedir el estado final de cada variable.

*Qué buscar:* distinguir referencia de copia; copia superficial vs. profunda.

### E2 — Diagnosis: estado compartido

Mostrar una clase con un atributo de clase mutable (`items = []` a nivel de clase) usado como si fuera de instancia, con dos instancias que "se pisan". Pedir causa y fix.

*Qué buscar:* atributo de clase compartido entre instancias; inicializar en `__init__`.

### E3 — Implementation: tres versiones

Resolver "a partir de una lista de transacciones, devolver los 3 clientes con mayor monto en el último mes" en estilo imperativo, funcional (sin mutación) y SQL (DuckDB). Verificar que las tres dan lo mismo.

*Qué buscar:* equivalencia verificada con un test, no a ojo; la versión funcional sin mutar estructuras.

### E4 — Defense: elegir

Sobre E3: ¿cuál llevarías a producción si los datos fueran 10 MB? ¿Y 10 TB? ¿Y si la lógica cambiara todas las semanas?

*Qué buscar:* tamaño → motor declarativo que paraleliza; cambios frecuentes → la versión más legible y testeable; argumentos, no gustos.

## Recursos

- Harold Abelson y Gerald Jay Sussman, *Structure and Interpretation of Computer Programs*.
- Peter Van Roy y Seif Haridi, *Concepts, Techniques, and Models of Computer Programming*.
- Miran Lipovača, *Learn You a Haskell for Great Good!* (para experimentar un lenguaje funcional puro).
- Documentación de Python: "Functional Programming HOWTO".

## Vehículos tecnológicos

Python, SQL, Haskell o Scala (para experimentar), PySpark, pandas vs. Polars (eager vs. lazy).
