---
id: 29
titulo: LLM Fundamentals
modulo: VIII — AI Engineering & AI-Assisted Development
track: core
prerrequisitos: [02]
curada: false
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

### E1 — Reasoning: ¿dónde va a fallar?

Antes de probar nada, predecir cómo responde un LLM sin herramientas a: (a) contar cuántas veces aparece la letra "r" en una palabra larga, (b) multiplicar dos números de 8 dígitos, (c) explicar qué hace una regex compleja, (d) dar el link exacto a un issue de GitHub sobre un bug. Después probarlo y explicar los resultados con tokenización y generación probabilística.

**Qué buscar:** (a) y (b) son frágiles por tokenización y por no ejecutar algoritmos exactos; (c) suele andar bien; (d) tiende a inventar URLs plausibles. L3 conecta cada falla con su mecanismo.

### E2 — Diagnosis: la respuesta convincente

Pedirle a un LLM, sin herramientas, la firma exacta y los parámetros de una función poco común de una librería que uses. Contrastar con la documentación oficial. Documentar qué acertó, qué inventó y cómo podrías haberlo detectado sin la documentación.

**Qué buscar:** distinción entre plausible y verificado; mecanismos de verificación (correr el código, leer la fuente, pedirle que cite y chequear la cita).

### E3 — Implementation: tokens y embeddings

En el sandbox: tokenizar con un tokenizer público (por ejemplo `tiktoken`) textos en inglés, en español y código, y comparar la cantidad de tokens por palabra. Después, con un modelo de embeddings local o una API, calcular similitudes entre frases que difieren solo en una negación o en un número.

**Qué buscar:** el costo y el contexto se miden en tokens, no en palabras, y varía por idioma y tipo de texto; los embeddings acercan frases opuestas que comparten vocabulario.

### E4 — Defense: ¿LLM o código?

Te piden clasificar 50.000 tickets de soporte en 8 categorías por día. Proponer y defender una solución: LLM puro, reglas, modelo clásico o combinación. Cubrir costo, latencia, calidad, cómo se evalúa y qué pasa cuando cambia el modelo del proveedor.

**Qué buscar:** set de evaluación con etiquetas, comparación contra baseline barato, outputs estructurados validados, versionado de prompt/modelo, revisión humana sobre una muestra.

## Recursos

- Jay Alammar, "The Illustrated Transformer".
- Ashish Vaswani et al., "Attention Is All You Need" (2017).
- Andrej Karpathy, videos "Let's build GPT" e "Intro to Large Language Models".
- Documentación de Anthropic sobre prompt engineering y context windows.

## Vehículos tecnológicos

Claude (vía Claude Code o API), tokenizers (`tiktoken`), modelos de embeddings, notebooks para experimentar.
