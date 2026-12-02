---
id: 33
titulo: System Design & Architectural Patterns
modulo: IX — Architecture & Engineering Judgment
track: data-platform
prerrequisitos: [05, 18, 32]
curada: true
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
| L3 | Propone al menos dos alternativas, las compara contra atributos de calidad concretos (escala, consistencia, operabilidad, tamaño del equipo) y justifica la elección con sus consecuencias, incluidas las negativas (lo que iría en un ADR). |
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

Un sistema de billetera digital tiene: usuarios, cuentas (con saldo), transferencias entre cuentas, promociones (descuentos y reintegros en pagos), notificaciones (push y email) y reportes regulatorios. Lo construye un equipo de 6 personas.

**Pregunta:** proponer bounded contexts, qué datos es dueño cada uno, qué comunicación hay entre ellos (síncrona o asíncrona, y por qué) y si arrancarías con un servicio por contexto.

#### Clave

Descomposición de referencia (otras son válidas si respetan los criterios):

| Contexto | Dueño de | Consistencia que necesita |
|----------|----------|---------------------------|
| Identidad / Usuarios | datos personales, autenticación, estado KYC | fuerte sobre sus datos |
| Cuentas y movimientos (ledger) | saldos y asientos | fuerte: un movimiento debita y acredita atómicamente |
| Transferencias | la orden de transferencia y su estado | se apoya en el ledger para la atomicidad |
| Promociones | reglas, elegibilidad, presupuesto de cada promoción | eventual respecto del pago; fuerte sobre su presupuesto |
| Notificaciones | plantillas, preferencias, historial de envío | eventual |
| Reportes regulatorios | sus propias copias derivadas | eventual, pero completo y auditable |

Puntos que una buena respuesta tiene que cubrir:

1. **Transferencia y saldo** van juntos o con el ledger como única fuente de verdad del saldo; una transferencia que actualiza saldos en dos servicios distintos sin transacción es el error clásico.
2. **Promociones no escribe saldos:** emite un reintegro que el ledger registra como un movimiento más.
3. **Notificaciones y reportes son asíncronos** (consumen eventos como "transferencia completada"). Si notificaciones cae, una transferencia no debe fallar.
4. **Sin base compartida entre contextos:** cada uno es dueño de sus tablas; los demás leen por API o eventos.
5. **Lenguaje:** "cuenta" significa cosas distintas en Identidad (cuenta de usuario) y en el ledger (cuenta contable); por eso son contextos distintos.
6. **Con 6 personas, no 6 servicios:** un monolito modular con estas fronteras como módulos, y extraer un servicio cuando haya una razón (escala, cadencia de deploy, equipo dedicado).

- **L3:** cubre 1-4.
- **L4:** además usa el lenguaje para justificar fronteras (5) y separa fronteras lógicas de unidades de deploy (6).

**Repregunta:** si cada promoción tuviera un presupuesto con tope estricto (no se puede gastar ni un peso de más) y cada pago con promoción tuviera que reservar presupuesto, ¿cambia la comunicación entre pagos y Promociones? → **Esperado:** sí: la reserva pasa al camino crítico del pago y necesita consistencia fuerte sobre el presupuesto, así que es síncrona (o una reserva previa), idempotente y con liberación si el pago falla (compensación). Si Promociones está caído, el pago sigue sin promoción en vez de fallar. El reintegro en sí sigue siendo un movimiento del ledger, asíncrono respecto de la reserva.

### E2 — Diagnosis: arquitectura de la billetera en seis servicios [sin IA]

Descripción de una arquitectura existente:

> El sistema tiene seis servicios: Usuarios, Cuentas, Transferencias, Promociones, Notificaciones y Reportes. Todos se conectan a la misma base Postgres. Para ejecutar una transferencia, Transferencias llama por HTTP a Cuentas para debitar el origen, después a Cuentas otra vez para acreditar el destino, y después a Notificaciones para avisar a ambos usuarios; si cualquiera de las llamadas falla, devuelve error al usuario. Promociones aplica los reintegros con un `UPDATE` directo sobre la tabla `accounts.balance`. Reportes corre sus queries de fin de mes directamente contra las tablas de producción de todos los servicios. Los seis servicios usan la librería interna `common-models`, que define las clases de dominio de todos; cualquier cambio en ella requiere desplegar los seis. El equipo es de 5 personas.

**Pregunta:** encontrar todos los problemas, explicar la consecuencia de cada uno y proponer un camino de mejora incremental.

#### Clave

Problemas plantados:

1. **Base compartida:** monolito distribuido. Los cambios de esquema coordinan a todos y no hay dueño claro de cada tabla.
2. **Transferencia sin atomicidad:** débito y crédito en dos llamadas separadas. Si el crédito falla después del débito, se pierde plata (o queda inconsistente) y no hay compensación.
3. **Reintentos peligrosos:** si el cliente reintenta tras un error, puede debitar dos veces; las operaciones no son idempotentes.
4. **Notificación en el camino crítico:** si Notificaciones está caído, la transferencia devuelve error aunque el dinero ya se movió. El usuario ve un error sobre una operación que sí ocurrió.
5. **Promociones escribe el saldo de otro contexto:** saltea las reglas del ledger y no deja asiento auditable.
6. **Reportes sobre producción:** queries pesadas de fin de mes compiten con el tráfico transaccional; además acoplan a Reportes al esquema interno de todos.
7. **`common-models` compartida:** acoplamiento de deploy. Seis servicios que se despliegan juntos no tienen ninguna de las ventajas de los microservicios.
8. **Seis servicios para cinco personas:** costo operativo sin beneficio.

