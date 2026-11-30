---
id: 8
titulo: Interfaces, APIs & Contracts
modulo: II — Software Engineering
track: core
prerrequisitos: [5]
curada: false
---

# 08 · Interfaces, APIs & Contracts

## Por qué importa en la era de la IA

El código detrás de una interfaz se puede regenerar; la interfaz no, porque otros dependen de ella. Un contrato bien diseñado es lo que permite cambiar implementaciones (incluso reescribirlas con IA) sin coordinar con cada consumidor. Y las garantías del contrato (idempotencia, semántica de errores, versionado) son justo lo que el código generado suele omitir.

## Temas

- Protocolos de comunicación.
- HTTP y REST.
- Serialización.
- API contracts.
- Idempotencia.
- Versionado de interfaces.
- Comunicación síncrona y asíncrona.
- Separación entre presentation, business logic y persistence.

## Criterio de skip (L3)

Puede diseñar una interfaz que permita evolucionar independientemente al proveedor y sus consumidores.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Expone directamente las tablas o estructuras internas como API; no distingue métodos HTTP. |
| L1 | Explica verbos y códigos de estado HTTP, REST, JSON y qué es un contrato de API. |
| L2 | Implementa endpoints CRUD siguiendo un framework; documenta con OpenAPI si hay plantilla; no anticipa la evolución del contrato. |
| L3 | Diseña contratos explícitos y validados, distingue cambios compatibles de incompatibles, hace idempotentes las operaciones que se reintentan (idempotency keys) y separa el modelo de la API del modelo de persistencia. |
| L4 | Elige entre síncrono y asíncrono, REST, gRPC o eventos según acoplamiento temporal y garantías; diseña la estrategia de versionado y deprecación para muchos consumidores. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué diferencia hay entre PUT y POST? ¿Cuál es idempotente?
   - *Buscar:* PUT reemplaza un recurso en una URI conocida e idempotente; POST crea o ejecuta y no lo es por definición.
2. **(L2)** ¿Qué código HTTP devolvés si el cliente manda un campo inválido? ¿Y si la base está caída?
   - *Buscar:* 4xx (400/422) para errores del cliente; 5xx (500/503) para errores del servidor; importancia para los reintentos del cliente.
3. **(L3)** Un cliente hace POST /pagos, hay un timeout y reintenta. ¿Cómo evitás cobrar dos veces?
   - *Buscar:* idempotency key generada por el cliente, guardada con el resultado; el servidor devuelve el resultado previo si la key ya existe; ventana de retención.
4. **(L3)** De estos cambios en una respuesta JSON, ¿cuáles rompen consumidores: agregar un campo, renombrar uno, cambiar un int a string, agregar un valor a un enum?
   - *Buscar:* agregar campo es compatible (si los clientes ignoran desconocidos); renombrar y cambiar tipo rompen; agregar valor a enum rompe a clientes que hacen match exhaustivo. Mencionar la ley de Hyrum.
5. **(L4)** ¿Cuándo usarías una cola o eventos en vez de una llamada HTTP síncrona entre dos servicios?
   - *Buscar:* desacoplamiento temporal, picos de carga, operaciones largas, fan-out a varios consumidores; costo: consistencia eventual, debugging, garantías de entrega (conexión con unidad 19).

## Ejercicios

### E1 — Reasoning: ¿qué se rompe? [sin IA]

Dar la versión 1 y la versión 2 de un esquema OpenAPI con 6 diferencias. Pedir clasificar cada una como compatible o incompatible y para quién (consumidor que lee vs. que escribe).

*Qué buscar:* razonar la compatibilidad por separado para requests y responses (un campo nuevo obligatorio en el request rompe; en la response no).

### E2 — Diagnosis: reintento que duplica

Mostrar un endpoint que crea un registro con `INSERT` y un cliente con retry automático ante timeout. Logs muestran registros duplicados. Pedir causa y fix.

*Qué buscar:* el timeout no implica que el servidor no procesó; idempotency key o restricción única sobre una clave de negocio.

### E3 — Implementation: API con contrato

Implementar (IA permitida) un endpoint con FastAPI que reciba una orden, valide con Pydantic, sea idempotente por header `Idempotency-Key` y tenga el modelo de API separado del de persistencia. Escribir el test que demuestra la idempotencia.

*Qué buscar:* test que mande dos veces la misma key y verifique un solo efecto; manejo de keys repetidas con distinto payload (error 422 o 409).

### E4 — Defense: evolución del contrato

Hay que cambiar un campo `monto: float` por `monto: {valor: string, moneda: string}`. Hay 12 consumidores. Diseñá la transición.

*Qué buscar:* versionado (nuevo campo o v2), período de convivencia, comunicación y fecha de deprecación, métricas de uso del campo viejo antes de borrarlo.

## Recursos

- Arnaud Lauret, *The Design of Web APIs*.
- Martin Kleppmann, *Designing Data-Intensive Applications* (capítulo sobre encoding y evolución de esquemas).
- RFC 9110 (HTTP Semantics).
- Google API Design Guide (cloud.google.com/apis/design).
- Especificación OpenAPI (spec.openapis.org).
- Hyrum's Law (hyrumslaw.com).

## Vehículos tecnológicos

HTTP/REST, FastAPI, Pydantic, OpenAPI, gRPC y Protocol Buffers, Avro con schema registry, contratos de modelos en dbt.
