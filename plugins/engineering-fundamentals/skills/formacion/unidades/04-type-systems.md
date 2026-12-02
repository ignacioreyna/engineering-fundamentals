---
id: 4
titulo: Type Systems & Language Semantics
modulo: I — Computational Foundations
track: core
prerrequisitos: [3]
curada: true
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

¿Qué imprime cada línea?

```python
a = [[0] * 3] * 3
a[0][0] = 1
print(a)

t = ([1, 2], "x")
t[0].append(3)
print(t)
try:
    t[0] += [4]
except TypeError as e:
    print("TypeError")
print(t)

x = [1, 2]; y = [1, 2]
print(x == y, x is y)
print(0.1 + 0.2 == 0.3)
print(round(2.5), round(3.5))
```

#### Clave

```
[[1, 0, 0], [1, 0, 0], [1, 0, 0]]
([1, 2, 3], 'x')
TypeError
([1, 2, 3, 4], 'x')
True False
False
2 4
```

- `[[0] * 3] * 3` repite **la misma** lista interna tres veces.
- Una tupla es inmutable pero puede contener objetos mutables: `append` funciona.
- `t[0] += [4]` primero extiende la lista (in place) y después intenta reasignar `t[0]`, lo que falla. Resultado: lanza `TypeError` **y** la lista quedó modificada.
- `==` compara valor, `is` identidad.
- `0.1 + 0.2` no es exactamente `0.3` en punto flotante binario.
- `round` usa redondeo bancario (al par más cercano): `round(2.5)` es 2.
- **L3:** acierta todas salvo, como mucho, el caso `+=` sobre la tupla, y explica cada una.
- **L4:** explica el `+=` (mutación + reasignación) y por qué en dinero se usa `Decimal` o enteros.

**Repregunta:** con `t = ([1, 2], "x")`, ¿qué pasa con `t[1] += "y"` y cómo queda `t`? → **Esperado:** lanza `TypeError` y `t` queda `([1, 2], 'x')` sin cambios: un `str` es inmutable, así que `+=` crea un string nuevo y lo único que intenta es la reasignación, que falla. Con la lista el `+=` mutaba antes de fallar (verificado ejecutando).

### E2 — Diagnosis: usuarios sin compras en un canal

Tablas:

```sql
create table usuarios(user_id int, pais varchar);
insert into usuarios values (1,'AR'), (2,'AR'), (3,NULL), (4,'UY');
create table compras(user_id int, canal varchar);
insert into compras values (1,'X'), (2,'Y'), (NULL,'X');
```

Queries:

```sql
-- usuarios que no compraron en el canal X
select count(*) from usuarios
where user_id not in (select user_id from compras where canal = 'X');

-- usuarios que no son de Argentina
select count(*) from usuarios where pais <> 'AR';
```

Pedidos: qué devuelve cada una, qué debería devolver, por qué, y cómo se arreglan.

#### Clave

Verificado en DuckDB 2.0.1:

- La primera devuelve **0** y debería devolver **3** (usuarios 2, 3, 4). La subquery contiene un `NULL`: `user_id NOT IN (1, NULL)` se evalúa como `user_id <> 1 AND user_id <> NULL`, y `user_id <> NULL` es `NULL` (desconocido). La condición nunca es verdadera.
- Fix: `NOT EXISTS (select 1 from compras c where c.canal = 'X' and c.user_id = u.user_id)` → 3. O filtrar `user_id is not null` en la subquery → 3.
- La segunda devuelve **1** (solo UY) y probablemente debería devolver **2**: el usuario con `pais` NULL no cumple `<> 'AR'` porque la comparación con NULL es desconocida. Fix si NULL cuenta como "no AR": `pais is distinct from 'AR'` → 2.
- **L3:** explica la lógica de tres valores y arregla ambas.
- **L4:** nota que la segunda es una decisión de negocio (¿un usuario sin país es "no argentino"?) y no solo un bug técnico, y prefiere `NOT EXISTS` como patrón por defecto.

