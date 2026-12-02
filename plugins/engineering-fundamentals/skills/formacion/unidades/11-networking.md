---
id: 11
titulo: Networking Fundamentals
modulo: III — Computer Systems
track: core
prerrequisitos: [09]
curada: true
---

# 11 · Networking Fundamentals

## Por qué importa en la era de la IA

Cuando dos servicios no se hablan, la IA tiende a proponer cambios de código o de configuración al azar ("subí el timeout", "agregá un retry"). El diagnóstico real requiere ubicar en qué capa falla la comunicación: DNS, conexión TCP, handshake TLS, proxy o la aplicación. Ese razonamiento por capas no se delega bien si no se tiene.

## Temas

- TCP/IP, UDP y DNS.
- HTTP y TLS.
- Sockets y conexiones.
- Latency, bandwidth y throughput.
- Load balancing.
- Proxies.
- Timeouts y connection pooling.

## Criterio de skip (L3)

Puede diagnosticar un problema de comunicación entre dos servicios y distinguir sus posibles causas.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Ante un error de red, no distingue entre "no resuelve el nombre", "no conecta" y "conecta pero tarda". |
| L1 | Explica qué hacen DNS, TCP, TLS y HTTP en una request típica y en qué orden; distingue latencia de ancho de banda. |
| L2 | Usa `curl`, `ping`, `dig` o `nc` para probar conectividad, pero necesita ayuda para interpretar el resultado o elegir qué probar. |
| L3 | Dado un síntoma (connection refused, timeout de conexión, timeout de lectura, error de certificado, 502 de un proxy), lo ubica en una capa, enumera las causas probables y diseña la secuencia de pruebas que las discrimina. |
| L4 | Razona configuración de timeouts, reintentos y pools en una cadena de servicios (cliente → LB → proxy → servicio → base), anticipa efectos como reintentos en cascada o agotamiento del pool, y elige entre balanceo L4 y L7 según el caso. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué pasa, en orden, desde que un cliente hace `GET https://api.ejemplo.com/datos` hasta que recibe la respuesta?
   - *Buscar:* resolución DNS, handshake TCP, handshake TLS (verificación de certificado), request HTTP, respuesta. Bonus: reutilización de conexión (keep-alive) evita repetir los primeros pasos.
2. **(L1)** ¿Cuál es la diferencia entre latencia y ancho de banda? ¿Cuál domina al mandar 1.000 requests chicas en serie?
   - *Buscar:* latencia = tiempo de ida y vuelta; ancho de banda = volumen por unidad de tiempo. Con requests chicas en serie domina la latencia (1.000 × RTT).
3. **(L2)** ¿Qué diferencia hay entre "connection refused" y "connection timed out"?
   - *Buscar:* refused = el host respondió con RST, nada escucha en ese puerto (o lo rechaza activamente); timeout = no hubo respuesta, típicamente un firewall/security group que descarta paquetes, host caído o ruta inexistente.
4. **(L3)** Un servicio llama a otro y ~1% de las requests tarda exactamente 5 segundos más que el resto. ¿Qué sospechás?
   - *Buscar:* un número redondo sugiere un timeout o reintento fijo: típicamente timeout de DNS (5 s es el default del resolver en Linux), un retry de SYN o un timeout de un pool. Verificar separando tiempos (`curl -w`) y mirando la config del resolver.
5. **(L3)** Detrás de un load balancer, un servicio devuelve 502 de forma intermitente justo después de períodos sin tráfico. ¿Hipótesis?
   - *Buscar:* el idle timeout del backend es menor que el del LB/proxy: el backend cierra conexiones keep-alive que el LB todavía cree vivas. Fix: el keep-alive timeout del backend tiene que ser mayor que el idle timeout del LB.
6. **(L4)** En una cadena cliente → servicio A → servicio B, ¿cómo configurás timeouts y reintentos?
   - *Buscar:* timeouts decrecientes hacia adentro (A espera menos de lo que espera el cliente); reintentos en una sola capa para no multiplicarlos; reintentar solo operaciones idempotentes; presupuesto de tiempo (deadline) propagado.

## Ejercicios

### E1 — Reasoning: leer los tiempos de una request [sin IA]

Una request a un servicio externo, medida con `curl -w`, devuelve:

```text
dns=0.252 connect=0.293 tls=0.385 ttfb=0.912 total=0.958
```

