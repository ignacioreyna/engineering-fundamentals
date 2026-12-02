---
id: 6
titulo: Software Correctness & Testing
modulo: II — Software Engineering
track: core
prerrequisitos: [5]
curada: true
---

# 06 · Software Correctness & Testing

## Por qué importa en la era de la IA

Cuando la IA escribe el código y también los tests, ambos pueden compartir el mismo malentendido: los tests confirman lo que el código hace, no lo que debería hacer. Saber diseñar tests que fallen ante una implementación incorrecta es lo que permite delegar la implementación sin delegar la responsabilidad.

## Temas

- Unit, integration y end-to-end testing.
- Mocks, stubs y fixtures.
- Property-based testing.
- Edge cases.
- Contract testing.
- Determinismo y reproducibilidad.
- Regression testing.

## Criterio de skip (L3)

Puede diseñar una estrategia de testing que detecte errores en una implementación aparentemente correcta, incluso si fue generada por IA.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Prueba el código ejecutándolo a mano; no escribe tests o no distingue un test de un script. |
| L1 | Explica la diferencia entre unit, integration y e2e, y qué es un mock. |
| L2 | Escribe tests unitarios con ejemplos del caso feliz; usa mocks copiando un patrón existente. Con ayuda, agrega edge cases. |
| L3 | Encuentra sin pistas inputs que rompen una implementación cuyos tests pasan; escribe tests que fallen ante el bug; identifica cuándo un mock hace que el test no pruebe nada; formula propiedades para property-based testing. |
| L4 | Diseña la estrategia de testing de un sistema (qué nivel testea qué, dónde poner contract tests, cuánto e2e), justifica el costo de cada capa y explica por qué coverage alto no implica corrección (mutation testing, oráculos independientes). |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué diferencia hay entre un stub y un mock? ¿Y entre un test unitario y uno de integración?
   - *Buscar:* stub devuelve respuestas fijas; mock además verifica interacciones. Unitario aísla una unidad; integración prueba la colaboración real entre componentes (DB, red, otro módulo).
2. **(L2)** Tenés una función `parse_amount(s: str) -> Decimal` que convierte "1.234,56" a `Decimal("1234.56")`. Listá los casos que testearías.
   - *Buscar:* vacío, solo enteros, negativos, separadores invertidos, espacios, símbolos de moneda, muchos decimales, input inválido (qué debe pasar: error explícito). Que piense en el contrato antes que en la implementación.
3. **(L3)** La IA generó una función y 30 tests que pasan con 100% de coverage. ¿Qué tendría que pasar para que la función igual esté mal?
   - *Buscar:* coverage mide líneas ejecutadas, no aserciones correctas; tests derivados de la implementación (oráculo contaminado); faltan clases de input; aserciones débiles (`is not None`). Propone: ejemplos desde la especificación, propiedades, mutation testing.
4. **(L3)** Un test usa `@patch("requests.get")` y pasa, pero en producción la función falla con timeout. ¿Qué no está probando ese test?
   - *Buscar:* el mock reemplaza justo el comportamiento riesgoso (red, timeouts, errores, formato real de la respuesta). Proponer un test de integración contra un fake server o contrato, y tests del manejo de errores con el mock devolviendo excepciones.
5. **(L4)** Dos equipos: uno publica una API, otro la consume. Cada uno tiene tests verdes y aun así se rompe en integración. ¿Qué estrategia proponés?
   - *Buscar:* contract testing (consumer-driven, ej. Pact) o esquema versionado validado en CI de ambos lados; e2e caros y frágiles como complemento mínimo, no como solución.
6. **(L4)** Un test falla 1 de cada 50 corridas en CI. ¿Cómo lo abordás y qué no harías?
   - *Buscar:* no agregar retries ciegos ni borrarlo; buscar fuentes de no determinismo (tiempo, orden, concurrencia, estado compartido entre tests, red, semillas aleatorias); reproducir con la misma semilla/orden; cuarentena explícita con dueño.

## Ejercicios

### E1 — Diagnosis: unión de intervalos [sin IA]

Escribir en el sandbox `intervals.py` y `test_intervals.py`:

```python
# intervals.py
def merge_intervals(intervals):
    """Une intervalos cerrados [a, b] que se solapan."""
    if not intervals:
        return []
    merged = [list(intervals[0])]
    for start, end in intervals[1:]:
        last = merged[-1]
        if start <= last[1]:
            last[1] = end
        else:
            merged.append([start, end])
    return merged
```

