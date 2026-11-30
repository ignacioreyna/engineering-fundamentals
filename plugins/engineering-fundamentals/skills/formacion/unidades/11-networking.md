---
id: 11
titulo: Networking Fundamentals
modulo: III — Computer Systems
track: core
prerrequisitos: [09]
curada: false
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

### E1 — Reasoning: desarmar una request

Pedir que prediga qué parte del tiempo total se va en DNS, conexión TCP, TLS y respuesta para una request a un sitio externo, y después medirlo en el sandbox con:

```bash
curl -o /dev/null -s -w 'dns=%{time_namelookup} connect=%{time_connect} tls=%{time_appconnect} ttfb=%{time_starttransfer} total=%{time_total}\n' https://example.com
```

Repetir con la misma conexión reutilizada (dos URLs en el mismo comando de `curl`) y comparar.

- *Qué buscar:* entiende que los tiempos son acumulativos desde el inicio; explica por qué la segunda request no paga DNS/TCP/TLS.

### E2 — Diagnosis: no conecta a la base [sin IA]

Un servicio nuevo en un cluster no puede conectarse a una base de datos. Dar estos síntomas por separado y pedir, para cada uno, causa probable y próxima prueba:

1. `could not translate host name "db.interno" to address`
2. `Connection refused` al puerto 5432
3. La conexión queda colgada 30 s y falla con timeout
4. `SSL error: certificate verify failed`

- *Qué buscar:* (1) DNS: nombre mal o resolver equivocado, probar con `dig`/`nslookup`; (2) llega al host pero nada escucha o el puerto está mal; (3) firewall/security group/ruta descarta paquetes; (4) CA no confiable, hostname que no coincide o proxy con inspección TLS. Cada prueba tiene que discriminar entre causas.

### E3 — Implementation: connection pooling

En el sandbox, escribir un cliente que haga 200 requests HTTP a un mismo host: primero abriendo una conexión nueva por request y después con una sesión que reutiliza conexiones (`requests.Session` o `httpx.Client`). Medir tiempos. Se puede usar IA.

- *Qué buscar:* cuantifica la diferencia y la atribuye a handshakes evitados; sabe qué pasa si el pool es más chico que la concurrencia (espera por conexión libre).

### E4 — Defense: retries en cascada

Tres servicios en cadena, cada uno con 3 reintentos y timeout de 10 s. El servicio del fondo se degrada. Pedir que calcule cuántas requests le llegan al fondo por cada request original en el peor caso y que proponga otra configuración.

- *Qué buscar:* 3 intentos por capa → 3³ = 27 requests al fondo; latencia del peor caso que supera el timeout del cliente; reintentos en una sola capa, backoff con jitter, circuit breaker, deadlines.

## Recursos

- Ilya Grigorik, *High Performance Browser Networking* (libre online).
- James F. Kurose y Keith W. Ross, *Computer Networking: A Top-Down Approach*.
- Documentación de `curl`, opción `--write-out`.
- Brendan Gregg, *Systems Performance: Enterprise and the Cloud* (2.ª edición).

## Vehículos tecnológicos

`curl`, `dig`, `nc`, `tcpdump`/Wireshark, AWS VPC (security groups, NACLs, Route 53), load balancers (ALB/NLB), Nginx/Envoy como proxies, clientes HTTP con pool (`requests`, `httpx`), drivers de bases de datos.
