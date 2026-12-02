---
id: 29
titulo: LLM Fundamentals
modulo: VIII — AI Engineering & AI-Assisted Development
track: core
prerrequisitos: [02]
curada: true
---

# 29 · LLM Fundamentals

## Por qué importa en la era de la IA

Usar bien un LLM requiere un modelo mental de qué es: un predictor de tokens condicionado por un contexto finito, sin memoria entre llamadas, que produce texto plausible y no necesariamente verdadero. Sin ese modelo mental, se le delegan tareas que no puede garantizar o se desconfía de las que sí resuelve bien.

## Temas

- Tokenization.
- Embeddings.
- Transformers y attention.
- Training vs. inference.
- Context windows.
- Hallucinations.
- Capacidades y limitaciones.
- Determinismo y variabilidad.

## Criterio de skip (L3)

Puede explicar qué tipo de problemas puede resolver confiablemente un LLM y cuáles requieren mecanismos adicionales.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Trata al LLM como una base de conocimiento o un buscador que "sabe" cosas con certeza. |
| L1 | Explica qué es un token, una ventana de contexto, un embedding y por qué un LLM alucina. |
| L2 | Usa un LLM con buenos resultados en tareas comunes, pero no anticipa cuándo va a fallar (aritmética, datos fuera de contexto, información reciente). |
| L3 | Clasifica una tarea según si un LLM la resuelve confiablemente solo, con contexto adicional, con herramientas (ejecución de código, búsqueda) o con verificación externa, y justifica por qué. |
| L4 | Diseña cómo combinar LLM con mecanismos determinísticos según el costo del error, y explica los límites de la variabilidad (temperatura, no determinismo) para reproducibilidad. |

## Preguntas de diagnóstico

1. **(L1)** ¿Por qué un LLM puede inventar una función de una librería que no existe?
   - *Buscar:* genera la continuación más probable dado el contexto, no consulta una fuente; un nombre plausible tiene alta probabilidad aunque no exista.
2. **(L2)** ¿Qué pasa con la información que le diste a un LLM al principio de una conversación muy larga?
   - *Buscar:* contexto finito; si se excede, se trunca o resume; aun dentro del límite, la atención no es uniforme y la información puede "perderse".
3. **(L3)** Clasificá estas tareas por cuánto podés confiar en un LLM solo: (a) resumir un documento que le pasás, (b) sumar 300 montos de una tabla, (c) decir la versión actual de una librería, (d) traducir un mensaje de error a una explicación.
   - *Buscar:* (a) y (d) confiables con verificación liviana; (b) requiere herramienta (ejecutar código); (c) requiere fuente externa (fecha de corte de entrenamiento).
4. **(L3)** ¿Qué es un embedding y para qué sirve la similitud entre embeddings? ¿Qué no captura bien?
   - *Buscar:* vector que representa significado; cercanía semántica para búsqueda/clustering; no captura bien negaciones, números exactos, identificadores.
5. **(L4)** Necesitás que la misma entrada produzca siempre la misma clasificación. ¿Alcanza con temperatura 0?
   - *Buscar:* reduce variabilidad pero no garantiza determinismo total (infraestructura, versiones de modelo); para garantías: cachear resultados, versionar modelo y prompt, outputs estructurados validados.

## Ejercicios

### E1 — Reasoning: cuatro tareas sin herramientas [sin IA]

Antes de probar nada, predecir y justificar cuáles de estas tareas son confiables para un LLM **sin herramientas** (sin ejecutar código ni buscar en la web):

- (a) Contar cuántas veces aparece la letra "r" en "strawberry".
- (b) Multiplicar 48.213.907 × 73.402.118 y dar el resultado exacto.
- (c) Explicar qué hace una regex de 80 caracteres.
- (d) Dar el link exacto a un issue de GitHub que reporta un bug específico de una librería.

Después probarlo con el modelo que uses y explicar los resultados.

#### Clave

