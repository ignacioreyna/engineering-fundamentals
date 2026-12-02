---
id: 21
titulo: Infrastructure & Runtime Abstractions
modulo: VI — Infrastructure & Platform Engineering
track: data-platform
prerrequisitos: [9, 11]
curada: true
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

### E1 — Reasoning: elegir el modelo de ejecución [sin IA]

Para cada workload, elegir VM, contenedor orquestado (ECS, Kubernetes) o función serverless (Lambda), y justificar con criterios operativos:

1. API interna con tráfico constante de 200 req/s todo el día y latencia p99 objetivo de 50 ms.
2. Procesar un archivo que llega a un bucket unas 20 veces por día; cada procesamiento tarda 30 segundos y usa 1 GB de RAM.
3. Job nocturno que tarda 2 horas y necesita 60 GB de RAM.
4. Base de datos transaccional de un servicio, con escrituras constantes.

#### Clave

- **1 → contenedor orquestado** (o VM). Carga constante: no hay ociosidad que aprovechar, y una función paga cold starts y suele salir más cara a uso sostenido. Con contenedores se dimensiona por réplicas y se mide p99 directamente. Una función con concurrencia aprovisionada es defendible, pero hay que justificarla.
- **2 → función.** Esporádico, corto y disparado por evento: se paga solo lo que corre y no hay servidor ocioso 23,9 horas por día. Un cold start de segundos no importa en un proceso de 30 s.
- **3 → contenedor batch o VM.** Lambda queda descartada por dos límites documentados: 15 minutos máximo por invocación y 10 GB máximo de memoria. Un job en ECS/AWS Batch/Kubernetes o una VM que se prende y se apaga.
- **4 → servicio gestionado** (RDS, Cloud SQL) **o VM con disco persistente.** Lo determinante es el estado: un contenedor con filesystem efímero pierde los datos al reiniciarse. Correrla en Kubernetes exige volúmenes persistentes y operar backups, failover y upgrades.
- **L3:** las cuatro con un criterio explícito (duración, estado, perfil de carga, latencia), y en el 3 nombra el límite que descarta la función. **L4:** agrega costo de operación (quién parchea, quién hace upgrades) y cuándo cambiaría la decisión (por ejemplo, el 1 pasa a función si el tráfico fuera esporádico).

**Repregunta:** el workload 2 pasa a llegar de forma sostenida (cientos de archivos por hora) y cada procesamiento tarda 14 minutos. ¿Sigue siendo función? → **Esperado:** no. Queda a un minuto del límite de 15 min, así que cualquier archivo más grande falla, y la carga sostenida elimina la ventaja de pagar solo lo que corre. Un worker en contenedor consumiendo de una cola. Cambian dos criterios (duración y perfil de carga), no la tecnología.

### E2 — Diagnosis: worker de un archivo diario

Un worker procesa un archivo diario de clientes (unos 2 GB en CSV). Desde hace una semana el archivo del día no se termina de procesar nunca. Esto es lo que hay:

```dockerfile
FROM python:latest
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
ENV SNOWFLAKE_PASSWORD=Sup3rS3creto2026
CMD ["python", "worker.py"]
```

```yaml
# fragmento del Deployment
containers:
  - name: worker
    image: registry.interno/worker:latest
    resources:
      requests: { memory: "256Mi", cpu: "250m" }
      limits:   { memory: "512Mi", cpu: "1" }
```

```python
# worker.py (resumen)
df = pd.read_csv(ruta_archivo)              # carga el archivo completo en memoria
ultimo = leer_checkpoint("/app/state/checkpoint.json")
for i, fila in df.iloc[ultimo:].iterrows():
    procesar(fila)
    if i % 10_000 == 0:
        guardar_checkpoint("/app/state/checkpoint.json", i)
```

```text
$ kubectl describe pod worker-7d9f8-x2k4q
    Last State:     Terminated
      Reason:       OOMKilled
      Exit Code:    137
    Restart Count:  41
```

