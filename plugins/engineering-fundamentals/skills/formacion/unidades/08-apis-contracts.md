---
id: 8
titulo: Interfaces, APIs & Contracts
modulo: II — Software Engineering
track: core
prerrequisitos: [5]
curada: true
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

### E1 — Reasoning: cambios en el contrato de `POST /payments` [sin IA]

Una API expone `POST /payments`, que devuelve el pago creado. Entre v1 y v2 cambió lo siguiente:

1. Response: se agrega el campo `created_at`.
2. Request: se agrega el campo obligatorio `currency`.
3. Request: se agrega el campo opcional `notes`.
4. Response: el enum `status` (`pending`, `approved`, `rejected`) suma el valor `refunded`.
5. Response: `amount` pasa de número en centavos (`1050`) a string en pesos (`"10.50"`).
6. Response: se elimina el campo `legacy_id`.

Para cada cambio: ¿es compatible o incompatible para los clientes existentes? ¿Bajo qué supuesto?

#### Clave

1. Compatible si el cliente ignora campos desconocidos (tolerant reader). Rompe a clientes que validan la respuesta contra un esquema estricto (`additionalProperties: false`).
2. Incompatible: los clientes existentes no lo mandan. La versión compatible es hacerlo opcional con un default.
3. Compatible.
4. El esquema sigue validando, pero rompe a clientes con un `switch` exhaustivo o que mapean el enum a un tipo cerrado. Compatibilidad sintáctica no es compatibilidad semántica.
5. Incompatible: cambia el tipo y además la unidad.
6. Incompatible para quien lo lee, inocuo para quien no. Antes de sacarlo hay que saber quién lo usa (métricas, logs de acceso).

Regla general: en requests, agregar algo obligatorio rompe y agregar algo opcional no; en responses, quitar o cambiar rompe y agregar casi nunca.

- **L3:** clasifica bien 2, 3, 5 y 6, y razona requests y responses por separado.
- **L4:** detecta los matices de 1 y 4, y propone cómo hacer cada cambio de forma compatible.

**Repregunta:** si el enum que suma un valor estuviera en el **request** (por ejemplo, `payment_method` acepta además `crypto`), ¿es compatible para los clientes existentes? ¿Y quitar un valor aceptado? → **Esperado:** sumar un valor aceptado en el request es compatible: los clientes viejos nunca lo mandan y el servidor acepta más. Quitarlo rompe a quien lo usaba. La dirección invierte la regla: en requests rompe restringir lo aceptado; en responses rompe ampliar lo que puede llegar.

### E2 — Diagnosis: cliente con reintentos sobre `create_order`

Pedir que prediga cuántas órdenes quedan creadas **antes** de correrlo, que explique por qué y que lo corrija:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("create table orders (id integer primary key, customer text, amount int)")

calls = {"n": 0}

class Timeout(Exception):
    pass

def create_order(customer, amount):
    """Servidor: inserta y responde. La red pierde las 2 primeras respuestas."""
    db.execute("insert into orders (customer, amount) values (?, ?)", (customer, amount))
    db.commit()
    calls["n"] += 1
    if calls["n"] <= 2:
        raise Timeout("la respuesta no llegó al cliente")
    return {"status": "created"}

def client_create(customer, amount, retries=3):
    for attempt in range(retries):
        try:
            return create_order(customer, amount)
        except Timeout:
            continue
    raise RuntimeError("falló tras reintentos")

print(client_create("ana", 100))
print(db.execute("select count(*) from orders").fetchone()[0])
```

#### Clave

- Quedan **3 órdenes**. El servidor insertó en cada intento; el cliente solo vio timeouts y reintentó. Un timeout no dice que el servidor no procesó: dice que el cliente no sabe qué pasó.
- **Fix:** una clave de idempotencia por intención (no por intento), generada por el cliente antes del primer intento, con restricción única en el servidor. Ante una key repetida, el servidor devuelve el resultado existente en lugar de crear otro. Verificado: con una columna `idempotency_key text unique` y el `IntegrityError` manejado, queda 1 orden.
- **Alternativa:** restricción única sobre una clave de negocio natural (por ejemplo, una referencia externa del pedido), si existe.
- **L3:** explica por qué duplica y propone la key con restricción única.
- **L4:** señala que generar la key dentro del loop de reintentos no arregla nada, y que el servidor tiene que guardar y devolver la respuesta original, no un error, para que el reintento sea transparente.

**Repregunta:** ¿y si la red pierde las 2 primeras *requests* (el servidor nunca las recibe) en vez de las respuestas? → **Esperado:** queda 1 orden (verificado moviendo el `raise` antes del `insert`). El punto es que el cliente ve exactamente el mismo timeout en los dos casos y no puede distinguirlos; por eso la idempotencia se resuelve del lado del servidor y no adivinando en el cliente.

### E3 — Implementation: endpoint idempotente con contrato

IA permitida. Implementar con FastAPI un `POST /orders` que:

- Valide el body con Pydantic: `customer_id`, `amount_cents > 0`, `currency` de 3 letras.
- Exija el header `Idempotency-Key`.
- Con la misma key y el mismo payload, devuelva la misma respuesta sin crear otra orden.
- Con la misma key y otro payload, devuelva un error.
- Tenga el modelo de la API separado del de persistencia.

Escribir los tests que demuestran cada comportamiento.

#### Clave

Implementación de referencia, verificada con `uv run -p 3.12 --with fastapi==0.165.0 --with httpx==0.29.0 --with pytest==9.2.0 pytest` (4 tests pasan):

```python
import hashlib, json
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

