---
id: 25
titulo: Platform as a Product
modulo: VI — Infrastructure & Platform Engineering
track: data-platform
prerrequisitos: [8, 22]
curada: true
---

# 25 · Platform as a Product

## Por qué importa en la era de la IA

Si cada equipo puede generar su propio pipeline, su propio despliegue y su propio agente con IA, la fragmentación crece más rápido que nunca: diez soluciones distintas al mismo problema, cada una con sus fallas. Una plataforma que ofrece un camino bien pavimentado (y que además es el contexto que mejor entiende la IA) convierte esa velocidad en algo sostenible. Construirla exige pensar en usuarios, adopción y contratos, no solo en tecnología.

## Temas

- Internal Developer Platforms.
- Self-service.
- Golden paths.
- Developer Experience.
- Control plane vs. data plane.
- Multi-tenancy.
- Extensibilidad.
- Adoption y feedback loops.

## Criterio de skip (L3)

Puede identificar una necesidad transversal y convertirla en una capacidad reutilizable de plataforma.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Resuelve cada pedido como un caso puntual; no ve patrones entre equipos. |
| L1 | Explica qué es una plataforma interna, un golden path, self-service y la diferencia entre control plane y data plane. |
| L2 | Construye una herramienta reutilizable con ayuda, pero diseñada desde la tecnología, sin preguntar a sus usuarios ni medir adopción. |
| L3 | Ante pedidos concretos de varios equipos, detecta la necesidad repetida y diseña una capacidad self-service con contrato claro, cómo se mide su adopción y qué casos no cubre. |
| L4 | Decide qué no entra en la plataforma, diseña puntos de extensión sin perder el golden path, maneja multi-tenancy (aislamiento, cuotas, costos por tenant) y usa feedback loops para priorizar. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué es un golden path y en qué se diferencia de un estándar obligatorio?
   - *Buscar:* un camino recomendado, soportado y fácil que cubre el caso común; no prohíbe alternativas, las hace más caras de mantener. Un estándar obligatorio impone sin necesariamente facilitar.
2. **(L2)** Explicá control plane vs. data plane con un ejemplo de plataforma de datos.
   - *Buscar:* control plane = configuración, orquestación, permisos, metadata (por ejemplo, el servicio que registra un pipeline nuevo y le asigna recursos); data plane = donde fluyen los datos (el job que efectivamente procesa). Fallas del control plane no deberían frenar el data plane en curso.
3. **(L3)** Tres equipos pidieron, por separado, una forma de exportar datos a un bucket de un partner. ¿Qué hacés?
   - *Buscar:* identificar lo común y lo variable entre los tres casos, hablar con ellos, diseñar una capacidad configurable (no tres scripts), con permisos, auditoría y contrato; empezar por el caso más común y medir uso.
4. **(L3)** ¿Cómo medirías si una capacidad de plataforma es exitosa?
   - *Buscar:* adopción (equipos o workloads que la usan vs. que podrían), tiempo hasta el primer uso, tickets de soporte por uso, satisfacción; no solo "está desplegada".
5. **(L4)** Un equipo usuario necesita algo que el golden path no soporta. ¿Lo agregás, le das una vía de escape o le decís que no?
   - *Buscar:* depende de cuántos lo necesitan, del costo de soportarlo y del riesgo; puntos de extensión que no rompan el camino común; registrar el pedido como señal de demanda.
6. **(L4)** ¿Qué riesgos tiene una plataforma multi-tenant y cómo los acotás?
   - *Buscar:* noisy neighbor (un tenant consume todo), filtración entre tenants, atribución de costos; cuotas, aislamiento por recursos o cuentas, permisos por tenant, costos etiquetados.

## Ejercicios

### E1 — Reasoning: backlog de pedidos a plataforma [sin IA]

Pedidos que recibió un equipo de plataforma de datos en un trimestre, con cuántas veces llegó cada uno y cuánto lleva resolverlo a mano:

| # | Pedido | Veces | Esfuerzo manual por pedido |
|---|--------|-------|----------------------------|
| 1 | "Necesito un bucket nuevo para mi equipo" | 9 | 2 h (PR de Terraform) |
| 2 | "¿Cómo agendo un job que corra todos los días?" | 14 | 1,5 h |
| 3 | "Dame acceso de lectura a la tabla X" | 31 | 20 min (más esperar al dueño del dato) |
| 4 | "Quiero que me avise si mi job falla" | 11 | 1 h |
| 5 | "Necesito un ambiente para probar sin tocar prod" | 8 | 1 día |
| 6 | "¿Por qué mi query tarda tanto?" | 12 | variable |
| 7 | "Instalen la librería Y en los notebooks" | 5 | 30 min |
| 8 | "Migren nuestro dashboard viejo a la herramienta nueva" | 1 | 2 semanas |
| 9 | "Borren los datos de un cliente que pidió la baja" | 3 | 4 h, alto riesgo si se hace mal |
| 10 | "Conecten una fuente nueva (API de un proveedor)" | 6 | 3-5 días, cada una distinta |
| 11 | "¿Dónde está documentada la tabla Z?" | 18 | 15 min |
| 12 | "Roten la credencial de servicio de mi app" | 4 | 2 h, alto riesgo |