(`curl -o /dev/null -s -w 'dns=%{time_namelookup} connect=%{time_connect} tls=%{time_appconnect} ttfb=%{time_starttransfer} total=%{time_total}\n' <url>`)

**Preguntas:** ¿cuánto dura cada fase? ¿Cuál es el RTT aproximado al servidor? ¿Qué te llama la atención? ¿Cuánto esperás que tarde una segunda request por la misma conexión?

#### Clave

- Los tiempos son **acumulativos** desde el inicio. Fases: DNS 252 ms; TCP 41 ms (0,293 − 0,252); TLS 92 ms (0,385 − 0,293); desde el fin del handshake hasta el primer byte 527 ms (0,912 − 0,385); transferencia 46 ms (0,958 − 0,912).
- El handshake TCP cuesta 1 RTT → RTT ≈ 40 ms. El TLS de ~92 ms (~2 RTT) es compatible con un handshake completo de TLS 1.2; TLS 1.3 completo cuesta ~1 RTT. No se puede afirmar la versión sin mirarla (`curl -v`).
- Lo anómalo: DNS de 252 ms, unas 6 veces el RTT (cache miss, resolver lento o lejano, o algún reintento). Y el servidor: de los 527 ms, ~1 RTT es ida y vuelta de la request, así que ~490 ms son procesamiento.
- Segunda request reutilizando la conexión: no paga DNS, TCP ni TLS → ~527 + 46 ≈ 570 ms. El procesamiento del servidor pasa a dominar.
- **L3:** descompone bien (entiende que es acumulativo) y estima el RTT. **L4:** separa qué parte es red y qué parte es servidor, y propone qué atacar y cómo verificarlo (cache de DNS, keep-alive, versión de TLS, perfil del servidor).

**Repregunta:** si el cliente cierra la conexión después de cada request pero el DNS queda cacheado, ¿cuánto tarda la segunda? → **Esperado:** ~706 ms (0,958 − 0,252): no paga DNS pero sí TCP (41 ms) y TLS (92 ms) de nuevo, más servidor y transferencia. TLS puede bajar con session resumption. Separa qué fases se ahorran con cache de DNS y cuáles solo con reutilizar la conexión.

### E2 — Diagnosis: no conecta a la base [sin IA]

Un servicio nuevo no puede conectarse a una base de datos. Dar estos síntomas por separado y pedir, para cada uno, causa probable y la próxima prueba:

1. `could not translate host name "db.interno" to address`
2. `Connection refused` al puerto 5432
3. La conexión queda colgada 30 s y falla con timeout
4. `SSL error: certificate verify failed`

#### Clave

1. **DNS:** el nombre no resuelve (nombre mal escrito, zona privada no visible desde esa red, resolver equivocado). Prueba: `dig db.interno` o `nslookup` desde el mismo host o contenedor, y mirar `/etc/resolv.conf`.
2. **Llega al host pero nada escucha en ese puerto, o lo rechaza activamente** (RST). La red funciona. Prueba: confirmar el puerto y que el proceso esté escuchando (`nc -vz host 5432`, `ss -ltn` en el servidor).
3. **Los paquetes se descartan en el camino:** security group, firewall, NACL o ruta inexistente. Que no haya respuesta (en vez de un RST) es la señal. Prueba: revisar reglas de entrada del destino y de salida del origen, y probar `nc` desde otra subred.
4. **TLS:** CA no confiable en el cliente, el hostname no coincide con el certificado, o un proxy con inspección TLS re-firma el tráfico. Prueba: `openssl s_client -connect host:5432 -starttls postgres` para ver la cadena y el emisor.
- **L3:** las cuatro causas correctas, y cada prueba discrimina entre causas en vez de "reintentar". **L4:** ordena las pruebas por capa (DNS → TCP → TLS → aplicación) y explica por qué *refused* descarta un problema de firewall que descarta paquetes.

**Repregunta:** en el síntoma 3, `nc -vz db.interno 5432` desde el mismo host conecta al instante, pero la aplicación sigue dando timeout. ¿Qué cambia en tu hipótesis? → **Esperado:** el firewall entre ese host y ese destino queda descartado. Hay que buscar qué hace distinto la aplicación: otro destino (otra variable de entorno, resuelve a IPv6 u otra IP), otro namespace de red (contenedor con otra subred o security group), o un timeout de una capa superior (pool de conexiones agotado, proxy, negociación TLS).

### E3 — Implementation: un cliente que nunca queda colgado

En el sandbox, levantar un servidor que acepta conexiones y nunca responde:

