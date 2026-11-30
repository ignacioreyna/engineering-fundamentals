---
id: 4
titulo: Type Systems & Language Semantics
modulo: I — Computational Foundations
track: core
prerrequisitos: [3]
curada: false
---

# 04 · Type Systems & Language Semantics

## Por qué importa en la era de la IA

Los tipos son una forma barata de verificación: un type checker revisa todo el código generado sin que lo leas línea por línea. Y la semántica del lenguaje (qué se copia, qué se comparte, qué pasa con un `None`) es justamente donde el código generado se equivoca de manera sutil.

## Temas

- Tipado estático y dinámico.
- Type inference.
- Generics y polymorphism.
- Nullability y manejo de errores.
- Compilación e interpretación.
- Value semantics y reference semantics.

## Criterio de skip (L3)

Comprende cómo las características de un lenguaje afectan la corrección y el comportamiento de un programa.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Encuentra los errores de tipo recién en runtime y no sabe por qué ocurrieron. |
| L1 | Explica estático vs. dinámico, compilado vs. interpretado, y qué es `null`/`None`. |
| L2 | Escribe type hints básicos y corre un type checker; maneja errores con try/except copiando patrones. |
| L3 | Usa tipos para hacer imposibles estados inválidos (Optional explícito, enums, uniones); predice bugs de aliasing y de igualdad; elige entre excepciones y valores de error con criterio; lee errores de un type checker y los resuelve sin `Any`. |
| L4 | Compara sistemas de tipos (nominal vs. estructural, variance en generics, tipos algebraicos) y explica su impacto en la evolución de un codebase; diseña interfaces genéricas. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué diferencia hay entre tipado estático y dinámico? ¿Python con type hints es estático?
   - *Buscar:* chequeo en compilación vs. ejecución; los hints de Python no se aplican en runtime, los verifica una herramienta externa (mypy, pyright).
2. **(L2)** ¿Qué devuelve `0.1 + 0.2 == 0.3` en Python y por qué importa en un sistema de pagos?
   - *Buscar:* `False` por la representación binaria de punto flotante; usar `Decimal` o enteros en centavos.
3. **(L3)** Una función devuelve `dict | None`. El llamador hace `resultado["id"]`. ¿Qué detecta un type checker y cómo lo modelás mejor?
   - *Buscar:* posible `None`; narrowing con `if resultado is None`; alternativas: lanzar excepción, tipo resultado explícito, `TypedDict`/dataclass en lugar de dict.
4. **(L3)** En SQL, ¿qué devuelve `WHERE col <> 'x'` para las filas donde `col` es NULL? ¿Y `NOT IN (subquery)` si la subquery devuelve un NULL?
   - *Buscar:* lógica de tres valores: las filas NULL no aparecen; `NOT IN` con un NULL en la lista devuelve vacío. Fix: `IS DISTINCT FROM`, `NOT EXISTS`.
5. **(L4)** ¿Cuándo preferís excepciones y cuándo un tipo `Result`/valor de error explícito?
   - *Buscar:* excepciones para errores excepcionales no recuperables localmente; valores explícitos cuando el error es parte del flujo normal y el llamador debe manejarlo; trade-off de visibilidad en la firma.

## Ejercicios

### E1 — Reasoning: semántica de valores y referencias [sin IA]

Dar código Python con `a = [[0] * 3] * 3; a[0][0] = 1`, una tupla que contiene una lista modificada, y comparaciones `==` vs. `is`. Pedir el resultado de cada línea.

*Qué buscar:* las tres filas comparten la misma lista; una tupla inmutable puede contener objetos mutables; igualdad vs. identidad.

### E2 — Diagnosis: NULL en SQL

Mostrar una query que cuenta "usuarios que no compraron en el canal X" con `NOT IN (select user_id from compras where canal = 'X')` y devuelve 0 porque hay `user_id` NULL. Pedir causa y fix.

*Qué buscar:* lógica de tres valores; `NOT EXISTS` o filtrar NULL en la subquery.

### E3 — Implementation: tipos que impiden estados inválidos

Modelar el estado de un pedido (creado, pagado con fecha y monto, cancelado con motivo) en Python de forma que un type checker (pyright o mypy) rechace un pedido "pagado sin monto". Se puede usar IA; correr el type checker en el sandbox.

*Qué buscar:* dataclasses por estado + unión, o enum + campos obligatorios por variante; que el type checker detecte el caso inválido de verdad.

### E4 — Defense: tipar o no tipar

Un equipo con un repo grande en Python sin hints pregunta si vale la pena adoptarlos. ¿Qué responderías y cómo lo introducirías?

*Qué buscar:* gradual typing, empezar por bordes (APIs, modelos de datos), modo estricto por módulo, CI; costo vs. beneficio; los tipos como documentación verificable para humanos e IA.

## Recursos

- Benjamin C. Pierce, *Types and Programming Languages* (referencia avanzada).
- Luciano Ramalho, *Fluent Python*.
- Documentación de mypy y de pyright; PEP 484 (type hints).
- Documentación de PostgreSQL sobre comparación con NULL.

## Vehículos tecnológicos

Python con mypy/pyright, TypeScript, Rust o Haskell (para contrastar), SQL (NULL y tipos), Pydantic.
