---
id: 5
titulo: Software Design & Abstraction
modulo: II — Software Engineering
track: core
prerrequisitos: [3]
curada: true
---

# 05 · Software Design & Abstraction

## Por qué importa en la era de la IA

Generar código es barato; mantenerlo no. La IA tiende a dos extremos: duplicar lógica en vez de abstraerla, o crear capas y patrones que nadie pidió. Juzgar el acoplamiento de un diseño y saber cuándo una abstracción se paga es lo que mantiene un codebase modificable cuando cada vez más código lo escribe una máquina.

## Temas

- Cohesión y acoplamiento.
- Separation of concerns.
- Encapsulamiento.
- SOLID, DRY, KISS y YAGNI.
- Composition over inheritance.
- Dependency Injection.
- Design patterns: Strategy, Factory, Adapter, Observer.

## Criterio de skip (L3)

Puede refactorizar un sistema altamente acoplado sin alterar su comportamiento ni introducir abstracciones innecesarias.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Escribe funciones largas que mezclan I/O, reglas de negocio y formato; no ve problema en ello. |
| L1 | Define cohesión, acoplamiento y los principios SOLID con ejemplos de manual. |
| L2 | Separa responsabilidades evidentes y aplica un patrón cuando alguien lo sugiere; a veces abstrae de más. |
| L3 | Refactoriza código acoplado en pasos chicos protegidos por tests, inyecta dependencias para poder testear, y justifica cada abstracción por un cambio concreto que habilita; rechaza abstracciones especulativas. |
| L4 | Evalúa un diseño por los cambios que facilita o dificulta, reconoce cuándo romper DRY es correcto (duplicación accidental vs. conocimiento duplicado) y enseña a otros a balancear simplicidad y extensibilidad. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué significa acoplamiento alto? Dame un ejemplo.
   - *Buscar:* un cambio en un módulo obliga a cambiar otros; ejemplo: una función de negocio que construye su propia conexión a la base.
2. **(L2)** ¿Qué es inyección de dependencias y para qué sirve al testear?
   - *Buscar:* recibir las dependencias desde afuera en vez de crearlas; permite pasar un fake en tests y cambiar implementaciones sin tocar el código.
3. **(L3)** Tenés tres funciones casi idénticas que exportan a CSV, Parquet y JSON. ¿Las unificás? ¿Cómo?
   - *Buscar:* separar lo común (obtener y transformar datos) de lo que varía (serialización) → Strategy o simplemente una función que recibe un writer. Preguntar si van a cambiar juntas o por separado antes de unificar.
4. **(L3)** La IA te propone una jerarquía `BaseExporter → FileExporter → CsvExporter` con una factory y un registry para dos formatos. ¿Qué le respondés?
   - *Buscar:* YAGNI; dos casos no justifican herencia de tres niveles; preferir composición o una función; la abstracción se agrega cuando aparece el tercer caso o la variación real.
5. **(L4)** ¿Cuándo duplicar código es mejor que abstraerlo?
   - *Buscar:* cuando la similitud es accidental y las piezas van a evolucionar por razones distintas; "la abstracción equivocada es más cara que la duplicación" (Sandi Metz).

## Ejercicios

Los ejercicios E1 y E3 usan este módulo (`promos.py`). Escribirlo en el sandbox.

```python
import sqlite3

BANDEJA = []  # simula el servidor de mail


def enviar_email(destino, asunto, cuerpo):
    BANDEJA.append((destino, asunto, cuerpo))


def procesar_promos(db_path):
    conn = sqlite3.connect(db_path)
    filas = conn.execute(
        "select email, nombre, compras_ultimo_mes, es_vip from clientes"
    ).fetchall()
    conn.close()
    enviados = 0
    for email, nombre, compras, es_vip in filas:
        if compras >= 10:
            descuento = 20
        elif compras >= 5:
            descuento = 10
        else:
            descuento = 0
        if es_vip:
            descuento += 5
        if descuento == 0:
            continue
        cuerpo = f"Hola {nombre}, tenés {descuento}% de descuento este mes."
        enviar_email(email, "Tu descuento", cuerpo)
        enviados += 1
    return enviados
```

### E1 — Reasoning: cambios sobre `procesar_promos` [sin IA]

Para cada cambio, ¿qué líneas de `procesar_promos` hay que tocar y qué habría que probar de nuevo?

1. Los clientes pasan a leerse de una API en vez de SQLite.
2. Nueva regla: los clientes con más de 20 compras tienen 30%.
3. El aviso se manda por Slack en vez de email.