Camino incremental esperado: primero lo que pierde plata (2-4): mover débito y crédito a una sola transacción del ledger con clave de idempotencia; sacar Notificaciones del camino crítico (evento después del commit, por ejemplo con outbox). Después, Promociones emite reintegros como movimientos del ledger. Reportes pasa a leer una réplica o el warehouse. Por último, decidir si consolidar en un monolito modular (lo más probable con 5 personas) o separar datos por servicio; eliminar `common-models` como modelo compartido.

- **L3:** encuentra al menos 6, incluidos 2, 4 y 5, y ordena la mejora empezando por la integridad del dinero.
- **L4:** además propone consolidar en vez de "arreglar los microservicios" y justifica el orden por riesgo.

**Repregunta:** si Transferencias hiciera una sola llamada `POST /transfer` a Cuentas, que debita y acredita dentro de una transacción de Postgres, ¿qué problemas de la lista siguen? → **Esperado:** se resuelve la atomicidad (2), pero no la idempotencia (3): si la respuesta se pierde por un timeout, el cliente reintenta y la transferencia se ejecuta dos veces; hace falta una clave de idempotencia persistida en la misma transacción. Siguen también la notificación en el camino crítico (4) y todo el resto (5-8). Quien cree que "una transacción" resuelve los reintentos confunde atomicidad con idempotencia.

### E3 — Implementation: un ADR con alternativas reales

Contexto: el cálculo de comisiones que se cobran a los comercios hoy vive en tres lugares: un modelo SQL en el warehouse (para reportes), el servicio de pagos (para cobrar) y una planilla de Finanzas (para conciliar). Los tres dan números distintos en un 2% de los casos. Hay que decidir dónde vive la lógica.

Escribir un ADR (contexto, alternativas, criterios, decisión, consecuencias) considerando al menos tres alternativas. Después, usar una IA para generar la mejor objeción posible a la decisión y responderla en el ADR.

#### Clave

Alternativas que deberían aparecer:

1. **El servicio de pagos es la fuente de verdad:** calcula y persiste la comisión de cada transacción; el warehouse y Finanzas leen ese valor, no lo recalculan.
2. **Librería compartida** usada por el servicio y por el warehouse: misma lógica, dos ejecuciones. Riesgo de versiones distintas desplegadas.
3. **El warehouse calcula** y el servicio consulta: invierte la dependencia (lo transaccional depende de lo analítico), introduce latencia y frescura insuficiente para cobrar.
4. (Opcional) **Motor de reglas o configuración** de tarifas separado, consumido por todos.

Criterios esperados: una sola fuente de verdad para un número que se cobra; auditabilidad (poder explicar la comisión de una transacción pasada, incluso si las tarifas cambiaron después); impacto de un cambio de tarifa; quién es dueño.

Decisión razonable: la 1, persistiendo la comisión calculada y la versión de tarifa usada en cada transacción. Consecuencias negativas que deben estar escritas: recalcular comisiones históricas ante un error requiere un proceso explícito; el warehouse pierde la capacidad de "simular" tarifas nuevas sin duplicar lógica (aceptable o resuelto aparte); hay que migrar la planilla de Finanzas.

Objeción fuerte esperada: "el servicio de pagos se vuelve un cuello de botella para cambios de tarifas". Respuesta: las tarifas como datos versionados (no código) y un proceso de cambio de tarifas que no requiere deploy.

- **L3:** al menos dos alternativas reales, criterios explícitos y consecuencias negativas escritas.
- **L4:** además persiste la versión de tarifa para auditabilidad y responde la objeción con un cambio de diseño, no solo con un argumento.

### E4 — Defense: migrar sin big bang

Hay un job monolítico de 3.000 líneas en Python que procesa todos los datos de la empresa una vez por día, tarda 6 horas, falla una vez por semana y nadie se anima a tocarlo. Diseñar cómo migrarlo a algo mantenible (por ejemplo, modelos SQL orquestados) sin un corte grande, y defender el orden de los pasos.

#### Clave

Una buena respuesta cubre:

1. **Red de seguridad primero:** capturar los outputs actuales (tablas resultado de varios días) para tener contra qué comparar; agregar tests de caracterización antes de cambiar nada.
2. **Strangler fig:** extraer una parte por vez (por dominio o por etapa), empezando por la de mejor relación valor/riesgo, típicamente la que más falla o la que más cambia, no la más fácil ni la más crítica.
3. **Correr en paralelo y comparar:** la parte nueva corre junto a la vieja y se comparan resultados (diferencias en conteos y sumas) durante un período antes de que la nueva pase a ser la fuente.
4. **Corte reversible:** cada parte migrada tiene un switch para volver a la versión vieja.
5. **El job viejo se achica:** cada extracción se borra del monolito; el objetivo es que desaparezca, no mantener dos sistemas para siempre.
6. **Orden defendido:** por qué esa primera parte, y qué se mide para saber que se puede seguir (tiempo de corrida, tasa de falla, diferencias en la comparación).

- **L3:** cubre 1-4.
- **L4:** además define el criterio de orden y de avance (6) y evita el estado intermedio permanente (5).

## Recursos

- Mark Richards, Neal Ford, *Fundamentals of Software Architecture*.
- Sam Newman, *Building Microservices* y *Monolith to Microservices*.
- Eric Evans, *Domain-Driven Design*; Vaughn Vernon, *Domain-Driven Design Distilled*.
- Neal Ford, Rebecca Parsons, Patrick Kua, *Building Evolutionary Architectures*.
- Michael Nygard, "Documenting Architecture Decisions" (post original sobre ADRs).

## Vehículos tecnológicos

Diagramas C4, ADRs en el repo, RFCs, herramientas de orquestación (Airflow, Step Functions), plataformas de mensajería (Kafka, SQS/SNS) como mecanismos de integración entre contextos.