class OrderIn(BaseModel):          # contrato de la API
    customer_id: str
    amount_cents: int = Field(gt=0)
    currency: str = Field(min_length=3, max_length=3)

class OrderOut(BaseModel):
    order_id: int
    status: str

ORDERS: dict[int, dict] = {}       # "persistencia", modelo propio
IDEMPOTENCY: dict[str, tuple[str, dict]] = {}

def fingerprint(body: OrderIn) -> str:
    return hashlib.sha256(json.dumps(body.model_dump(), sort_keys=True).encode()).hexdigest()

@app.post("/orders", status_code=201, response_model=OrderOut)
def create_order(body: OrderIn, idempotency_key: str | None = Header(default=None)):
    if not idempotency_key:
        raise HTTPException(400, "Idempotency-Key requerido")
    fp = fingerprint(body)
    if idempotency_key in IDEMPOTENCY:
        stored_fp, response = IDEMPOTENCY[idempotency_key]
        if stored_fp != fp:
            raise HTTPException(422, "Idempotency-Key reutilizada con otro payload")
        return response
    order_id = len(ORDERS) + 1
    ORDERS[order_id] = {"customer": body.customer_id, "amount_cents": body.amount_cents, "currency": body.currency}
    response = {"order_id": order_id, "status": "created"}
    IDEMPOTENCY[idempotency_key] = (fp, response)
    return response
```

```python
from fastapi.testclient import TestClient
from app import app, ORDERS

client = TestClient(app)
BODY = {"customer_id": "c1", "amount_cents": 1000, "currency": "ARS"}

def test_same_key_same_payload_creates_once():
    r1 = client.post("/orders", json=BODY, headers={"Idempotency-Key": "k1"})
    r2 = client.post("/orders", json=BODY, headers={"Idempotency-Key": "k1"})
    assert r1.status_code == r2.status_code == 201
    assert r1.json() == r2.json()
    assert len(ORDERS) == 1

def test_same_key_other_payload_is_rejected():
    client.post("/orders", json=BODY, headers={"Idempotency-Key": "k2"})
    r = client.post("/orders", json={**BODY, "amount_cents": 999}, headers={"Idempotency-Key": "k2"})
    assert r.status_code == 422

def test_missing_key_is_rejected():
    assert client.post("/orders", json=BODY).status_code == 400

def test_invalid_amount_is_rejected():
    r = client.post("/orders", json={**BODY, "amount_cents": 0}, headers={"Idempotency-Key": "k3"})
    assert r.status_code == 422
```

- Códigos: sin key, 400; misma key con otro payload, 422; body inválido, 422 (validación de Pydantic). El draft de IETF sobre el header `Idempotency-Key` sugiere 422 para una key reutilizada con otro payload y 409 para una request repetida mientras la original sigue en proceso.
- **L3:** tests que prueban un solo efecto con dos requests y el rechazo con otro payload.
- **L4:** ve que la referencia tiene una race: dos requests simultáneas con la misma key pueden pasar ambas el `if idempotency_key in IDEMPOTENCY` antes de que alguna guarde. En producción la key se reserva de forma atómica (restricción única en la base, `SET NX` en Redis) antes de procesar, y las keys expiran.

### E4 — Defense: evolución del contrato

Hay que cambiar el campo `monto: float` por `monto: {valor: string, moneda: string}`. La API tiene 12 consumidores. Pedir: por qué tiene sentido el cambio y cómo se hace la transición.

#### Clave

Puntos que una buena respuesta cubre:

- **Por qué:** `float` no representa decimales exactos (`0.1 + 0.2` da `0.30000000000000004` en cualquier lenguaje con IEEE 754) y no dice la moneda. El dinero viaja como entero en la unidad mínima o como decimal en string, con la moneda explícita.
- **No se puede cambiar el tipo del campo existente** sin romper a los 12. Opciones: un campo nuevo (por ejemplo `importe`) en paralelo al viejo, o una versión nueva del endpoint. El campo nuevo es más barato si el resto del contrato no cambia.
- **Convivencia:** durante un período se devuelven ambos campos, consistentes entre sí (con un test que lo garantice).
- **Deprecación:** marcar el campo viejo como deprecated en el contrato (`deprecated: true` en OpenAPI, headers `Deprecation` y `Sunset`), comunicarlo con fecha, y medir quién lo sigue leyendo antes de quitarlo.
- **El proveedor no puede migrar a los consumidores;** puede facilitarlo con changelog, ejemplos o un SDK.
- **L3:** campo nuevo, convivencia y deprecación medida.
- **L4:** decide entre campo nuevo y versión nueva con argumentos de costo, y prevé al consumidor que nunca migra (¿se lo rompe deliberadamente? ¿quién lo decide?).

## Recursos

- Arnaud Lauret, *The Design of Web APIs*.
- Martin Kleppmann, *Designing Data-Intensive Applications* (capítulo sobre encoding y evolución de esquemas).
- RFC 9110 (HTTP Semantics).
- Google API Design Guide (cloud.google.com/apis/design).
- Especificación OpenAPI (spec.openapis.org).
- Hyrum's Law (hyrumslaw.com).

## Vehículos tecnológicos

HTTP/REST, FastAPI, Pydantic, OpenAPI, gRPC y Protocol Buffers, Avro con schema registry, contratos de modelos en dbt.