**Repregunta:** ahora `compras` no tiene NULL (solo `(1,'X'), (2,'Y')`), pero `usuarios` tiene una fila con `user_id` NULL (`(NULL,'BR')` en lugar de `(3,NULL)`). ¿Qué cuentan el `NOT IN` y el `NOT EXISTS`? → **Esperado:** `NOT IN` da 2 (usuarios 2 y 4): `NULL NOT IN (1)` es desconocido y la fila se descarta. `NOT EXISTS` da 3: la correlación `c.user_id = u.user_id` no encuentra nada para el NULL, así que "no existe" es verdadero. No son equivalentes cuando la columna externa admite NULL (verificado en DuckDB 2.0.1).

### E3 — Implementation: tipos que impiden estados inválidos

Un pedido puede estar creado, pagado (con fecha de pago y monto) o cancelado (con motivo). Modelarlo en Python de forma que **mypy --strict** rechace:

1. construir un pedido pagado sin monto;
2. leer el monto de un pedido sin saber si está pagado;
3. una función que maneja los estados y se olvida de uno.

Comparar contra el modelo "naive": una sola dataclass con `estado: str` y los campos opcionales.

#### Clave

Modelo de referencia (Python 3.11+ por `typing.assert_never`; verificado con mypy 2.4.1 en modo `--strict`):

```python
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import assert_never

@dataclass(frozen=True)
class Creado:
    id: int

@dataclass(frozen=True)
class Pagado:
    id: int
    fecha_pago: date
    monto: Decimal

@dataclass(frozen=True)
class Cancelado:
    id: int
    motivo: str

Pedido = Creado | Pagado | Cancelado

def descripcion(p: Pedido) -> str:
    match p:
        case Creado():
            return f"pedido {p.id} creado"
        case Pagado():
            return f"pedido {p.id} pagado: {p.monto}"
        case Cancelado():
            return f"pedido {p.id} cancelado: {p.motivo}"
        case _:
            assert_never(p)
```

- (1) `Pagado(id=1, fecha_pago=...)` → `Missing positional argument "monto"`.
- (2) `p.monto` con `p: Pedido` → `Item "Creado" ... has no attribute "monto"`. Obliga a hacer narrowing.
- (3) Si falta el `case Cancelado()`, `assert_never(p)` falla: `incompatible type "Cancelado"; expected "Never"`.
- En el modelo naive, `Pedido(id=1, estado="pagado")` sin monto **no** da error; mypy solo se queja después, al sumar montos que pueden ser `None`. El estado inválido es representable.
- **L3:** los tres casos rechazados por el type checker, comprobado corriéndolo.
- **L4:** explica por qué esto es "make illegal states unrepresentable", cuándo el costo de tipos más ricos no se paga, y cómo validar en runtime en los bordes (Pydantic) porque los hints no se aplican al ejecutar.

### E4 — Defense: tipar o no tipar

Un equipo con un repositorio grande en Python sin type hints pregunta si vale la pena adoptarlos. ¿Qué respondés y cómo lo introducirías?

#### Clave

Puntos que una buena respuesta cubre:

- **Adopción gradual:** empezar por los bordes (APIs, modelos de datos, funciones compartidas), no por todo el repo.
- **Strict por módulo:** la configuración de mypy o pyright admite niveles distintos por módulo, con CI que impida retroceder.
- **Beneficio:** errores detectados antes, refactors más seguros, documentación verificable. Con código generado por IA, el type checker revisa todo lo que nadie lee línea por línea.
- **Costo:** tiempo de anotación, falsos positivos con librerías sin tipos, tentación de `Any` y `# type: ignore` que vacían el beneficio.
- **Límite:** los hints no validan en runtime; los datos externos se validan igual (Pydantic u otro validador).
- **L4:** propone una métrica (porcentaje de módulos en strict, errores encontrados por el checker) para decidir si seguir.

## Recursos

- Benjamin C. Pierce, *Types and Programming Languages* (referencia avanzada).
- Luciano Ramalho, *Fluent Python*.
- Documentación de mypy y de pyright; PEP 484 (type hints).
- Documentación de PostgreSQL sobre comparación con NULL.

## Vehículos tecnológicos

Python con mypy/pyright, TypeScript, Rust o Haskell (para contrastar), SQL (NULL y tipos), Pydantic.
