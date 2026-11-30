---
id: 25
titulo: Platform as a Product
modulo: VI — Infrastructure & Platform Engineering
track: data-platform
prerrequisitos: [8, 22]
curada: false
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
| L3 | Detecta una necesidad repetida en varios equipos, la convierte en una capacidad self-service con contrato claro, define cómo se mide su adopción y qué casos no cubre. |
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

### E1 — Reasoning: ¿es una necesidad de plataforma?

Lista de pedidos recibidos en un trimestre (generarla con 10-12 ítems realistas: "necesito un bucket", "cómo agendo un job", "dame acceso a la tabla X", "quiero alertas si mi job falla", "necesito un ambiente de prueba", etc.).

Pedir: agrupar, decidir cuáles merecen una capacidad de plataforma, cuáles no, y por qué.

**Qué buscar:** agrupa por necesidad subyacente (no por pedido literal), usa frecuencia, costo de resolverlo a mano y riesgo de hacerlo mal como criterios, y deja afuera lo que no se repite. Penalizar "todo a la plataforma".

### E2 — Diagnosis: la plataforma que nadie usa

Escenario: un equipo construyó un framework interno para crear pipelines con una sola configuración YAML. Después de 6 meses, 2 de 15 equipos lo usan. La documentación existe y el framework funciona.

Pedir: hipótesis de por qué no se adopta y cómo verificar cada una.

**Qué buscar:** hipótesis centradas en el usuario (no resuelve su caso real, migrar cuesta más que el beneficio, no hay vía de escape cuando el caso no encaja, no se enteraron, falta soporte) y cómo verificarlas (entrevistas, intentar migrar un equipo, medir dónde abandonan). Penalizar "hacer más documentación" como única respuesta.

### E3 — Implementation: un golden path mínimo

Con IA permitida, construir un template (cookiecutter, copier o un script) que cree un proyecto nuevo con: estructura estándar, CI que corre tests, configuración de logging, y un README que explica cómo salirse del camino si hace falta.

**Qué buscar:** el template resuelve el caso común en minutos, los valores por defecto son seguros, y la vía de escape está documentada. En la Defense: ¿cómo se actualizan los proyectos ya creados cuando cambia el template?

### E4 — Defense: construir o no la plataforma

Un líder propone armar un equipo de plataforma de 3 personas para una organización de 25 ingenieros. Argumentá a favor y en contra.

**Qué buscar:** considera la proporción equipo de plataforma / usuarios, qué problemas concretos se resolverían, el riesgo de construir sin usuarios, alternativas (un rol de plataforma rotativo, adoptar herramientas existentes). L4 si propone cómo validar la apuesta con poco costo antes de comprometer al equipo.

## Recursos

- Matthew Skelton y Manuel Pais, *Team Topologies* (IT Revolution).
- Camille Fournier e Ian Nowland, *Platform Engineering* (O'Reilly).
- CNCF TAG App Delivery, *Platforms White Paper*.
- Spotify Engineering, "How We Use Golden Paths to Solve Fragmentation in Our Software Ecosystem".

## Vehículos tecnológicos

Backstage, templates (cookiecutter, copier), Terraform modules como producto, operadores de Kubernetes, dbt packages compartidos, catálogos de datos.