Pedir: agrupar por necesidad subyacente, decidir qué merece una capacidad de plataforma (self-service), qué no, y con qué criterio. Elegir las dos primeras a construir.

#### Clave

- **Criterio:** frecuencia × costo de resolverlo a mano × riesgo de hacerlo mal, agrupando por la necesidad subyacente y no por el pedido literal.
- **Agrupamientos esperables:**
  - **Correr y vigilar jobs** (2 + 4): 25 pedidos, ~32 h en el trimestre (14 × 1,5 + 11 × 1). Un golden path de jobs con alertas incluidas por defecto resuelve los dos.
  - **Accesos a datos** (3): el más frecuente (31) pero barato por unidad (~10 h en total). El costo real es la espera y la falta de trazabilidad: un flujo de solicitud con aprobación del dueño y auditoría.
  - **Ambientes de prueba** (5): solo 8 pedidos pero **64 h**, el mayor costo manual. Candidato fuerte aunque la frecuencia sea baja.
  - **Infra básica** (1): 18 h; un módulo o template self-service.
  - **Descubrimiento** (11): 18 pedidos de 15 min; un catálogo. Frecuencia alta, costo bajo, pero señala un problema de documentación más amplio.
  - **Operaciones de alto riesgo** (9, 12): pocas veces, pero hacerlo mal es caro (incumplimiento legal, caída de una app). Justifican automatizar o al menos un runbook probado **por riesgo**, no por volumen.
- **No plataforma:** la migración puntual (8) es un proyecto, no una capacidad. Las fuentes nuevas (10) son cada una distinta: por ahora trabajo a medida; si se repiten patrones, un framework de conectores. Las queries lentas (6) piden educación y observabilidad (ver unidad 15), no una herramienta. Las librerías (7) son baratas y poco frecuentes.
- **Primeras dos razonables:** golden path de jobs con alertas (volumen + costo) y ambientes de prueba (costo). Accesos es defendible como segunda si se pondera la espera de los usuarios.
- **L3:** agrupa por necesidad, usa al menos dos criterios explícitos y deja cosas afuera con razón. **L4:** distingue volumen de costo de riesgo (9 y 12 entran por riesgo), mide en horas en lugar de contar pedidos, y considera el costo de espera del usuario además del costo del equipo de plataforma.

**Repregunta:** si los accesos (3) tuvieran una espera media de 5 días hábiles para el usuario y fueran un hallazgo abierto de auditoría por falta de trazabilidad, ¿cambia el orden? → **Esperado:** sí, accesos sube a primera o segunda: el costo dominante pasa a ser la espera de 31 pedidos × 5 días y el riesgo de auditoría, no las ~10 h del equipo. El criterio es costo total (incluido el del usuario) y riesgo, no horas de plataforma ni cantidad de pedidos.

### E2 — Diagnosis: framework de pipelines con YAML

Un equipo construyó un framework para crear pipelines con un único YAML. Funciona y está documentado. A 6 meses del lanzamiento, de 15 equipos:

- 11 visitaron la documentación.
- 7 corrieron el comando de inicialización.
- 4 deployaron un pipeline de prueba.
- 2 lo usan en producción.

Comentarios recogidos:

- "No soporta cargas incrementales, y todo lo nuestro es incremental."
- "El YAML no me deja meter un paso en Python propio; si mi caso no encaja, no tengo salida."
- "Tenemos 40 pipelines funcionando; migrarlos no nos da nada."
- 4 equipos dicen que no sabían que existía.

**Pregunta:** ¿por qué no se adopta? Formulá hipótesis, cómo verificarías cada una y qué cambiarías primero.

#### Clave

- **Leer el embudo:** 73% llega a la doc, 47% inicializa, 27% deploya una prueba, 13% llega a producción. La caída grande está **después** de probarlo: el problema principal no es que no se conozca ni que la doc sea mala.
- **Hipótesis y cómo verificarlas:**
  - *No cubre el caso común* (incremental): contar qué fracción de los pipelines existentes son incrementales; si es la mayoría, el framework resuelve un caso minoritario.
  - *No hay vía de escape* (Python propio): entrevistar a los 5 equipos que inicializaron y no llegaron a producción; revisar dónde abandonaron.
  - *Migrar no paga* (40 pipelines): el valor está en pipelines nuevos, no en migraciones; medir adopción solo en pipelines creados después del lanzamiento.
  - *Descubrimiento* (4 equipos): es real pero secundario; difundirlo más traería más gente a un embudo que pierde a la mayoría.
