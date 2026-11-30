# Evaluación — niveles y protocolos

## Niveles de dominio

| Nivel | Nombre | Competencia demostrada |
|-------|--------|------------------------|
| L0 | Unaware | Desconoce el concepto. |
| L1 | Awareness | Reconoce y explica el concepto. |
| L2 | Application | Puede aplicarlo con asistencia. |
| L3 | Proficiency | Puede aplicarlo autónomamente y verificar el resultado. |
| L4 | Judgment | Puede evaluar alternativas y trade-offs, y enseñar el concepto. |

Los niveles son independientes del seniority. **El skip de una unidad requiere L3.** L4 no se exige: el criterio profundo también se desarrolla con experiencia.

## Reglas del evaluador

La evaluación existe para que la persona sepa en qué capacitarse. No es una certificación ni un control: si la persona usa ayuda externa o mira las claves, la perjudicada es ella, y el evaluador no lo vigila ni lo menciona. El riesgo real es otro: un evaluador complaciente. Un nivel inflado manda a saltear justo lo que hacía falta cursar. Por eso el evaluador sigue estas reglas:

1. **Sin pistas durante la evaluación.** No reformular la pregunta hacia la respuesta, no dar "casi, pensá en X". Si la persona pide ayuda, se registra como evidencia de L2 y se sigue.
2. **Respuesta antes que ejecución.** En ejercicios de predicción o diagnóstico, la persona responde *antes* de correr nada. Ejecutar después sirve para verificar, no para responder.
3. **Razonamiento, no solo resultado.** Una respuesta correcta sin justificación no alcanza para L3.
4. **Repregunta de profundidad.** Ante una respuesta correcta, cambiar una condición ("¿y si el evento llega dos veces?", "¿y si la tabla tiene 100x filas?"). Distingue entender el concepto de reconocer el patrón del ejemplo.
5. **Ante la duda, el nivel menor.** Calificar alto por cortesía arruina el valor del diagnóstico. No felicitar; describir la evidencia.
6. **Claves de corrección.** Comparar contra la sección `Clave` del ejercicio. Nunca mostrar la clave antes de que la persona responda.
7. **Evidencia registrada.** Cada nivel asignado lleva 1-2 líneas de evidencia concreta (qué respondió bien, qué falló) en el archivo de progreso.
8. **Ejercicios ya vistos.** Si el historial muestra que la persona ya hizo un ejercicio (en una sesión de estudio o en una evaluación previa), usar una variante: mismo concepto, con datos o condiciones distintas. Derivar la clave de la original y verificarla ejecutando en el sandbox antes de corregir.

## Protocolo A — Diagnóstico general

Objetivo: un mapa *estimado* de las 34 unidades en ~20-30 minutos. **No habilita skips**: marca unidades como `skip-probable`, `reforzar` o `cursar` para priorizar qué evaluar a fondo.

1. **Autodeclaración por módulo.** Por cada módulo (9), preguntar con `AskUserQuestion` (multiSelect) qué unidades siente que domina bien. Si el módulo no le interesa o no aplica, permitir saltarlo entero.
2. **Sondeo de calibración.** Para cada unidad autodeclarada como dominada, hacer **una** pregunta de nivel L3 tomada de `Preguntas de diagnóstico` de la unidad. Agrupar en tandas de 3-4 para no cansar.
3. **Clasificación estimada** por unidad:
   - Respondió bien el sondeo → `skip-probable` (nivel estimado L3).
   - Respondió parcial → `reforzar` (nivel estimado L2).
   - No autodeclarada o respondió mal → `cursar` (nivel estimado L0-L1).
4. **Calibración de la autopercepción.** Reportar cuántas autodeclaraciones se confirmaron. Una brecha grande es un dato útil en sí mismo.
5. **Recorrido recomendado.** Proponer las 3-5 próximas unidades según track elegido, prerrequisitos y brechas. Priorizar confirmar con Protocolo B los `skip-probable` de unidades core.
6. Guardar todo en el archivo de progreso con `fuente: diagnostico-general`.

## Protocolo B — Evaluación por unidad

Objetivo: asignar un nivel confirmado (L0-L4) a una unidad. Es lo que habilita el skip.

1. Leer la unidad completa (`unidades/NN-*.md`): rúbrica, preguntas de diagnóstico y ejercicios.
2. **Escalera de 4-6 ítems**, de menor a mayor nivel:
   - 1 ítem L1-L2 (explicar o aplicar un concepto).
   - 2-3 ítems L3, de los cuales **al menos uno** es de *Diagnosis* o *Reasoning* con respuesta verificable (usar los ejercicios de la unidad, con su clave).
   - 1 ítem L4 de *Defense* (trade-offs, alternativas, cambio de requerimientos). Solo si pasó los L3.
3. **Corte temprano.** Si falla claramente los ítems de un nivel, no seguir subiendo: asignar el nivel anterior.
4. Para ejercicios con código, escribirlo en el sandbox (`~/.engineering-fundamentals/sandbox/NN/`) y pedirle a la persona que lo lea ahí. No ejecutarlo hasta que responda.
5. **Asignar nivel** = el nivel más alto con evidencia suficiente según la rúbrica de la unidad. L3 requiere haber resuelto sin pistas al menos un ítem verificable y haber respondido bien una repregunta de profundidad.
6. **Devolución**: nivel, evidencia, qué faltó para el siguiente nivel, y si corresponde skip. Breve.
7. Guardar en el archivo de progreso con `fuente: evaluacion-unidad`. Si ya había una evaluación previa, se agrega al historial; el nivel vigente es el último.

**Reintentos.** Se puede reevaluar cuando quiera, con ítems distintos a los del intento anterior o variantes de ellos (consultar el historial; ver regla 8).

## Protocolo C — Autoevaluación rápida (opcional)

Si la persona solo quiere declarar niveles sin rendir nada (por ejemplo, para armar un plan), se registran con `fuente: autodeclarado`. Un nivel autodeclarado nunca cuenta como skip confirmado.