- (a) Frágil. El modelo no ve letras sino tokens: con el tokenizer `o200k_base` (tiktoken 0.14.0), "strawberry" son 3 tokens: `st`, `raw`, `berry`. Contar letras requiere información que la representación no expone directamente.
- (b) Frágil. Generar dígitos de a tokens no es ejecutar el algoritmo de multiplicación; con `o200k_base`, "12345678" se parte en `123`, `456`, `78`. Puede acertar los primeros y últimos dígitos y errar los del medio.
- (c) Suele andar bien: es interpretar y explicar un patrón muy frecuente en los datos de entrenamiento. Igual conviene verificar con casos de prueba.
- (d) Muy frágil: tiende a producir una URL con el formato correcto y un número de issue inventado. Es una alucinación típica: la forma es plausible y el contenido, no verificable para el modelo.
- Los modelos recientes pueden acertar (a) o (b), sobre todo si razonan paso a paso o usan herramientas. Lo que se evalúa no es el resultado puntual sino saber que esas respuestas no son confiables sin verificación.
- **L3:** clasifica bien las cuatro y conecta cada una con su mecanismo (tokenización, generación token a token, recuperación de hechos puntuales).
- **L4:** propone qué mecanismo resuelve cada caso: herramienta de ejecución de código para (a) y (b), tests para (c), búsqueda o acceso a la API de GitHub para (d).

**Repregunta:** si el modelo tiene una herramienta de ejecución de código (pero no acceso a la web), ¿cuáles cambian de categoría y cuál no? → **Esperado:** (a) y (b) pasan a ser confiables si efectivamente usa la herramienta (y conviene verificar que la usó); (c) queda igual; (d) no se resuelve: ejecutar código no da acceso al dato, hace falta búsqueda o la API. Cada falla se arregla con el mecanismo que le falta, no con una herramienta cualquiera.

### E2 — Diagnosis: función que arma el contexto

Esta función arma el contexto para un LLM con un presupuesto de 8.000 tokens:

```python
MAX_TOKENS = 8000

def fit_context(docs, budget=MAX_TOKENS):
    """Agrega documentos al contexto hasta llenar el presupuesto."""
    selected, used = [], 0
    for doc in docs:
        cost = len(doc.split())  # aproximación: 1 palabra ~ 1 token
        if used + cost > budget:
            break
        selected.append(doc)
        used += cost
    return selected, used
```

Los documentos son 5 logs con 100 líneas de eventos JSON cada uno, como `{"user_id": 48213, "event": "payment_completed", "amount": 1250.75, "currency": "ARS"}`, seguidos de 5 notas en español de 50 oraciones cada una, como "El pipeline falló porque la tabla de origen se recreó y el modelo incremental perdió su estado."

1. ¿Qué supuesto está mal y cuándo es peor?
2. En el sandbox (`uv run -p 3.12 --with tiktoken==0.14.0 python`), contar los tokens reales de lo que la función selecciona, usando `o200k_base`.
3. ¿Cómo lo arreglarías?

#### Clave

- El supuesto "1 palabra ≈ 1 token" depende mucho del tipo de texto. En prosa en inglés se cumple bastante; en español un poco menos; en código y JSON se rompe (llaves, comillas, números y separadores son tokens).
- Con `o200k_base` (tiktoken 0.14.0): cada log JSON tiene 800 palabras y 3.000 tokens; cada nota en español, 850 palabras y 1.000 tokens. La función selecciona 9 documentos con 7.400 "palabras" que en realidad son 19.000 tokens: más del doble del presupuesto.
- Arreglo: contar con el tokenizer del modelo que se va a usar. `o200k_base` es un tokenizer abierto de referencia, no el de cualquier modelo; para Claude, usar el endpoint de conteo de tokens del proveedor o medir con respuestas reales. Dejar margen para el prompt del sistema y para la respuesta, y no truncar documentos a la mitad sin avisar.
- **L3:** identifica el supuesto, mide los tokens reales y propone contar con el tokenizer correcto.
- **L4:** agrega criterio de selección: priorizar por relevancia en lugar de "los primeros que entran", resumir o filtrar los logs antes de meterlos (100 eventos casi iguales aportan poco), y medir si más contexto mejora la respuesta o la empeora.

**Repregunta:** si todos los documentos fueran prosa en inglés, ¿el bug deja de importar? → **Esperado:** se achica pero no desaparece: en prosa en inglés `o200k_base` da ≈ 1,1 tokens por palabra (medido: 867 palabras, 986 tokens), así que 8.000 "palabras" son ≈ 9.100 tokens, un ~14% por encima del presupuesto. El supuesto sigue mal; el error depende del tipo de texto y del tokenizer.

### E3 — Implementation: tokens por tipo de texto