- **Qué cambiar primero:** soporte incremental y una vía de escape (un paso de código propio dentro del framework), y apuntar la adopción a pipelines nuevos en lugar de exigir migraciones.
- **Penalizar:** "más documentación" o "más difusión" como respuesta principal; los datos muestran que el problema está más adelante.
- **L3:** usa el embudo para ubicar dónde se pierde la gente y propone hipótesis verificables ligadas a los comentarios. **L4:** prioriza por dónde está la mayor caída, separa adopción en pipelines nuevos de migración, y define qué métrica miraría para saber si el cambio funcionó.

**Repregunta:** si el embudo fuera 4 de 15 visitan la doc, 3 inicializan, 3 deployan una prueba y 2 lo usan en producción, ¿qué cambia? → **Esperado:** ahora la caída está arriba: quien lo prueba lo adopta (2 de 3 que deployan llegan a producción), así que el problema principal pasa a ser descubrimiento y onboarding, y ahí sí difundir es la prioridad. La respuesta depende de dónde cae el embudo, no de una receta.

### E3 — Implementation: un golden path mínimo

Con IA permitida, construir un template con [copier](https://copier.readthedocs.io/) (o cookiecutter) que genere un proyecto de pipeline con: estructura estándar, CI que corre tests, logging configurado, alertas de falla activadas por defecto, y un README que explica cómo salirse del camino si el caso no encaja. Generar dos proyectos con el template.

Después, cambiar algo del template (por ejemplo, la versión de Python del CI) y responder: ¿cómo les llega ese cambio a los dos proyectos ya generados?

#### Clave

- Criterios del template: el caso común sale andando en minutos; los defaults son seguros (alertas activas, sin secretos en el repo, logging estructurado); la vía de escape está documentada y no obliga a abandonar el template entero.
- Actualización de proyectos generados: copier guarda las respuestas en `.copier-answers.yml` y permite `copier update`, que aplica los cambios del template sobre un proyecto existente como un merge (puede haber conflictos si el proyecto modificó lo mismo). Cookiecutter no tiene actualización nativa: un proyecto generado queda desacoplado del template (herramientas como cruft agregan ese seguimiento).
- Lo que se espera que la persona note: un template que solo sirve para crear proyectos genera divergencia con el tiempo. Lo que se quiere mantener igual en todos los proyectos (CI, versión de runtime) conviene que viva en algo compartido y versionado (un workflow reutilizable de CI, una imagen base, una librería) y no copiado en cada proyecto.
- **L3:** template funcional con defaults seguros y vía de escape; sabe cómo se propagan (o no) los cambios. **L4:** separa lo que debe ser copiado (punto de partida editable) de lo que debe ser referenciado (versionado y compartido), y explica el costo de cada uno.

### E4 — Defense: armar o no un equipo de plataforma

Una organización de 25 ingenieros repartidos en 5 equipos de producto. Un líder propone armar un equipo de plataforma de 3 personas sacándolas de esos equipos. Argumentá a favor y en contra, y recomendá cómo decidir.

#### Clave

Puntos que una buena respuesta cubre:

- **A favor:** si hay trabajo repetido entre equipos (los mismos pedidos de E1 en cada equipo), centralizarlo reduce la carga cognitiva de los equipos de producto y estandariza lo que tiene riesgo (seguridad, costos).
- **En contra:** 3 de 25 es el 12% de la capacidad; para 5 equipos puede ser mucho si no hay suficiente demanda real. Riesgo de construir para usuarios hipotéticos, o de que el equipo de plataforma se convierta en una cola de tickets.
- **Evidencia que hace falta antes:** medir cuánto tiempo pierden hoy los equipos en trabajo de plataforma (pedidos, incidentes, setup), y si los problemas son comunes o específicos de cada equipo.
- **Alternativas más baratas:** adoptar servicios gestionados y herramientas existentes antes de construir; un rol de plataforma rotativo; empezar con 1 o 2 personas y una sola capacidad con usuarios comprometidos.
- **Cómo validar:** elegir una capacidad, con equipos que se comprometen a usarla, y medir adopción y tiempo ahorrado en un plazo acotado antes de agrandar el equipo.
- **L3:** argumenta a favor y en contra con la proporción y la demanda real. **L4:** propone un experimento barato con métricas de éxito, plantea la plataforma como producto con usuarios (no como un equipo que recibe tickets) y dice qué resultado lo haría desistir.

## Recursos

- Matthew Skelton y Manuel Pais, *Team Topologies* (IT Revolution).
- Camille Fournier e Ian Nowland, *Platform Engineering* (O'Reilly).
- CNCF TAG App Delivery, *Platforms White Paper*.
- Spotify Engineering, "How We Use Golden Paths to Solve Fragmentation in Our Software Ecosystem".

## Vehículos tecnológicos

Backstage, templates (cookiecutter, copier), Terraform modules como producto, operadores de Kubernetes, dbt packages compartidos, catálogos de datos.
