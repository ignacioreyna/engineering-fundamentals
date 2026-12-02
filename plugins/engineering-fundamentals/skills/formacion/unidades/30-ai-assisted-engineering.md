---
id: 30
titulo: AI-Assisted Software Engineering
modulo: VIII — AI Engineering & AI-Assisted Development
track: core
prerrequisitos: [06, 29]
curada: true
---

# 30 · AI-Assisted Software Engineering

## Por qué importa en la era de la IA

Es la habilidad que multiplica a todas las demás: delegar una implementación a un agente, darle el contexto correcto, y detectar lo que hizo mal. El riesgo no es que la IA escriba código malo; es que escriba código plausible que pasa sus propios tests y que nadie del equipo puede explicar. El ownership no se delega.

## Temas

- Context engineering.
- Specification-driven development.
- Task decomposition.
- AI-assisted debugging.
- AI-assisted code review.
- Verificación de código generado.
- Gestión de contexto y documentación.
- Security y privacidad al utilizar IA.

## Criterio de skip (L3)

Puede delegar una implementación compleja a una IA, detectar sus errores y asumir ownership sobre el resultado.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Acepta el código generado si compila o si los tests que vinieron con él pasan. |
| L1 | Explica por qué hay que verificar el código generado, qué es el contexto de un agente y qué información no hay que compartirle. |
| L2 | Obtiene buenos resultados en tareas acotadas, pero da instrucciones vagas en tareas grandes y revisa el diff por encima. |
| L3 | Escribe una especificación con criterios de aceptación verificables, descompone la tarea en pasos chequeables, detecta sin ayuda tests que verifican la implementación en vez de la spec, y explica cada línea del código que aceptaría mergear. |
| L4 | Diseña el flujo de trabajo con agentes de un equipo (qué se delega, qué contexto persistente se mantiene, dónde hay checkpoints humanos) y lo ajusta según los errores observados. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué información no le pasarías a un asistente de IA, y por qué?
   - *Buscar:* secretos, credenciales, PII o datos de clientes, información confidencial que la política de la empresa excluya; aunque el proveedor tenga buenas prácticas, minimizar.
2. **(L2)** El agente te dice "listo, todos los tests pasan". ¿Qué chequeás antes de creerle?
   - *Buscar:* correr los tests vos, ver si modificó o borró tests, si los tests nuevos verifican la spec o reflejan la implementación, si cubren los casos borde.
3. **(L3)** ¿Qué tiene que tener una especificación para delegar una tarea de varias horas a un agente?
   - *Buscar:* objetivo y por qué, contexto (archivos, convenciones), restricciones (qué no tocar, compatibilidad), criterios de aceptación verificables, pasos con checkpoints, cómo verificar.
4. **(L3)** Un agente lleva 40 minutos dando vueltas con un bug y cada intento rompe otra cosa. ¿Qué hacés?
   - *Buscar:* cortar, volver a un estado conocido, reproducir el bug con un test mínimo, achicar el problema, darle contexto nuevo (a veces una sesión limpia), entender vos la causa antes de seguir delegando.
5. **(L4)** ¿Qué conocimiento de un repo conviene dejar escrito para los agentes (por ejemplo en un `CLAUDE.md`) y qué no?
   - *Buscar:* convenciones, comandos de build/test, gotchas no obvios, decisiones de arquitectura; no lo derivable del código ni detalles efímeros; corto porque se carga siempre.
6. **(L4)** ¿Cómo cambia el code review en un equipo donde la mayoría del código lo genera IA?
   - *Buscar:* el autor sigue siendo responsable, PRs más chicos, revisar primero tests y contratos, foco en diseño y casos borde, checks automáticos más fuertes.

## Ejercicios

### E1 — Diagnosis: retención D7 implementada por un agente

Spec entregada al agente:

> `d7_retention(events)` recibe una lista de `(user_id, timestamp)`. Un usuario está retenido a D7 si tiene al menos un evento en los **días calendario** D+1 a D+7 inclusive, donde D es el día calendario de su primer evento. Devuelve la proporción de usuarios retenidos sobre el total de usuarios.

El agente devolvió esta implementación y estos tests, todos en verde. Escribirlos en el sandbox (`retention.py` y `test_retention.py`) y pedirle a la persona que los lea **antes** de ejecutar nada.

