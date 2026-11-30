---
id: 33
titulo: System Design & Architectural Patterns
modulo: IX — Architecture & Engineering Judgment
track: data-platform
prerrequisitos: [05, 18, 32]
curada: false
---

# 33 · System Design & Architectural Patterns

## Por qué importa en la era de la IA

Una IA puede proponer una arquitectura de microservicios completa en un minuto, y sonar convincente. Lo que aporta el ingeniero es elegir la arquitectura según el problema, el equipo y la etapa, y no según la moda. Las decisiones de arquitectura son las más caras de revertir, y son las que menos se pueden delegar sin criterio propio.

## Temas

- Monoliths y modular monoliths.
- Microservices.
- Hexagonal architecture.
- Domain-driven design.
- Bounded contexts.
- Evolutionary architecture.
- Build vs. buy.
- Architecture Decision Records.

## Criterio de skip (L3)

Puede proponer distintas arquitecturas para un problema y justificar una elección sin recurrir a preferencias tecnológicas.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Elige arquitectura por familiaridad o por moda ("microservicios porque escala"). |
| L1 | Explica monolito, monolito modular, microservicios, arquitectura hexagonal y bounded context. |
| L2 | Propone una arquitectura razonable pero no compara alternativas ni explicita qué atributos de calidad prioriza. |
| L3 | Propone al menos dos alternativas, las compara contra atributos de calidad concretos (escala, consistencia, operabilidad, tamaño del equipo) y documenta la elección en un ADR con consecuencias. |
| L4 | Diseña para la evolución: identifica qué decisiones son reversibles, cuándo conviene comprar vs. construir, y cómo migrar de forma incremental sin big bang. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué es un monolito modular y en qué se diferencia de microservicios?
   - *Buscar:* módulos con fronteras claras en un solo deployable; microservicios separan deploy, datos y runtime, con costo de red y operación.
2. **(L2)** ¿Qué problema resuelve la arquitectura hexagonal?
   - *Buscar:* aislar el dominio de la infraestructura mediante puertos y adaptadores; permite cambiar base de datos o proveedor y testear el dominio sin infraestructura.
3. **(L3)** Un equipo de 4 personas arranca un producto nuevo y propone 8 microservicios. ¿Qué opinás?
   - *Buscar:* costo operativo y de coordinación desproporcionado, fronteras de dominio aún desconocidas, monolito modular con fronteras claras y extraer servicios cuando haya razón (escala, equipo, ciclo de deploy).
4. **(L3)** ¿Qué tiene que tener un ADR para ser útil dentro de dos años?
   - *Buscar:* contexto, decisión, alternativas consideradas, consecuencias (incluidas las negativas), estado; el porqué, no solo el qué.
5. **(L4)** ¿Construir o comprar una herramienta de orquestación de pipelines? ¿Cómo decidís?
   - *Buscar:* si es diferencial para el negocio, costo total (desarrollo, operación, oportunidad), lock-in, madurez del equipo, salida si se equivoca.

## Ejercicios

### E1 — Reasoning: fronteras de dominio

Un sistema de billetera digital tiene: usuarios, cuentas, transferencias, promociones, notificaciones y reportes regulatorios. Proponer bounded contexts, qué datos son dueños de cada uno y qué comunicación síncrona o asíncrona hay entre ellos.

**Qué buscar:** fronteras por lenguaje y consistencia (transferencias requieren consistencia fuerte; notificaciones y reportes pueden ser eventuales), dueños claros de datos, evitar una base compartida entre contextos.

### E2 — Diagnosis: el monolito distribuido

Una arquitectura tiene 6 servicios que comparten la misma base de datos, y cualquier cambio de esquema requiere desplegar los 6 juntos. Diagnosticar el problema y proponer un camino de mejora incremental.

**Qué buscar:** acoplamiento por datos (monolito distribuido), costos de ambos mundos; dueños de tablas, APIs o eventos entre servicios, o consolidar en un monolito modular si no hay razón para separar.

### E3 — Implementation: un ADR real

Elegir una decisión de arquitectura reciente (propia o del equipo) y escribir el ADR: contexto, alternativas (al menos dos), criterios, decisión y consecuencias. Usar una IA para generar la mejor objeción posible a la decisión y responderla.

**Qué buscar:** alternativas reales (no hombres de paja), consecuencias negativas explícitas, respuesta razonada a la objeción.

### E4 — Defense: migrar sin big bang

Hay un job monolítico de 3.000 líneas que procesa todos los datos de la empresa una vez por día y tarda 6 horas. Diseñar cómo migrarlo a algo mantenible sin un corte grande, y defender el orden de los pasos.

**Qué buscar:** strangler fig, extraer por dominio o por etapa, correr en paralelo y comparar outputs, puntos de rollback, priorizar por valor/riesgo.

## Recursos

- Mark Richards, Neal Ford, *Fundamentals of Software Architecture*.
- Sam Newman, *Building Microservices* y *Monolith to Microservices*.
- Eric Evans, *Domain-Driven Design*; Vaughn Vernon, *Domain-Driven Design Distilled*.
- Neal Ford, Rebecca Parsons, Patrick Kua, *Building Evolutionary Architectures*.
- Michael Nygard, "Documenting Architecture Decisions" (post original sobre ADRs).

## Vehículos tecnológicos

Diagramas C4, ADRs en el repo, RFCs, herramientas de orquestación (Airflow, Step Functions), plataformas de mensajería (Kafka, SQS/SNS) como mecanismos de integración entre contextos.