En el sandbox, con `tiktoken` y el encoding `o200k_base`, contar palabras (`len(texto.split())`) y tokens de estos cuatro textos, y calcular tokens por palabra:

- Inglés: `The pipeline failed because the upstream table was recreated and the incremental model lost its state.`
- Español: `El pipeline falló porque la tabla de origen se recreó y el modelo incremental perdió su estado.`
- Código: `def dedup(rows):\n    seen = set()\n    return [r for r in rows if not (r['id'] in seen or seen.add(r['id']))]`
- JSON: `{"user_id": 48213, "event": "payment_completed", "amount": 1250.75, "currency": "ARS"}`

Repetir con `cl100k_base` y comparar. ¿Qué implica para costo y contexto?

Extensión opcional: con un modelo de embeddings (local o por API), calcular la similitud coseno entre "el pago fue aprobado" y "el pago no fue aprobado", y entre "transferí 100 pesos" y "transferí 10.000 pesos". ¿Qué muestra sobre usar embeddings para buscar?

#### Clave

| Texto | Palabras | Tokens `o200k_base` | Tokens/palabra | Tokens `cl100k_base` |
|-------|----------|---------------------|----------------|----------------------|
| Inglés | 16 | 17 | 1,06 | 17 |
| Español | 17 | 20 | 1,18 | 22 |
| Código | 18 | 35 | 1,94 | 35 |
| JSON | 8 | 30 | 3,75 | 30 |

- El costo y la ventana de contexto se miden en tokens, y la relación con las palabras varía según idioma, tipo de texto y tokenizer: el JSON gasta más de 3 veces lo que sugiere su cantidad de palabras. El español gasta un poco más que el inglés, y menos con el tokenizer más nuevo.
- Las cifras son de estos tokenizers abiertos; otros modelos usan otros tokenizers y dan números distintos. La forma del resultado (prosa barata, estructura cara) es lo que se generaliza.
- Extensión: los embeddings suelen dar similitud alta entre frases opuestas que comparten casi todo el vocabulario; no distinguen bien negaciones ni magnitudes. Para búsqueda sirven para recuperar candidatos, no para decidir.
- **L3:** mide bien y saca la implicancia para costo y contexto.
- **L4:** traduce a decisiones: compactar los datos estructurados antes de mandarlos (eliminar campos, usar formatos más densos), presupuestar en tokens del modelo real, combinar búsqueda por embeddings con filtros exactos.

### E4 — Defense: ¿LLM o código?

Te piden clasificar 50.000 tickets de soporte por día en 8 categorías, para rutearlos al equipo correcto. **Proponé y defendé una solución**: LLM puro, reglas, modelo clásico o una combinación. Cubrí costo, latencia, calidad, cómo se evalúa y qué pasa cuando el proveedor cambia la versión del modelo.

#### Clave

No hay una única respuesta correcta; una buena defensa cubre:

- **Evaluación primero:** un set de tickets etiquetados (cientos, revisados por personas) que sirva para comparar cualquier opción con la misma métrica, ponderando el costo de rutear mal cada categoría.
- **Baseline barato:** reglas o un modelo clásico (por ejemplo, TF-IDF más regresión logística), medidos contra el mismo set. Si alcanzan, son más baratos, rápidos y estables.
- **Si se usa LLM:** salida estructurada validada (una de las 8 categorías, o "no sé"), costo estimado en tokens por ticket × 50.000 por día, latencia aceptable para el ruteo, y opción de usarlo solo para los casos de baja confianza del clasificador barato (cascada).
- **Cambio de versión del proveedor:** fijar la versión del modelo, correr el set de evaluación antes de migrar, versionar el prompt junto con el código.
- **Operación:** muestreo de revisión humana, monitoreo de la distribución de categorías, manejo de tickets en otros idiomas o con datos personales (qué se envía al proveedor).
- **L4:** argumenta la combinación con números (costo y calidad de cada opción sobre el set) y explicita qué decisión no se le delega al modelo.

## Recursos

- Jay Alammar, "The Illustrated Transformer".
- Ashish Vaswani et al., "Attention Is All You Need" (2017).
- Andrej Karpathy, videos "Let's build GPT" e "Intro to Large Language Models".
- Documentación de Anthropic sobre prompt engineering y context windows.

## Vehículos tecnológicos

Claude (vía Claude Code o API), tokenizers (`tiktoken`), modelos de embeddings, notebooks para experimentar.