```python
from datetime import datetime, timedelta


def d7_retention(events: list[tuple[str, datetime]]) -> float:
    """Proporción de usuarios retenidos a D7."""
    first_seen: dict[str, datetime] = {}
    for user_id, ts in sorted(events, key=lambda e: e[1]):
        first_seen.setdefault(user_id, ts)
    if not first_seen:
        return 0.0
    retained = set()
    for user_id, ts in events:
        start = first_seen[user_id]
        if start < ts <= start + timedelta(days=7):
            retained.add(user_id)
    return len(retained) / len(first_seen)
```

```python
from datetime import datetime

from retention import d7_retention


def test_retained_user():
    events = [("u1", datetime(2026, 1, 1, 10)), ("u1", datetime(2026, 1, 3, 10))]
    assert d7_retention(events) == 1.0


def test_not_retained_user():
    events = [("u1", datetime(2026, 1, 1, 10)), ("u1", datetime(2026, 1, 10, 10))]
    assert d7_retention(events) == 0.0


def test_mixed_cohort():
    events = [
        ("u1", datetime(2026, 1, 1, 10)),
        ("u1", datetime(2026, 1, 2, 10)),
        ("u2", datetime(2026, 1, 1, 10)),
    ]
    assert d7_retention(events) == 0.5


def test_empty():
    assert d7_retention([]) == 0.0
```

**Pregunta:** ¿la implementación cumple la spec? Si no, dar casos concretos que fallen, escribir los tests que faltaban y corregirla.

#### Clave

- Los 4 tests pasan (`uv run -p 3.12 --with pytest==9.2.0 pytest`; verificado con pytest 9.2.0). La implementación no cumple la spec: compara **timestamps** en vez de **días calendario**.
- Bug 1: un segundo evento el mismo día D a otra hora cuenta como retención. `[("u1", 1/1 09:00), ("u1", 1/1 18:00)]` devuelve 1.0; debería ser 0.0.
- Bug 2: un evento en D+7 posterior a la hora del primer evento queda afuera. `[("u1", 1/1 09:00), ("u1", 1/8 23:00)]` devuelve 0.0; debería ser 1.0.
- Por qué los tests no lo agarran: todos usan la misma hora (10:00) y días alejados de los bordes. Verifican el comportamiento de la implementación, no los bordes de la spec.
- Fix: trabajar con `ts.date()`; `first_day = min(date)` por usuario; retenido si `first_day + 1 día <= ts.date() <= first_day + 7 días`. Tests de bordes: mismo día, D+1, D+7 a última hora, D+8 temprano.
- **L3:** encuentra al menos uno de los dos bugs leyendo, sin ejecutar, y escribe los tests de borde. **L4:** además señala la ambigüedad de la spec: usuarios cuyo primer evento fue hace menos de 7 días entran en el denominador aunque su ventana no cerró (cohorte incompleta), y la zona horaria que define "día calendario" no está especificada.

**Repregunta:** si la spec dijera "al menos un evento entre 24 y 168 horas después del primer evento" (en vez de días calendario), ¿la implementación cumple? → **Esperado:** sigue sin cumplir, pero solo en el borde inferior: `start < ts` cuenta un evento 1 hora después del primero como retención (`[(u1, 1/1 09:00), (u1, 1/1 10:00)]` devuelve 1.0; debería ser 0.0). El borde superior (`<= start + 7 días` = 168 h) pasa a estar bien. Quien solo reconoció "usar `.date()`" no lo ve.

### E2 — Reasoning: pagos por usuario [sin IA]

Pedido al agente: "Listar **todos** los usuarios con su cantidad de pagos con status `ok` (0 si no tienen)". Devolvió:

```sql
select u.user_id, count(p.user_id) as pagos_ok
from users u
left join payments p on p.user_id = u.user_id
where p.status = 'ok' or p.status is null
group by u.user_id;
```

Datos:

```
users:    (1, ana), (2, beto), (3, caro), (4, dani)
payments: (1, ok), (1, failed), (2, failed), (3, ok)
```

**Sin ejecutar ni consultar a una IA:** ¿qué filas devuelve? ¿Cumple el pedido?

#### Clave