Después, proponé los cortes (sin escribir código) que harían que cada cambio toque una sola pieza.

#### Clave

- Los tres cambios tocan la misma función, y probar cualquiera exige una base SQLite real y revisar la bandeja de mails, aunque el cambio sea solo de la regla.
  - (1) Las líneas de `sqlite3.connect` / `execute` / `close`.
  - (2) El bloque `if compras >= 10 ... elif ...`.
  - (3) La llamada a `enviar_email` y quizás el formato del cuerpo.
- Cortes por **motivo de cambio**: acceso a datos (leer clientes), regla de negocio (calcular descuento, función pura), armado del mensaje, notificación (inyectada), y una función que orquesta.
- **L3:** identifica los tres motivos de cambio y propone cortes alineados a ellos.
- **L4:** nota que la regla de negocio como función pura se testea sin base ni mail, y que no hace falta abstraer el acceso a datos si nadie planea cambiarlo (YAGNI).

**Repregunta:** nuevo cambio: los clientes que se dieron de baja de las promos (columna `acepta_promos`) no reciben nada. Con tus cortes, ¿qué piezas se tocan? → **Esperado:** dos: el acceso a datos (leer el campo nuevo) y la decisión de a quién notificar (regla de negocio, pura y testeable). El notificador y el armado del mensaje no cambian. Un cambio puede cruzar dos cortes: lo que se evalúa es que los cortes sigan motivos de cambio y que la regla nueva quede en la parte pura, no en el notificador ni en el SQL a escondidas.

### E2 — Diagnosis: jerarquía de exportadores

```python
class Exportador:
    def exportar(self, filas): raise NotImplementedError
    def exportar_incremental(self, filas, desde): raise NotImplementedError

class ExportadorCSV(Exportador):
    def __init__(self): self.escritas = []
    def exportar(self, filas): self.escritas.extend(filas)
    def exportar_incremental(self, filas, desde):
        self.exportar([f for f in filas if f["fecha"] >= desde])

class ExportadorEmail(Exportador):
    def __init__(self): self.enviados = []
    def exportar(self, filas): self.enviados.append(len(filas))
    def exportar_incremental(self, filas, desde):
        raise NotImplementedError("email no soporta incremental")

def job_nocturno(exportadores, filas, desde):
    for e in exportadores:
        e.exportar_incremental(filas, desde)
```

Funcionaba con dos `ExportadorCSV`. Alguien agregó un `ExportadorEmail` a la lista del medio y el job empezó a fallar. ¿Qué principio se viola, qué efecto secundario dejó la falla y cómo lo rediseñás?

#### Clave

- Viola el principio de sustitución de Liskov: `ExportadorEmail` es un `Exportador` según la jerarquía, pero no se puede usar donde se espera uno. El llamador no puede confiar en el contrato del tipo base.
- Efecto verificado: el job falla en el segundo exportador **después** de que el primero ya escribió. Queda un estado parcial y el tercero no corre.
- Rediseño: separar las capacidades (interfaz segregada). Un `Protocol` `Exportador` con `exportar` y otro `ExportadorIncremental` con `exportar_incremental`; el job nocturno recibe solo `ExportadorIncremental` y el type checker impide pasarle uno de email. O composición: el filtro incremental es una función aparte que se aplica antes de cualquier exportador (`e.exportar(filtrar_desde(filas, desde))`), y la jerarquía desaparece.
- **L3:** nombra la violación, propone una de las dos soluciones y explica cómo previene el error.
- **L4:** señala el estado parcial como problema propio (atomicidad o idempotencia del job) y prefiere la composición porque elimina la necesidad del método en todas las clases.

**Repregunta:** si `ExportadorEmail.exportar_incremental` hiciera `pass` en vez de lanzar la excepción, ¿el job anda? ¿Se sigue violando el principio? → **Esperado:** el job termina y los dos CSV escriben, pero el email no exporta nada sin avisar (verificado ejecutando). Se sigue violando Liskov: la postcondición del contrato (exportar las filas desde `desde`) no se cumple. Es peor que la excepción, porque la falla se vuelve silenciosa.

### E3 — Implementation: refactor protegido por un test de caracterización

Este test captura el comportamiento actual de `promos.py`. Debe pasar sin cambios antes y después del refactor:

