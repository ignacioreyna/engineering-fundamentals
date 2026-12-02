---
id: 23
titulo: Security & Governance
modulo: VI — Infrastructure & Platform Engineering
track: core
prerrequisitos: [8, 21]
curada: true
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

Escribir en el sandbox este servicio (un PR generado con IA que "ya funciona") y pedir a la persona que lo revise como si tuviera que aprobarlo:

```python
import logging
import sqlite3

from fastapi import Depends, FastAPI, Header, HTTPException, Request

app = FastAPI()
log = logging.getLogger("api")

PAYMENTS_API_KEY = "pk-prod-3f9a1c7e5b2d"  # TODO: mover a config


def db():
    return sqlite3.connect("app.db")


def validate_token(token: str) -> int:
    ...  # verifica la firma del token y devuelve el user_id; lanza 401 si es inválido


def current_user(authorization: str = Header(...)) -> int:
    return validate_token(authorization)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    log.info("%s %s headers=%s", request.method, request.url, dict(request.headers))
    return await call_next(request)


@app.get("/users/{user_id}")
def get_user(user_id: int, me: int = Depends(current_user)):
    row = db().execute(
        "select id, email, cuit from users where id = ?", (user_id,)
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404)
    return {"id": row[0], "email": row[1], "cuit": row[2]}


@app.get("/search")
def search(q: str, me: int = Depends(current_user)):
    sql = f"select id, email from users where email like '%{q}%'"
    return [{"id": r[0], "email": r[1]} for r in db().execute(sql).fetchall()]
```

**Pregunta:** ¿lo aprobás? Listá los problemas de seguridad, su impacto y el fix.

#### Clave

1. **Autorización rota en `/users/{user_id}` (IDOR).** Valida que haya un usuario autenticado (`me`) pero nunca compara `me` con `user_id`: cualquier usuario logueado puede leer email y CUIT de cualquier otro iterando ids. Es el más grave y el menos visible, porque el endpoint "tiene auth". Fix: verificar ownership (`if user_id != me: 403`) o un permiso explícito para roles que sí pueden ver a otros.
2. **SQL injection en `/search`.** La query se arma con f-string. Con `q = "zzz' union select id, cuit from users --"` la query queda `... like '%zzz' union select id, cuit from users --%'` y devuelve los CUIT de todos (verificado con el `sqlite3` de Python 3.12). Fix: parámetros (`like ?` con `f"%{q}%"` como argumento). Notar que `get_user` sí usa parámetros: el problema es inconsistencia, no desconocimiento.
3. **Header `Authorization` en los logs.** El middleware loguea todos los headers: cualquier persona con acceso a los logs puede reusar los tokens. Fix: redactar headers sensibles (`authorization`, `cookie`) o loguear solo método, ruta, status y un id de request.
4. **Secreto en el código.** `PAYMENTS_API_KEY` queda en el repo y en su historial. Fix: gestor de secretos o variable inyectada en runtime, y **rotar la key**, porque ya quedó expuesta en el historial de git aunque se borre la línea.
5. (Extra) `/search` devuelve emails de todos los usuarios a cualquier usuario autenticado; aunque se arregle la inyección, puede ser una fuga de datos según el negocio.

- **L3:** encuentra al menos 3 de los 4 primeros, **incluido el IDOR**, y explica el impacto. **L4:** los encuentra todos, prioriza por impacto (IDOR e inyección exponen PII de todos los usuarios), menciona la rotación del secreto y propone controles que eviten la recurrencia (tests de autorización por endpoint, linter de SQL dinámico, detección de secretos en CI).

**Repregunta:** si `user_id` fuera un UUID aleatorio en lugar de un entero, ¿se arregla el IDOR? → **Esperado:** no. Dificulta enumerar, pero la autorización sigue faltando: los ids se filtran por URLs, logs, links compartidos o el propio `/search`, que devuelve ids. Es seguridad por oscuridad; el fix sigue siendo comparar con `me`.

### E2 — Reasoning: evaluar una policy IAM [sin IA]