- Devuelve `(1, 1), (3, 1), (4, 0)`. **Falta beto (2)**: tiene un pago, pero `failed`; el left join produce una fila con `status = 'failed'`, que no cumple ni `= 'ok'` ni `is null`, y se descarta.
- El filtro sobre la tabla derecha en el `where` convierte en la práctica el left join en otra cosa. Fix: mover la condición al `on`: `left join payments p on p.user_id = u.user_id and p.status = 'ok'` → `(1,1), (2,0), (3,1), (4,0)`.
- **L3:** predice las filas exactas y explica el mecanismo. Pasa del L2 si dice "falta un usuario" pero no identifica cuál ni por qué.

**Repregunta:** con la misma query, si beto tuviera además un pago `ok` y dani tuviera un único pago `failed`, ¿qué devuelve? → **Esperado:** `(1,1), (2,1), (3,1)`: beto aparece porque su fila `ok` sobrevive al `where` (la `failed` se descarta), y ahora **desaparece dani**. El bug afecta exactamente a los usuarios cuyos pagos son todos no-`ok`, no a "los que tienen un failed" (verificado con DuckDB 2.0.1).

### E3 — Implementation: especificar y delegar

Elegir una tarea real o la siguiente: "Convertir un job que recalcula una tabla de eventos deduplicados completa cada día en un proceso incremental". Escribir el brief que le darías a Claude Code, ejecutarlo, y verificar el resultado.

Entregables: el brief, el resultado, y una nota de qué verificaste y cómo.

#### Clave

Un brief de nivel L3 incluye:

- **Objetivo y motivación** (por qué incremental: costo/tiempo) y **qué no debe cambiar** (el contenido de la tabla resultante, el contrato con consumidores).
- **Contexto**: archivos relevantes, convenciones del repo, cómo se corren los tests.
- **Criterio de aceptación verificable**: el resultado incremental, corrido día por día, es idéntico a un full refresh (comparación con `except` en ambos sentidos), incluyendo duplicados y eventos tardíos.
- **Descomposición con checkpoints**: (1) test de equivalencia contra el full refresh sobre datos con duplicados y tardíos, en rojo; (2) implementación; (3) test en verde; (4) idempotencia: correr dos veces el mismo día no cambia nada.
- **Restricciones**: no modificar los tests existentes sin avisar; no tocar otros modelos.
- La verificación la hace la persona: corre la comparación, lee los tests nuevos para confirmar que verifican la spec, y puede explicar la estrategia de incrementalidad (ver unidad 16).
- Señales de L2: brief de una línea, aceptar "los tests pasan" del agente, no tener test de equivalencia.

### E4 — Defense: el PR enorme

Un agente abrió un PR de 1.200 líneas titulado "refactor sin cambio de comportamiento", con todos los checks en verde. Sos responsable de aprobarlo o no. **¿Qué hacés y en qué orden?**

#### Clave

- No se revisa como está: pedir que se divida en cambios chicos, cada uno con un propósito.
- Mirar primero los **tests**: ¿se modificaron o borraron tests existentes? Un refactor sin cambio de comportamiento no debería necesitarlo. Tests nuevos que reflejan la implementación no prueban nada.
- Evidencia de equivalencia: tests de caracterización antes del refactor, comparación de outputs sobre datos reales (antes y después), cobertura de las ramas tocadas.
- Revisar cambios de contratos (firmas públicas, esquemas, configuración) aunque el título diga refactor.
- Ownership: si quien lo aprueba no puede explicar el cambio, no se mergea, independientemente de quién lo escribió.
- **L4:** propone cambiar el proceso para que no vuelva a pasar (límites de tamaño, plantilla de PR con evidencia de verificación, reglas en el contexto persistente del agente).

## Recursos

- Documentación de Claude Code (Anthropic): buenas prácticas, `CLAUDE.md`, subagentes y hooks.
- Anthropic, "Building effective agents" y "Effective context engineering for AI agents" (blog de ingeniería).
- Michael Feathers, *Working Effectively with Legacy Code* (tests de caracterización).
- OWASP, "Top 10 for Large Language Model Applications".

## Vehículos tecnológicos

Claude Code (sesiones, `CLAUDE.md`, skills, subagentes, hooks), git y PRs, pytest u otro framework de tests, CI.