```python
# test_intervals.py
from intervals import merge_intervals

def test_vacio():
    assert merge_intervals([]) == []

def test_sin_solape():
    assert merge_intervals([[1, 2], [4, 5]]) == [[1, 2], [4, 5]]

def test_solape():
    assert merge_intervals([[1, 3], [2, 6], [8, 10]]) == [[1, 6], [8, 10]]
```

Los tres tests pasan. **Sin ejecutar nada:** encontrá al menos dos inputs para los que la función devuelve un resultado incorrecto, decí qué devuelve y qué debería devolver, y escribí los tests que lo demuestran.

#### Clave

Dos bugs independientes:

- **Contención:** `last[1] = end` debería ser `max(last[1], end)`. `merge_intervals([[1, 10], [2, 3]])` devuelve `[[1, 3]]`; lo correcto es `[[1, 10]]`.
- **Input desordenado:** no ordena. `merge_intervals([[5, 6], [1, 2]])` devuelve `[[5, 2]]` (un intervalo inválido); lo correcto es `[[1, 2], [5, 6]]`. Otro caso: `[[5, 6], [8, 9], [1, 2]]` devuelve `[[5, 6], [8, 2]]`.

Fix: `for start, end in sorted(intervals)` y `max(...)`. Verificado: con el fix, los tests originales y los de propiedades (E2) pasan.

**L3:** encuentra ambos bugs sin pistas y los convierte en tests que fallan. Encontrar uno solo es L2. Nota para el evaluador: el docstring no dice si el input viene ordenado; si la persona pregunta por el contrato antes de responder, es buena señal (L3-L4).

**Repregunta:** si el contrato dijera que los intervalos son semiabiertos `[a, b)`, ¿qué debería devolver `merge_intervals([[1, 2], [2, 3]])` y qué devuelve hoy? → **Esperado:** hoy devuelve `[[1, 3]]` (verificado ejecutando), correcto para cerrados porque comparten el punto 2. Con semiabiertos `[1, 2)` y `[2, 3)` no se solapan: si el contrato es "unir los que se solapan", la condición pasa a `start < last[1]` y deben quedar separados. Si el contrato es "unir los contiguos", se unen igual: el borde lo define el contrato, no el código.

### E2 — Implementation: property-based testing

Con `uv run -p 3.12 --with pytest==9.2.0 --with hypothesis==6.170.27 pytest`, escribir tests de propiedades para `merge_intervals` de E1 que **no** dependan de conocer los bugs: tienen que encontrarlos solos. Se puede usar IA.

Pregunta de Defense: ¿qué propiedades elegiste y cuál encontró cada bug?

#### Clave

Propiedades de referencia (verificadas contra la implementación de E1):

```python
from hypothesis import given, strategies as st
from intervals import merge_intervals

intervalo = st.tuples(st.integers(0, 50), st.integers(0, 50)).map(lambda t: [min(t), max(t)])
listas = st.lists(intervalo, max_size=8)

def cubre(intervals, x):
    return any(a <= x <= b for a, b in intervals)

@given(listas)
def test_ordenado_y_disjunto(xs):
    out = merge_intervals(xs)
    assert all(a <= b for a, b in out)
    for (a1, b1), (a2, b2) in zip(out, out[1:]):
        assert b1 < a2

@given(listas)
def test_misma_union(xs):
    out = merge_intervals(xs)
    for x in range(0, 51):
        assert cubre(xs, x) == cubre(out, x)

@given(listas)
def test_idempotente(xs):
    once = merge_intervals(xs)
    assert merge_intervals(once) == once
```

- `test_misma_union` (la salida cubre exactamente los mismos puntos que la entrada) encuentra el bug de contención; Hypothesis lo reduce a algo como `[[0, 1], [0, 0]]`.
- `test_ordenado_y_disjunto` encuentra el de input desordenado **solo si chequea que cada intervalo sea válido** (`a <= b`). Sin esa línea pasa: el bug produce intervalos invertidos como `[8, 2]` que no violan el orden entre intervalos.
- `test_idempotente` pasa con el código roto: una propiedad válida pero débil.

**L3:** al menos la propiedad de unión (o equivalente: oráculo contra una implementación ingenua por puntos). **L4:** explica por qué la idempotencia es débil y qué propiedad es más fuerte.

