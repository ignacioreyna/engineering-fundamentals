---
id: 3
titulo: Programming Paradigms
modulo: I — Computational Foundations
track: core
prerrequisitos: [1]
curada: true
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

### E1 — Reasoning: salida de un script con diccionarios [sin IA]

¿Qué imprime cada `print`?

```python
def normalizar(registro):
    registro["email"] = registro["email"].lower()
    return registro

original = {"id": 1, "email": "Ana@Mail.com", "tags": ["vip"]}
copia = dict(original)
copia["tags"].append("nuevo")
resultado = normalizar(original)
resultado["id"] = 99
print(original)
print(copia)
print(resultado is original)
```

#### Clave

```
{'id': 99, 'email': 'ana@mail.com', 'tags': ['vip', 'nuevo']}
{'id': 1, 'email': 'Ana@Mail.com', 'tags': ['vip', 'nuevo']}
True
```

- `dict(original)` es una copia **superficial**: `copia` tiene sus propias claves, pero `tags` es la misma lista. Agregar a `copia["tags"]` modifica también `original["tags"]`.
- `normalizar` muta su argumento y devuelve el mismo objeto: `resultado` es `original`, así que `resultado["id"] = 99` cambia `original`.
- `copia` conserva `id` 1 y el email sin normalizar porque esas claves sí se copiaron.
- **L3:** las tres líneas bien, explicando copia superficial y aliasing.
- **L4:** propone la versión sin side effects (`return {**registro, "email": registro["email"].lower()}`) y menciona `copy.deepcopy` o estructuras inmutables como alternativas, con su costo.

**Repregunta:** si `copia["tags"].append("nuevo")` se reemplaza por `copia["tags"] = copia["tags"] + ["nuevo"]`, ¿qué imprime `print(original)`? → **Esperado:** `{'id': 99, 'email': 'ana@mail.com', 'tags': ['vip']}`. `+` crea una lista nueva y la asignación solo cambia a qué apunta `copia["tags"]`; la lista compartida no se muta. El resto no cambia (verificado ejecutando).

### E2 — Diagnosis: clase `Carrito`

```python
class Carrito:
    items = []

    def agregar(self, item):
        self.items.append(item)
        return self

    def total_items(self):
        return len(self.items)

a = Carrito().agregar("pan")
b = Carrito().agregar("leche").agregar("yerba")
print(a.total_items(), b.total_items())
```

Se espera `1 2`. ¿Qué imprime, por qué, y cómo se arregla?

#### Clave

- Imprime `3 3`. `items = []` es un atributo **de clase**: se evalúa una vez y todas las instancias comparten la misma lista. `self.items.append` no crea un atributo de instancia, muta el de la clase.
- Fix: inicializar en `__init__` (`self.items = []`). Verificado: imprime `1 2`.
- Mismo mecanismo que el argumento por defecto mutable (`def f(x, lista=[])`).
- **L3:** causa y fix.
- **L4:** conecta con el argumento por defecto mutable y propone un diseño inmutable (agregar devuelve un carrito nuevo) explicando cuándo conviene.

**Repregunta:** se cambia a `items = ()` (atributo de clase) y `agregar` hace `self.items = self.items + (item,)`. ¿Qué imprime? → **Esperado:** `1 2`. La asignación crea un atributo **de instancia** que oculta al de clase; la tupla de la clase nunca se muta y queda `()`. El problema no era el atributo de clase en sí, sino mutarlo compartido (verificado ejecutando).

### E3 — Implementation: un problema, tres paradigmas

Dada una lista de transacciones `(cliente, monto, fecha)` y una fecha de referencia `ref`, devolver los 3 clientes con mayor monto total en los 30 días anteriores a `ref` (`ref - 30 días <= fecha < ref`). Empates: por nombre de cliente ascendente.

Implementarlo tres veces: imperativo (loop y dict), funcional (sin mutar estructuras: `filter`, `reduce`, `sorted`) y declarativo (SQL en DuckDB). Escribir un test que verifique que las tres dan lo mismo sobre datos generados al azar, incluyendo una transacción justo en el borde de la ventana.

#### Clave

Referencia SQL:

```sql
select cliente
from tx
where fecha >= ? and fecha < ?
group by cliente
order by sum(monto) desc, cliente
limit 3;
```

- Verificado con 300 transacciones aleatorias más dos en los bordes (`ref - 30` incluida, `ref - 31` excluida): las tres versiones devuelven el mismo top 3.
- Trampas que la clave espera ver resueltas: la ventana semiabierta definida igual en las tres versiones, el desempate explícito (sin él, el orden entre empatados depende de cada implementación) y la comparación por test, no a ojo.
- **L3:** tres versiones equivalentes verificadas por un test con casos de borde.
- **L4:** nota que la versión funcional con `reduce` y `{**acc, ...}` copia el dict en cada paso (O(n·k)) y que sumar floats en distinto orden puede dar diferencias mínimas que cambien un empate, y propone `Decimal` o centavos enteros.

### E4 — Defense: cuál llevarías a producción

Sobre E3: ¿cuál de las tres versiones llevarías a producción si los datos fueran 10 MB? ¿Y 10 TB? ¿Y si la regla de negocio cambiara todas las semanas?

#### Clave

Puntos que una buena respuesta cubre:

- **10 MB:** cualquiera sirve. Se elige por legibilidad y por dónde viven los datos; si ya están en una base, SQL evita moverlos.
- **10 TB:** la declarativa. Le dice al motor *qué* calcular y el motor decide *cómo* (paralelismo, pruning, spill). Las versiones en Python sobre una lista en memoria no escalan.
- **Reglas que cambian seguido:** la versión más testeable y legible, con la lógica separada en funciones puras o en un modelo SQL con tests. La funcional facilita testear piezas aisladas.
- Los motores distribuidos (Spark) exigen funciones puras porque las ejecutan en otras máquinas y las reintentan. El paradigma funcional no es una preferencia estética ahí.
- **L4:** argumentos atados a tamaño, ubicación de los datos y frecuencia de cambio, no a gustos.

## Recursos

- Harold Abelson y Gerald Jay Sussman, *Structure and Interpretation of Computer Programs*.
- Peter Van Roy y Seif Haridi, *Concepts, Techniques, and Models of Computer Programming*.
- Miran Lipovača, *Learn You a Haskell for Great Good!* (para experimentar un lenguaje funcional puro).
- Documentación de Python: "Functional Programming HOWTO".

## Vehículos tecnológicos

Python, SQL, Haskell o Scala (para experimentar), PySpark, pandas vs. Polars (eager vs. lazy).