Policy asignada al rol de un pipeline:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ReadRaw",
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:ListBucket"],
      "Resource": "arn:aws:s3:::acme-datalake/raw/*"
    },
    {
      "Sid": "WriteCurated",
      "Effect": "Allow",
      "Action": "s3:*",
      "Resource": "arn:aws:s3:::acme-datalake/curated/*"
    },
    {
      "Sid": "DenyPII",
      "Effect": "Deny",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::acme-datalake/*/pii/*"
    }
  ]
}
```

Suponé que no hay otras policies involucradas (ni de bucket, ni SCPs, ni boundaries). Para cada request, ¿se permite o se deniega, y por qué?

1. `s3:GetObject` sobre `acme-datalake/raw/eventos/2026-11-30.json`.
2. `s3:ListBucket` sobre el bucket `acme-datalake` con prefijo `raw/eventos/`.
3. `s3:GetObject` sobre `acme-datalake/raw/pii/clientes.csv`.
4. `s3:PutObject` sobre `acme-datalake/raw/eventos/x.json`.
5. `s3:DeleteObject` sobre `acme-datalake/curated/ventas/2026-11.parquet`.
6. `s3:GetObject` sobre `acme-datalake/curated/ventas/pii/x.parquet`.

#### Clave

Reglas de evaluación (documentadas por AWS para una sola cuenta): todo empieza denegado; un `Allow` que matchea permite; un `Deny` explícito que matchea gana siempre. En los ARN, `*` matchea cualquier secuencia de caracteres, incluida `/`.

| # | Resultado | Por qué |
|---|-----------|---------|
| 1 | Permitido | `ReadRaw` matchea; `DenyPII` no (no hay `/pii/`). |
| 2 | Denegado (implícito) | `ListBucket` es una acción sobre el **bucket** (`arn:aws:s3:::acme-datalake`), no sobre objetos. El recurso `acme-datalake/raw/*` nunca matchea, así que ese permiso no sirve para nada. Es el bug escondido: el pipeline no puede listar `raw/`. |
| 3 | Denegado (explícito) | `ReadRaw` permite, pero `DenyPII` matchea (`*` cubre `raw`) y el deny gana. |
| 4 | Denegado (implícito) | Ningún statement permite `PutObject` en `raw/`. |
| 5 | Permitido | `s3:*` sobre `curated/*` incluye borrar. Es correcto según la policy, pero viola least privilege: un pipeline que escribe no necesita borrar. |
| 6 | Denegado (explícito) | `DenyPII` matchea `curated/ventas/pii/x.parquet`. |

- **L3:** los 6 correctos, con el 2 explicado por el tipo de recurso de `ListBucket` y el 3 por la precedencia del deny explícito. **L4:** además ve que `DenyPII` solo cubre `GetObject`: con `s3:*` en `curated/`, el rol puede leer PII ahí con `s3:GetObjectVersion` si el bucket tiene versionado, y puede copiar o borrar esos objetos. Un deny por acción es frágil; conviene denegar un conjunto de acciones (`s3:GetObject*`) o, mejor, no dar `s3:*`.

**Repregunta:** se agrega un cuarto statement `Allow s3:GetObject` sobre `arn:aws:s3:::acme-datalake/raw/pii/*`. ¿Se puede leer `raw/pii/clientes.csv`? → **Esperado:** no. En IAM un `Deny` explícito que matchea gana sobre cualquier `Allow`, por más específico que sea; no rige "el más específico gana" como en otras reglas de acceso. Para habilitarlo hay que achicar el `Deny`.

### E3 — Implementation: least privilege

Con IA permitida: reescribir la policy de E2 para un pipeline que **solo** necesita listar y leer `raw/ventas/` y escribir archivos nuevos en `curated/ventas/`. Después, justificar cada permiso y verificar la policy con el simulador de políticas de IAM (`aws iam simulate-custom-policy` o el IAM Policy Simulator de la consola) si se tiene acceso a una cuenta AWS; si no, razonando cada request de la tabla de abajo.

Requests a verificar:

- `ListBucket` con prefijo `raw/ventas/2026/` → debe permitirse.
- `ListBucket` con prefijo `raw/` → debe denegarse.
- `GetObject` sobre `raw/ventas/2026/11/30.csv` → permitir.
- `GetObject` sobre `raw/eventos/x.json` → denegar.
- `PutObject` sobre `curated/ventas/2026-11.parquet` → permitir.
- `DeleteObject` sobre `curated/ventas/2026-11.parquet` → denegar.

#### Clave

Una solución correcta:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ListRawVentas",
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:::acme-datalake",
      "Condition": { "StringLike": { "s3:prefix": ["raw/ventas/*"] } }
    },
    {
      "Sid": "ReadRawVentas",
      "Effect": "Allow",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::acme-datalake/raw/ventas/*"
    },
    {
      "Sid": "WriteCuratedVentas",
      "Effect": "Allow",
      "Action": "s3:PutObject",
      "Resource": "arn:aws:s3:::acme-datalake/curated/ventas/*"
    }
  ]
}
```

- `ListBucket` va sobre el ARN del bucket, acotado con la condición `s3:prefix`. Sin la condición, el rol podría listar todo el bucket (los nombres de archivo también pueden ser información sensible).
- Lectura y escritura sobre prefijos exactos, sin comodines de acción.
- Sin `DeleteObject`: si el pipeline necesita reescribir un archivo, `PutObject` sobre la misma key lo sobrescribe. Vale discutirlo, porque sobrescribir también destruye datos; con versionado del bucket eso es recuperable.
- Las seis requests dan el resultado esperado con esta policy (por las reglas de evaluación de E2).
- Si después aparece una necesidad nueva, el pipeline falla con `AccessDenied` y el permiso se agrega explícito, con revisión. Esa falla ruidosa es el comportamiento deseado.
- **L3:** policy correcta para las seis requests, con `ListBucket` sobre el bucket y condición de prefijo. **L4:** discute el riesgo de sobrescritura con `PutObject`, propone versionado u Object Lock según criticidad, y cómo mantener esto en IaC con revisión en PR.

### E4 — Defense: secretos en CI

Un equipo guarda las credenciales de la base productiva como variables de entorno secretas en su CI (GitHub Actions), y las usa en el job de deploy. Otra persona propone moverlas a un gestor de secretos con rotación automática. Una tercera dice que lo correcto es no tener credenciales de larga vida. Argumentá costo, riesgo y qué resuelve cada opción, y recomendá una.

#### Clave

Puntos que una buena respuesta cubre:

- **Secretos del CI:** mucho mejor que hardcodear (no están en el repo, se enmascaran en logs). Límites: la rotación es manual y rara vez se hace; cualquiera que pueda modificar un workflow que corre con acceso a esos secretos puede exfiltrarlos (por ejemplo, imprimiéndolos codificados para evadir el enmascarado); el secreto vive meses o años, así que una filtración sirve por mucho tiempo.
- **Gestor de secretos con rotación:** agrega rotación automática, auditoría de quién leyó qué y acceso por identidad. Costo: hay que integrarlo, y la aplicación tiene que tolerar la rotación (reconectar con credenciales nuevas). Pero el CI igual necesita una credencial para leer del gestor, así que el problema se desplaza.
- **Sin credenciales de larga vida:** el CI se autentica con su identidad de workload (OIDC de GitHub Actions hacia un rol de AWS con trust acotado al repo y la rama) y recibe credenciales temporales. No hay secreto que robar ni rotar. Para la base, autenticación por identidad (IAM auth o similar) cuando el motor la soporta.
- **Recomendación esperable:** OIDC para el acceso del CI a la nube, gestor de secretos para lo que no admite identidad federada, y rotar ya las credenciales actuales si estuvieron en variables de CI accesibles por muchos.
- **L3:** distingue las tres opciones por lo que resuelven (exposición, rotación, existencia del secreto). **L4:** identifica que el gestor desplaza el problema al "secreto para leer secretos", propone federación de identidad con trust acotado (repo, rama, environment) y lo conecta con el blast radius del deploy.

## Recursos

- Adam Shostack, *Threat Modeling: Designing for Security* (Wiley).
- Heather Adkins et al., *Building Secure and Reliable Systems* (O'Reilly, disponible gratis en sre.google).
- OWASP Top 10 y OWASP Top 10 for LLM Applications (owasp.org).
- NIST SP 800-207, *Zero Trust Architecture*.

## Vehículos tecnológicos

AWS IAM, AWS Secrets Manager, HashiCorp Vault, OIDC para CI, Snowflake RBAC y masking policies, gitleaks o trufflehog para detección de secretos, OpenLineage.