**Repregunta:** si tu propiedad de orden no chequea `a <= b` en cada intervalo, ¿encuentra el bug del input desordenado? ¿Por qué? → **Esperado:** no: el bug produce intervalos invertidos como `[8, 2]`, que no violan el orden *entre* intervalos (`b1 < a2`). Hace falta la validez de cada intervalo o la propiedad de unión.

### E3 — Reasoning: test de expiración con `patch`

```python
# billing.py
from time import time

def is_expired(created_at: float, ttl: float) -> bool:
    return time() - created_at > ttl
```

```python
# test_billing.py
from unittest.mock import patch
import billing

@patch("time.time", return_value=1000.0)
def test_not_expired(_):
    assert billing.is_expired(created_at=990.0, ttl=60) is False

@patch("time.time", return_value=1000.0)
def test_expired(_):
    assert billing.is_expired(created_at=900.0, ttl=60) is True
```

**Antes de ejecutar:** ¿qué tests pasan y cuáles fallan? ¿Por qué? ¿Cómo lo corregís?

#### Clave

- `test_not_expired` **falla**; `test_expired` **pasa, pero por la razón equivocada**.
- `from time import time` copia la referencia a la función dentro de `billing` al importar. `patch("time.time")` reemplaza el atributo del módulo `time`, pero `billing.time` sigue apuntando a la función original. `is_expired` usa la hora real (~1.7e9), así que siempre está vencido.
- Fix: patchear donde se usa, `@patch("billing.time", return_value=1000.0)` (verificado: ambos pasan). Mejor aún para diseño: inyectar el reloj (`now: Callable[[], float] = time`) y evitar el patch.
- **L3:** predice ambos resultados y explica la causa (dónde se busca el nombre). Lo central es notar que el test verde no probaba nada. **L4:** propone inyección de dependencias y explica por qué es más robusto que patchear.

**Repregunta:** si `billing.py` hiciera `import time` y usara `time.time() - created_at`, con los mismos tests (`@patch("time.time")`), ¿qué pasa? → **Esperado:** ambos pasan, y por la razón correcta: `time.time` se busca en el módulo `time` en cada llamada, así que ve el patch. La regla es patchear donde se busca el nombre, no donde se define (verificado con pytest 9.2.0).

### E4 — Defense: ¿confiás en estos tests?

La IA generó `calcular_comision(monto, plan, fecha)` con reglas por plan, topes y redondeo, y 40 tests unitarios que pasan con 98% de coverage. Los tests se generaron en la misma sesión, a partir del código.

**Preguntas:** ¿qué tan confiable es esa suite? ¿Qué harías antes de mergear, en orden de prioridad? ¿Cómo sabrías si los tests son capaces de detectar un error?

#### Clave

Puntos que debería cubrir una respuesta L3-L4:

- **Oráculo contaminado:** tests derivados del código confirman lo que el código hace. Hay que obtener ejemplos esperados de una fuente independiente (especificación, negocio, casos históricos reales con resultado conocido).
- **Coverage ≠ corrección:** 98% de líneas ejecutadas no dice nada de la calidad de las aserciones.
- **Mutation testing** (ej. `mutmut` para Python): introducir cambios pequeños en el código (`>` por `>=`, alterar el redondeo) y ver si algún test falla. Mutantes que sobreviven = huecos de la suite. Es la respuesta directa a "¿cómo sabría si detectan un error?".
- **Bordes del dominio:** exactamente en el tope, montos cero o negativos, redondeo (half-up vs. banker's), cambios de plan en la fecha límite, zonas horarias.
- **Propiedades:** la comisión nunca supera el tope; es monótona en el monto dentro de un plan; no es negativa.
- **L4:** prioriza (oráculo independiente y bordes primero, mutation testing para medir la suite) y dice qué **no** haría (pedirle a la misma IA "más tests" sin cambiar la fuente de verdad).

## Recursos

- Kent Beck, *Test-Driven Development: By Example*.
- Vladimir Khorikov, *Unit Testing: Principles, Practices, and Patterns*.
- Gerard Meszaros, *xUnit Test Patterns*.
- Documentación de Hypothesis (hypothesis.readthedocs.io) y de `unittest.mock` ("Where to patch").
- Martin Fowler, "Mocks Aren't Stubs" (martinfowler.com).
- Documentación de Pact (contract testing).

## Vehículos tecnológicos

pytest, Hypothesis, `unittest.mock`, mutmut, Pact, Testcontainers, dbt tests y contratos de modelos, Great Expectations.
