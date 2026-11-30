---
id: 23
titulo: Security & Governance
modulo: VI — Infrastructure & Platform Engineering
track: core
prerrequisitos: [8, 21]
curada: false
---

# 23 · Security & Governance

## Por qué importa en la era de la IA

La IA genera código que funciona con permisos de más, secretos en texto plano o queries armadas por concatenación, porque esos atajos abundan en sus datos de entrenamiento. Además, usar IA abre superficies nuevas: datos sensibles en un prompt, un agente con permisos de escritura, instrucciones inyectadas en un documento que el agente lee. Revisar seguridad pasa de ser tarea de otro equipo a ser parte de verificar cualquier cambio.

## Temas

- Authentication vs. authorization.
- Least privilege.
- Trust boundaries.
- Encryption.
- Secrets management.
- Threat modeling.
- Data privacy.
- Auditability y lineage.

## Criterio de skip (L3)

Puede identificar superficies de ataque y diseñar controles proporcionales al riesgo de un sistema.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Confunde autenticación con autorización; no ve problema en un secreto commiteado si el repo es privado. |
| L1 | Explica authn vs. authz, least privilege, cifrado en tránsito y en reposo, y qué es un trust boundary. |
| L2 | Aplica controles conocidos con ayuda (gestor de secretos, roles), pero no identifica por sí mismo dónde está la superficie de ataque. |
| L3 | Hace un threat model básico (activos, trust boundaries, amenazas tipo STRIDE) de un sistema chico, encuentra permisos excesivos e inyecciones en un cambio, y propone controles proporcionales. |
| L4 | Prioriza controles por riesgo y costo, diseña auditoría y lineage que respondan "quién accedió a qué y de dónde vino este dato", y razona sobre riesgos propios de sistemas con IA (prompt injection, agentes con permisos). |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué diferencia hay entre autenticación y autorización? Dame un ejemplo de un sistema que hace bien una y mal la otra.
   - *Buscar:* authn = quién sos; authz = qué podés hacer. Ejemplo: login correcto, pero cualquier usuario logueado puede ver los datos de otro cambiando un id (IDOR).
2. **(L2)** ¿Por qué un secreto commiteado en un repo privado es un problema aunque después se borre?
   - *Buscar:* queda en el historial de git, en clones, forks y caches; el acceso al repo es más amplio que el acceso al recurso. Hay que rotarlo, no solo borrarlo.
3. **(L3)** Un servicio que lee de un bucket tiene una policy con `s3:*` sobre `*`. ¿Qué riesgos tiene y cómo la acotarías?
   - *Buscar:* puede borrar, escribir y leer cualquier bucket de la cuenta; si se compromete, el blast radius es toda la cuenta. Acotar a `s3:GetObject` (y `ListBucket` si hace falta) sobre el bucket o prefijo concreto.
4. **(L3)** Dibujá los trust boundaries de una app web que recibe uploads de usuarios y los procesa en un worker.
   - *Buscar:* internet → API, API → storage, storage → worker; el archivo subido es input no confiable incluso dentro del worker (tamaño, tipo, parsing). Validación en cada boundary.
5. **(L4)** Un agente de IA lee tickets de soporte y puede ejecutar queries de solo lectura y mandar emails. ¿Qué amenazas ves?
   - *Buscar:* prompt injection desde el contenido del ticket; exfiltración de datos combinando lectura + email; necesidad de limitar alcance de las queries (sin PII o con masking), allowlist de destinatarios o human-in-the-loop para acciones con efectos.
6. **(L4)** ¿Cómo responderías "quién vio este dato personal en los últimos 90 días y de qué tabla de origen viene"?
   - *Buscar:* logs de acceso/auditoría con identidad real (no cuentas compartidas), retención suficiente, lineage a nivel columna o tabla; reconoce los huecos (cuentas de servicio, exports).

## Ejercicios

### E1 — Diagnosis: revisión de seguridad de un cambio [sin IA]

Generar en el sandbox un endpoint Flask o FastAPI de ~40 líneas con: (a) una query SQL armada con f-string a partir de un parámetro, (b) una API key hardcodeada, (c) un endpoint `/users/{id}` que valida login pero no que el id sea del usuario autenticado, (d) un log que imprime el request completo incluyendo el header `Authorization`.

**Qué buscar:** encuentra los cuatro problemas sin ayuda (L3 con al menos 3, incluido el de autorización, que es el menos visible), explica el impacto de cada uno y propone el fix (queries parametrizadas, gestor de secretos y rotación, chequeo de ownership, redacción de headers sensibles).

### E2 — Reasoning: threat model en una hoja

Sistema: un pipeline que copia una tabla de clientes con PII desde la base productiva a un warehouse, donde analistas la consultan, y un dashboard la muestra a usuarios de negocio.

Pedir: activos, trust boundaries, 5 amenazas (usando STRIDE como guía) y un control proporcional para cada una.

**Qué buscar:** identifica la PII como activo principal, los boundaries (prod → pipeline → warehouse → dashboard), amenazas realistas (acceso excesivo de analistas, credenciales del pipeline con permisos de escritura en prod, export de datos, falta de auditoría) y controles proporcionales (masking por rol, credenciales de solo lectura, logs de acceso). Penalizar controles genéricos sin relación con la amenaza.

### E3 — Implementation: least privilege

Escribir (con IA permitida) una policy IAM o un set de grants de base de datos para un servicio que solo lee un prefijo de un bucket y escribe en una tabla. Luego, defender cada permiso.

**Qué buscar:** cada acción y recurso justificado; sin comodines innecesarios; distingue permisos de lectura de listado; nota qué pasa si el servicio necesita algo más (falla ruidosa y se agrega explícitamente).

### E4 — Defense: secretos

Un equipo guarda credenciales en variables de entorno definidas en el pipeline de CI. Otro propone un gestor de secretos con rotación automática. Argumentá costo, riesgo y qué problema resuelve cada opción.

**Qué buscar:** reconoce que variables de CI no son lo mismo que hardcodear, pero tienen límites (rotación manual, visibilidad en logs, alcance); el gestor agrega rotación, auditoría y acceso por identidad; considera credenciales efímeras (roles, OIDC) como opción que elimina el secreto de larga vida.

## Recursos

- Adam Shostack, *Threat Modeling: Designing for Security* (Wiley).
- Heather Adkins et al., *Building Secure and Reliable Systems* (O'Reilly, disponible gratis en sre.google).
- OWASP Top 10 y OWASP Top 10 for LLM Applications (owasp.org).
- NIST SP 800-207, *Zero Trust Architecture*.

## Vehículos tecnológicos

AWS IAM, AWS Secrets Manager, HashiCorp Vault, OIDC para CI, Snowflake RBAC y masking policies, gitleaks o trufflehog para detección de secretos, OpenLineage.