```python
import sqlite3
import promos

def test_caracterizacion(tmp_path):
    db = tmp_path / "c.db"
    conn = sqlite3.connect(db)
    conn.execute("create table clientes(email, nombre, compras_ultimo_mes, es_vip)")
    conn.executemany("insert into clientes values (?,?,?,?)", [
        ("a@x.com", "Ana", 12, 0),
        ("b@x.com", "Beto", 5, 1),
        ("c@x.com", "Caro", 2, 0),
        ("d@x.com", "Dani", 0, 1),
    ])
    conn.commit()
    conn.close()
    promos.BANDEJA.clear()
    assert promos.procesar_promos(db) == 3
    assert promos.BANDEJA == [
        ("a@x.com", "Tu descuento", "Hola Ana, tenés 20% de descuento este mes."),
        ("b@x.com", "Tu descuento", "Hola Beto, tenés 15% de descuento este mes."),
        ("d@x.com", "Tu descuento", "Hola Dani, tenés 5% de descuento este mes."),
    ]
```

Refactorizar (IA permitida) para que los tres cambios de E1 toquen una pieza cada uno, y agregar tests unitarios de la regla de descuento que no necesiten base ni mail.

#### Clave

Estructura de referencia (verificada: el test de caracterización y dos tests nuevos pasan):

```python
@dataclass(frozen=True)
class Cliente:
    email: str
    nombre: str
    compras_ultimo_mes: int
    es_vip: bool

def leer_clientes(db_path) -> list[Cliente]: ...           # acceso a datos
def calcular_descuento(cliente: Cliente) -> int: ...        # regla, pura
def armar_mensaje(cliente, descuento) -> tuple[str, str]: ...
def notificar_promos(clientes, notificar) -> int: ...       # orquesta, recibe el notificador

def procesar_promos(db_path, notificar=None) -> int:        # firma original intacta
    return notificar_promos(leer_clientes(db_path), notificar or enviar_email)
```

- La firma pública `procesar_promos(db_path)` se mantiene, por eso el test de caracterización no cambia.
- `calcular_descuento` se testea con `Cliente("a", "A", 9, True) == 15` sin base ni mail.
- El notificador se inyecta como función: Slack es otra función con la misma firma. No hace falta una clase `Notificador` abstracta.
- **L3:** el test de caracterización pasa sin modificarse, cada cambio de E1 toca una sola pieza y la regla tiene tests propios.
- **L4:** hizo el refactor en pasos chicos corriendo el test en cada uno, y no agregó abstracciones que ningún cambio planteado pide (factory, jerarquía de notificadores, repositorio genérico).

### E4 — Defense: justificar cada pieza

Sobre tu resultado de E3 (o sobre esta propuesta generada por IA: `BaseNotifier` abstracto, `EmailNotifier` y `SlackNotifier`, un `NotifierFactory`, un `ClienteRepository` con interfaz `IRepository[T]` y un `DescuentoStrategy` por cada tramo): por cada clase, función o interfaz, ¿qué cambio futuro habilita? ¿Cuáles sacarías?

#### Clave

Puntos que una buena respuesta cubre:

- Cada abstracción se justifica por un cambio concreto. Las que no tienen uno se sacan.
- De la propuesta de la IA:
  - **Notificador como función inyectada:** alcanza para cambiar email por Slack. `BaseNotifier` y la factory no agregan nada con dos implementaciones.
  - **`IRepository[T]` genérico:** especulativo, nadie pidió más entidades. Una función `leer_clientes` basta hasta que aparezca el segundo origen.
  - **Una estrategia por tramo de descuento:** fragmenta una regla de 6 líneas en varias clases y la hace más difícil de leer y de cambiar. La regla en una función pura es más modificable.
- Criterio: "la abstracción equivocada es más cara que la duplicación". Se abstrae cuando aparece la variación real, no antes.
- **L4:** distingue duplicación de conocimiento (la regla de descuento en dos lugares, que sí hay que evitar) de similitud accidental, y explica cómo revertiría una abstracción que resultó innecesaria.

## Recursos

- John Ousterhout, *A Philosophy of Software Design*.
- Martin Fowler, *Refactoring* (2.ª ed.).
- Michael Feathers, *Working Effectively with Legacy Code*.
- Erich Gamma et al., *Design Patterns*.
- Sandi Metz, "The Wrong Abstraction" (sandimetz.com).

## Vehículos tecnológicos

Python (dataclasses, Protocols), Java/Spring (inyección de dependencias), estructura de proyectos dbt (separación staging / intermediate / marts).
