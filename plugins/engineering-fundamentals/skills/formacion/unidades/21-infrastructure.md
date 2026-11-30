---
id: 21
titulo: Infrastructure & Runtime Abstractions
modulo: VI — Infrastructure & Platform Engineering
track: data-platform
prerrequisitos: [9, 11]
curada: false
---

# 21 · Infrastructure & Runtime Abstractions

## Por qué importa en la era de la IA

Una IA escribe un Dockerfile, un manifiesto de Kubernetes o un módulo de Terraform en segundos. Elegir si ese workload debería correr en un contenedor, en una función serverless o en una VM, y entender qué se rompe en cada caso (cold starts, límites de memoria, estado local que desaparece), sigue siendo trabajo de quien firma el cambio.

## Temas

- Bare metal.
- Virtualización.
- Containers.
- Resource isolation.
- Orchestration.
- Serverless computing.
- Infrastructure as Code.
- Declarative infrastructure.

## Criterio de skip (L3)

Puede elegir un modelo de ejecución apropiado para un workload y justificar sus implicancias operativas.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | No distingue una VM de un contenedor; usa la infraestructura que ya existe sin preguntar por qué. |
| L1 | Explica qué virtualiza una VM y qué aísla un contenedor (namespaces, cgroups), qué es serverless e IaC declarativo. |
| L2 | Containeriza una app o escribe IaC con ayuda, pero no anticipa límites de recursos, estado efímero ni drift. |
| L3 | Elige entre VM, contenedor orquestado y serverless para un workload concreto y justifica con duración, estado, perfil de carga, costo y operación; diagnostica un OOMKill o un cold start a partir de sus síntomas. |
| L4 | Evalúa trade-offs de plataforma (operar Kubernetes vs. servicios gestionados), diseña cómo se gestiona el estado de IaC entre equipos y explica qué garantías da (y no da) el aislamiento de cada modelo. |

## Preguntas de diagnóstico

1. **(L1)** ¿Qué diferencia hay entre una VM y un contenedor en términos de qué se comparte con el host?
   - *Buscar:* la VM virtualiza hardware y corre su propio kernel; el contenedor comparte el kernel del host y se aísla con namespaces y cgroups.
2. **(L2)** ¿Qué significa que Terraform sea declarativo? ¿Qué es el state y por qué importa?
   - *Buscar:* se describe el estado deseado y la herramienta calcula el plan; el state mapea recursos declarados a recursos reales; si diverge (drift, cambios manuales) el plan puede destruir o ignorar cosas.
3. **(L3)** Un contenedor se reinicia cada tanto con exit code 137. ¿Qué pasa y cómo lo investigás?
   - *Buscar:* 137 = SIGKILL (128 + 9), típicamente OOMKill por superar el límite de memoria del cgroup. Revisar eventos del orquestador, uso de memoria vs. límite, y si la app conoce el límite del contenedor (por ejemplo, el heap de la JVM).
4. **(L3)** ¿Correrías un job de transformación de 40 minutos en una Lambda? ¿Por qué?
   - *Buscar:* no; Lambda tiene un máximo de 15 minutos por invocación. Alternativas: contenedor en ECS/Batch/Kubernetes, o partir el trabajo en pasos orquestados. Matiz: costo y cold start no son el problema principal acá.
5. **(L4)** ¿Cuándo no conviene Kubernetes?
   - *Buscar:* equipo chico sin capacidad de operarlo, workloads que encajan en servicios gestionados, pocos servicios; el costo operativo (upgrades, networking, seguridad) supera el beneficio. Lo que da: bin-packing, API uniforme, ecosistema.
6. **(L4)** Dos equipos comparten un mismo state de Terraform. ¿Qué problemas aparecen y cómo los resolverías?
   - *Buscar:* locks que bloquean, blast radius de un apply, permisos amplios; separar states por dominio/ciclo de vida, outputs/remote state o data sources para dependencias, módulos versionados.

## Ejercicios

### E1 — Reasoning: elegir el modelo de ejecución

Para cada workload, elegir VM, contenedor orquestado o serverless (función), y justificar:

1. API interna con tráfico constante de 200 req/s y latencia p99 objetivo de 50 ms.
2. Procesar un archivo que llega a S3 unas 20 veces por día, cada uno tarda 30 segundos.
3. Job nocturno de 2 horas que necesita 60 GB de RAM.
4. Base de datos de un servicio con escrituras constantes.

**Qué buscar:** criterio explícito (duración, estado, perfil de carga, latencia, costo, operación). 1: contenedor (carga constante, sin cold start). 2: función (esporádico, corto). 3: contenedor o VM batch (duración > 15 min, memoria alta). 4: servicio gestionado o VM con disco persistente; serverless solo si la oferta gestionada lo soporta. Penalizar respuestas sin justificación operativa.

### E2 — Diagnosis: el contenedor que muere

Generar en el sandbox un script Python que vaya acumulando memoria (por ejemplo, agrega 50 MB por segundo a una lista) y correrlo en Docker con `--memory=256m`. Pedir a la persona que, sin leer el script, explique por qué muere y con qué código de salida, usando solo `docker inspect`, `docker stats` y `echo $?`.

**Qué buscar:** encuentra `OOMKilled: true` y exit code 137 en `docker inspect`, ve el crecimiento en `docker stats`, y distingue "la app tiene un leak" de "el límite es bajo para la carga real". Si no hay Docker disponible, hacerlo como ejercicio de razonamiento con salidas de `docker inspect` provistas.

### E3 — Implementation: infraestructura declarativa

Con Terraform (provider `local` o `random`, sin nube) o con Docker Compose: declarar un entorno con dos servicios y un volumen. Luego hacer un cambio manual por fuera de la herramienta (borrar un archivo, cambiar una variable) y correr `plan`.

**Qué buscar:** entiende el ciclo plan/apply, interpreta el drift en el plan y explica qué haría la herramienta. Se puede usar IA para escribir el código; se evalúa la lectura del plan.

### E4 — Defense: migrar de VMs a contenedores

Un equipo tiene 6 servicios en VMs administradas a mano y quiere pasarlos a Kubernetes. Defendé a favor o en contra, y qué tendría que pasar antes.

**Qué buscar:** pregunta qué problema se quiere resolver (deploys, escalado, costo, homogeneidad); considera alternativas intermedias (contenedores en un servicio gestionado tipo ECS/Cloud Run, IaC sobre las VMs actuales); identifica prerrequisitos (apps stateless, health checks, configuración externa, observabilidad). L4 si incluye costo de operación y capacidades del equipo.

## Recursos

- Brendan Burns, Joe Beda, Kelsey Hightower y Lachlan Evenson, *Kubernetes: Up and Running* (O'Reilly).
- Kief Morris, *Infrastructure as Code* (O'Reilly).
- Abhishek Verma et al., "Large-scale cluster management at Google with Borg" (EuroSys 2015).
- Brendan Burns et al., "Borg, Omega, and Kubernetes" (ACM Queue, 2016).
- Alexandru Agache et al., "Firecracker: Lightweight Virtualization for Serverless Applications" (NSDI 2020).

## Vehículos tecnológicos

Docker, Kubernetes, AWS ECS/Fargate, AWS Lambda, Terraform, Pulumi, Firecracker, KVM.