```python
import socket
srv = socket.socket()
srv.bind(("127.0.0.1", 8081)); srv.listen(16)
conns = []
while True:
    c, _ = srv.accept(); conns.append(c)   # acepta y no contesta nunca
```

Escribir un cliente HTTP (`requests` o `httpx`) que: (a) nunca quede colgado, (b) distinga en el error "conexión rechazada" de "timeout", (c) reintente solo requests GET, con backoff y jitter, como máximo 3 intentos y con un deadline total de 5 s. Probarlo contra este servidor y contra un puerto cerrado. Se puede usar IA.

#### Clave

- Verificado en el sandbox con `requests`: **sin `timeout` la llamada queda colgada indefinidamente** (seguía bloqueada a los 4 s; `requests` no tiene timeout por defecto). Con `timeout=(1, 2)` falla con `ReadTimeout` a los ~2 s. Contra un puerto cerrado falla con `ConnectionError` ("Connection refused") en ~1 ms.
- Solución de referencia: timeouts explícitos `(connect, read)`; en cada intento, `timeout = min(por_intento, deadline_restante)`; capturar `ConnectTimeout`, `ReadTimeout` y `ConnectionError` por separado; backoff `base * 2**intento` con jitter aleatorio; no reintentar métodos no idempotentes.
- Tests: uno por caso (colgado → timeout dentro del deadline; cerrado → error inmediato y distinguible; el total nunca supera 5 s).
- El timeout de *connect* no se reproduce de forma confiable en local: aparece cuando un firewall descarta el SYN (síntoma 3 de E2).
- **L3:** timeouts explícitos, errores distinguidos y tests que lo demuestran. **L4:** deadline global en vez de timeout por intento, explica por qué no reintentar un POST sin idempotency key, y distingue *connect timeout* de *read timeout* en términos de qué pasó en la red.

### E4 — Defense: timeouts y reintentos en una cadena de servicios

Cadena cliente → A → B → C. Cada capa hace hasta 3 intentos (el original más 2 reintentos) con un timeout de 10 s por intento. C se degrada y no responde nada.

**Preguntas:** ¿cuántas requests recibe C por cada request del cliente? ¿Qué pasa con la latencia y con el trabajo que siguen haciendo las capas internas? ¿Qué configuración proponés?

#### Clave

- **Supuestos del cálculo:** reintentan 3 capas (el cliente hacia A, A hacia B y B hacia C) con 3 intentos totales cada una (el original más 2 reintentos). La cuenta general es intentos por capa elevado a la cantidad de capas que reintentan; la unidad 20 usa 4 intentos por capa y por eso llega a 64.
- **Amplificación:** 3 × 3 × 3 = 27 requests a C por request original. Justo cuando C está degradado, recibe 27 veces más carga.
- **Latencia y trabajo desperdiciado:** B tarda hasta 30 s en fallar (3 × 10 s), pero A abandona cada llamada a B a los 10 s y reintenta, mientras B sigue trabajando para un llamador que ya se fue. El cliente espera hasta 30 s en su propia capa.
- Una buena respuesta cubre:
  - reintentar en **una sola capa**;
  - **deadline propagado** (cada capa recibe el tiempo restante y no empieza trabajo que no puede terminar), con timeouts decrecientes hacia adentro;
  - **backoff con jitter**;
  - **presupuesto de reintentos** (por ejemplo, que los reintentos no superen un porcentaje de las requests);
  - **circuit breaker** hacia C;
  - reintentar solo operaciones idempotentes.
- **L3:** calcula 27, identifica el trabajo huérfano y propone reintentos en una capa y timeouts decrecientes. **L4:** agrega presupuesto de reintentos, cancelación y deadline propagado, y explica cómo esto convierte una degradación de C en una falla en cascada.

## Recursos

- Ilya Grigorik, *High Performance Browser Networking* (libre online).
- James F. Kurose y Keith W. Ross, *Computer Networking: A Top-Down Approach*.
- Documentación de `curl`, opción `--write-out`.
- Brendan Gregg, *Systems Performance: Enterprise and the Cloud* (2.ª edición).

## Vehículos tecnológicos

`curl`, `dig`, `nc`, `tcpdump`/Wireshark, AWS VPC (security groups, NACLs, Route 53), load balancers (ALB/NLB), Nginx/Envoy como proxies, clientes HTTP con pool (`requests`, `httpx`), drivers de bases de datos.
