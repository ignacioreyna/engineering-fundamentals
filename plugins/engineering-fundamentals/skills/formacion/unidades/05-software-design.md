---
id: 5
titulo: Software Design & Abstraction
modulo: II — Software Engineering
track: core
prerrequisitos: [3]
curada: false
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

### E1 — Reasoning: el efecto de un cambio [sin IA]

Mostrar un módulo con una función de 80 líneas que lee de una base, aplica reglas de descuento y arma un email. Plantear tres cambios ("cambiar de base", "nueva regla", "enviar por Slack en vez de email") y pedir qué partes se tocan con cada uno.

*Qué buscar:* que vea que los tres cambios tocan la misma función; que proponga los cortes por motivo de cambio.

### E2 — Diagnosis: herencia que no cierra

Mostrar una jerarquía donde una subclase sobrescribe un método para lanzar `NotImplementedError` (viola Liskov). Pedir el problema y un rediseño con composición.

*Qué buscar:* identificar la violación de sustitución; composición o interfaces más chicas.

### E3 — Implementation: refactor protegido

Dar el módulo de E1 en el sandbox, con un test de caracterización que capture su comportamiento actual. Pedir refactorizarlo (con IA permitida) para separar acceso a datos, reglas y notificación, sin que el test cambie de resultado.

*Qué buscar:* pasos chicos con el test en verde; dependencias inyectadas; ninguna abstracción que no habilite uno de los tres cambios planteados.

### E4 — Defense: justificar cada pieza

Sobre el resultado de E3: por cada clase, función o interfaz nueva, ¿qué cambio futuro habilita? ¿Cuál sacarías?

*Qué buscar:* cada abstracción atada a un motivo de cambio concreto; disposición a eliminar las que no lo tienen.

## Recursos

- John Ousterhout, *A Philosophy of Software Design*.
- Martin Fowler, *Refactoring* (2.ª ed.).
- Michael Feathers, *Working Effectively with Legacy Code*.
- Erich Gamma et al., *Design Patterns*.
- Sandi Metz, "The Wrong Abstraction" (sandimetz.com).

## Vehículos tecnológicos

Python (dataclasses, Protocols), Java/Spring (inyección de dependencias), estructura de proyectos dbt (separación staging / intermediate / marts).