**Pregunta:** ¿por qué no termina nunca? Listá todos los problemas que veas, de más a menos grave.

#### Clave

- **Causa del síntoma:** `pd.read_csv` carga todo el archivo; un CSV de 2 GB ocupa en un DataFrame bastante más que 512 MiB, así que el proceso supera el límite de memoria del contenedor y el kernel lo mata (`OOMKilled`, exit code 137 = 128 + 9, SIGKILL). El orquestador lo reinicia, vuelve a cargar todo y muere de nuevo: 41 reinicios.
- **Por qué no avanza ni siquiera de a poco:** el checkpoint se guarda en `/app/state/`, que es el filesystem del contenedor. Al reiniciarse el contenedor ese archivo desaparece, así que cada intento arranca de cero. El checkpoint da una falsa sensación de que se puede retomar. Además, como la carga completa ocurre antes del loop, aunque el checkpoint persistiera el proceso moriría antes de llegar a usarlo.
- **Fixes del problema principal:** procesar en chunks (`read_csv(chunksize=...)` o un motor que no cargue todo), checkpoint en almacenamiento persistente (volumen, base de datos, object storage), y un límite de memoria basado en una medición real del consumo.
- **Otros problemas:**
  - Contraseña en `ENV` del Dockerfile: queda horneada en una capa de la imagen; cualquiera con permiso de pull la lee con `docker history` o `docker inspect`. Va en un gestor de secretos inyectado en runtime.
  - `python:latest` e imagen `:latest`: builds no reproducibles; un cambio de versión de Python entra sin que nadie lo decida, y no se sabe qué versión corre en el cluster.
  - `COPY . .` antes de `pip install`: cualquier cambio de código invalida la caché de dependencias, y sin `.dockerignore` puede copiar `.git` o archivos `.env` a la imagen.
  - Corre como root (no hay `USER`).
- **L3:** encuentra el OOMKill y el checkpoint efímero, y explica por qué juntos producen un loop sin progreso. **L4:** además encuentra el secreto en la imagen y los tags `latest`, y prioriza: primero el loop (impacto en el negocio), después el secreto (que hay que rotar, porque ya está expuesto en el registry).

**Repregunta:** se sube el límite a 8 GiB y el proceso ya no se queda sin memoria, pero una vez por día muere por otra causa a mitad del archivo. ¿Retoma desde el checkpoint? → **Esperado:** no. Cada reinicio crea un contenedor nuevo con la capa escribible vacía, así que `/app/state/checkpoint.json` desaparece y arranca de cero. Un `emptyDir` sobreviviría a reinicios del contenedor pero no a que el pod se reprograme en otro nodo; para retomar de verdad hace falta almacenamiento persistente (volumen, base, object storage).

### E3 — Implementation: Terraform con el provider local

En el sandbox, con Terraform y el provider `hashicorp/local` (no hace falta nube):

```hcl
terraform {
  required_providers {
    local = { source = "hashicorp/local", version = "~> 2.5" }
  }
}

variable "env" {
  default = "dev"
}

resource "local_file" "config" {
  filename = "${path.module}/out/app.conf"
  content  = "env=${var.env}\nlog_level=info\n"
}

resource "local_file" "readme" {
  filename = "${path.module}/out/README.txt"
  content  = "Generado por Terraform. No editar a mano.\n"
}
```

1. `terraform init` y `terraform apply`.
2. Simular cambios manuales: agregar una línea a `out/app.conf` y borrar `out/README.txt`. Antes de correr `terraform plan`, predecir qué va a decir.
3. `terraform apply` para volver al estado declarado. Después correr `terraform plan -var env=prod` y predecir de nuevo.
4. Crear a mano `out/extra.txt` y correr `terraform plan`.

Se puede usar IA para escribir el código; lo que se evalúa es la predicción y la lectura del plan.

#### Clave

Verificado con Terraform 1.2.4 y `hashicorp/local` 2.9.1:

- **Paso 2:** el plan dice que **los dos recursos van a crearse** (`will be created`, `Plan: 2 to add`), no que `config` se actualiza. El provider, al refrescar, compara el contenido del archivo con el del state; si difiere (o el archivo no existe) considera que el recurso ya no existe y lo planifica de nuevo. El plan no muestra la línea agregada a mano: esa edición se pierde en silencio con el próximo apply.
- **Paso 3:** `local_file.config must be replaced`, con `content ... # forces replacement` y `Plan: 1 to add, 0 to change, 1 to destroy`. En este provider todo cambio de contenido es destroy + create.
- **Paso 4:** `No changes`. Terraform solo ve lo que está en el state; un recurso creado a mano por fuera queda invisible.
- **Lo que se espera que la persona extraiga:** el state es la fuente de verdad de Terraform, no el mundo real; el drift se detecta al refrescar y la herramienta lo resuelve imponiendo lo declarado; lo que está por fuera del state no se gestiona. Que algo aparezca como "replace" o "create" en vez de "update" depende del provider y del atributo: en recursos reales (una base, un bucket) un "must be replaced" puede significar perder datos, y por eso hay que leer el plan, no solo correr apply.
- **L3:** predice correctamente al menos los pasos 2 y 4 y explica el rol del state. **L4:** propone cómo se gestiona en un equipo: plan en CI en cada PR, detección periódica de drift, `terraform import` para adoptar recursos creados a mano, y por qué `lifecycle { ignore_changes }` es una herramienta con costo (oculta drift).

### E4 — Defense: migrar de VMs a Kubernetes

Un equipo de 5 personas tiene 6 servicios en VMs configuradas a mano. Los deploys son manuales por SSH, tardan una hora y fallan seguido. Alguien propone migrar todo a un cluster de Kubernetes propio. Defendé a favor o en contra, y qué tendría que pasar antes.

#### Clave

Puntos que una buena respuesta cubre:

- **Qué problema se resuelve:** el dolor descrito son deploys manuales, lentos y frágiles. Eso se resuelve con builds reproducibles (imágenes), deploys automatizados e IaC; Kubernetes es una forma de lograrlo, no la única.
- **Alternativas intermedias:** contenedores sobre un servicio gestionado (ECS/Fargate, Cloud Run) o un Kubernetes gestionado (EKS, GKE) en lugar de uno propio; o incluso IaC y un pipeline de deploy sobre las VMs actuales.
- **Costo de operar Kubernetes:** upgrades del cluster, networking, ingress, seguridad, observabilidad. Para 5 personas y 6 servicios, operar un cluster propio puede consumir una parte relevante del equipo.
- **Prerrequisitos:** servicios stateless o con el estado afuera, configuración externalizada, health checks, logs a stdout, métricas. Sin eso, la migración traslada los problemas.
- **Cómo validar:** migrar un servicio primero, medir tiempo y tasa de fallas de deploy antes y después.
- **L3:** distingue el problema (deploys) de la solución propuesta y nombra al menos una alternativa y los prerrequisitos. **L4:** compara costo de operación contra beneficio para este tamaño de equipo, propone un camino incremental y dice qué evidencia cambiaría la decisión (por ejemplo, crecer a 30 servicios o necesitar bin-packing de recursos caros).

## Recursos

- Brendan Burns, Joe Beda, Kelsey Hightower y Lachlan Evenson, *Kubernetes: Up and Running* (O'Reilly).
- Kief Morris, *Infrastructure as Code* (O'Reilly).
- Abhishek Verma et al., "Large-scale cluster management at Google with Borg" (EuroSys 2015).
- Brendan Burns et al., "Borg, Omega, and Kubernetes" (ACM Queue, 2016).
- Alexandru Agache et al., "Firecracker: Lightweight Virtualization for Serverless Applications" (NSDI 2020).

## Vehículos tecnológicos

Docker, Kubernetes, AWS ECS/Fargate, AWS Lambda, Terraform, Pulumi, Firecracker, KVM.
