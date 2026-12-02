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

1. **Sin pistas durante la evaluación.** No reformular la pregunta hacia la respuesta, no dar "casi, pensá en X". Si la persona pide ayuda, se registra el ítem como `con pista` y se sigue. Presentar solo el enunciado del ejercicio: nunca la `Clave` ni la `Repregunta`.
2. **Respuesta antes que ejecución.** En ejercicios de predicción o diagnóstico, la persona responde *antes* de correr nada. Ejecutar después sirve para verificar, no para responder.
3. **Razonamiento, no solo resultado.** Una respuesta correcta sin justificación es `parcial`.
4. **Repregunta de profundidad.** Ante una respuesta correcta en un Reasoning o Diagnosis, hacer la `Repregunta` que trae su clave (línea `**Repregunta:** … → **Esperado:** …`) y corregirla contra el `Esperado`. Cambia una condición del ejercicio y distingue entender el concepto de reconocer el ejemplo. Si se usa una variante, derivar la repregunta de la original.
5. **Ante la duda, el nivel menor.** Calificar alto por cortesía arruina el valor del diagnóstico. No felicitar; describir la evidencia.
6. **Claves de corrección.** Comparar contra la sección `Clave` del ejercicio. Nunca mostrarla antes de que la persona responda.
7. **Evidencia registrada.** Cada ítem se registra con su resultado (`pass`, `parcial`, `fail`, y `con pista` si la hubo) y cada nivel asignado lleva 1-2 líneas de evidencia concreta en el archivo de progreso.
8. **Ejercicios ya vistos.** Los Reasoning y Diagnosis originales de cada unidad se reservan para evaluación (en las sesiones de estudio se practican variantes; ver `metodologia.md`). Si el historial muestra que la persona ya hizo un ejercicio, usar una variante: mismo concepto, con datos o condiciones distintas. Derivar la clave de la original y verificarla ejecutando en el sandbox antes de corregir.

## Resultado de un ítem

- **pass**: coincide con la `Clave` en lo esencial y el razonamiento lo justifica.
- **parcial**: conclusión correcta sin razonamiento, o razonamiento correcto con un error en un punto que la clave considera central.
- **fail**: conclusión incorrecta, o "no sé".
- **con pista**: se marca aparte; un ítem `con pista` nunca cuenta como `pass` para L3 o L4.

## Protocolo A — Diagnóstico general

Objetivo: un mapa *estimado* de las 34 unidades en ~20-30 minutos, para saber por dónde empezar. **No habilita skips.** Marca unidades como `skip-probable`, `reforzar` o `cursar`.

No leer las unidades: este protocolo usa solo `sondeo.md`, que trae por unidad una pregunta L1-L2 y una L3 con lo que hay que buscar en la respuesta.

**Criterio del sondeo: permisivo.** El sondeo es una pregunta por unidad en un chat rápido. Sirve para ordenar, no para confirmar, así que la severidad queda para el Protocolo B. Acá las reglas 3 y 5 se reemplazan por esta escala:

- **pass**: aparece la idea central de *Buscar*, aunque la respuesta sea breve, informal o no la justifique.
- **parcial**: la idea central aparece incompleta o mezclada con un error, o la respuesta salió `con pista`.
- **fail**: la idea central falta o está equivocada.
- Ante la duda entre dos resultados, el mayor. Un `skip-probable` inflado se corrige en el Protocolo B; una unidad mal mandada a `cursar` desanima sin motivo.

1. **Track.** Preguntar qué track le interesa (core / data-platform / complementaria / todos). Las unidades fuera del track quedan `sin-evaluar` salvo que la persona quiera incluirlas.
2. **Autodeclaración en texto libre.** Mostrar el catálogo compacto del track (número y nombre por módulo) y pedir, en un solo mensaje, que liste los números en dos grupos: **"lo domino"** y **"lo conozco algo"**. El resto se toma como "no lo conozco". No usar `AskUserQuestion` acá: las unidades de un módulo no entran en sus opciones.
3. **Sondeo** con `sondeo.md`, en tandas de 3-4 preguntas, con un máximo de ~12 en total:
   - "Lo domino": la pregunta **L3**.
   - "Lo conozco algo": la pregunta **L1-L2**.
   - "No lo conozco": la pregunta **L1-L2** en 2-3 unidades core del track, para detectar subdeclaración.
   - Si hay más candidatas que el máximo, priorizar las core del track y las que son prerrequisito de otras. Las que no se sondean quedan con fuente `autodeclarado`.
4. **Clasificación estimada** por unidad:
   - L3 en `pass` → `skip-probable` (L3 estimado).
   - L3 en `parcial`, o L1-L2 en `pass` → `reforzar` (L2 estimado).
   - L3 en `fail`, L1-L2 en `parcial` o `fail`, o "no lo conozco" sin sondear → `cursar` (L0-L1 estimado).
5. **Calibración de la autopercepción**, en los dos sentidos: cuántas "lo domino" se confirmaron y cuántas "no lo conozco" resultaron mejor de lo declarado. Una brecha grande en cualquiera de los dos sentidos es un dato útil en sí mismo.
6. **Recorrido recomendado.** Proponer las 3-5 próximas unidades priorizando `reforzar` y `cursar` del track, respetando prerrequisitos. Confirmar un `skip-probable` con el Protocolo B solo si la persona lo quiere saltear y es prerrequisito de algo que va a cursar.
7. Guardar en el archivo de progreso con `fuente: diagnostico-general`, con el resultado de cada pregunta en el historial.

## Protocolo B — Evaluación por unidad

Objetivo: asignar un nivel confirmado (L0-L4) a una unidad. Es lo que habilita el skip. Acá se aplican todas las reglas del evaluador con su criterio estricto: es donde el nivel tiene que ser confiable.

1. Leer la unidad completa (`unidades/NN-*.md`): rúbrica, preguntas de diagnóstico y ejercicios.
2. **Escalera de 4-6 ítems**, de menor a mayor nivel:
   - 1 ítem L1-L2 (explicar o aplicar un concepto; de `Preguntas de diagnóstico`). Elegir los ejercicios L3 primero y que el L1-L2 **no toque su concepto**: si el L3 trata de un cursor incremental, el L1-L2 no puede preguntar qué columna usar como cursor. Una pregunta previa sobre el mismo tema es una pista por orden.
   - 2-3 ítems L3, de los cuales **al menos uno** es un Reasoning o Diagnosis de la unidad, con su clave.
   - 1 ítem L4 de *Defense* (trade-offs, alternativas, cambio de requerimientos). Solo si pasó los L3.
3. **Corte temprano.** Si falla claramente los ítems de un nivel, no seguir subiendo.
4. Para ejercicios con código, escribirlo en el sandbox (`~/.engineering-fundamentals/sandbox/NN/`) y pedirle a la persona que lo lea ahí. No ejecutarlo hasta que responda.
5. **Asignar nivel** con esta tabla. Se asigna el nivel más alto cuya condición se cumple completa:

   | Nivel | Condición |
   |-------|-----------|
   | L1 | Ítem L1-L2 en `pass` o `parcial`. |
   | L2 | Ítem L1-L2 en `pass`, y al menos un ítem L3 en `pass` o `parcial` (con o sin pista). |
   | L3 | Un Reasoning o Diagnosis de la unidad en `pass` sin pista, **y** su repregunta en `pass`, **y** ningún ítem L3 en `fail`. |
   | L4 | L3, y el ítem Defense en `pass` sin pista: compara alternativas con trade-offs concretos y adapta la decisión al cambio de requerimiento. |

   Si ninguna se cumple, L0. La rúbrica de la unidad describe cómo se ve cada nivel en ese tema: usarla para decidir `pass` o `parcial`, no para saltear la tabla.
6. **Devolución**: nivel, evidencia, qué faltó para el siguiente nivel, y si corresponde skip. Breve.
7. Guardar en el archivo de progreso con `fuente: evaluacion-unidad` y el resultado de cada ítem. Si ya había una evaluación previa, se agrega al historial; el nivel vigente es el último, aunque sea menor.

**Estado tras la evaluación.** L3 o L4 → `skip` si no la cursó, `completada` si la cursó. L2 → `reforzar`. L0-L1 → `cursar`.

**Reintentos.** Se puede reevaluar cuando quiera, con ítems distintos a los del intento anterior o variantes de ellos (consultar el historial; ver regla 8).

## Protocolo C — Autoevaluación rápida (opcional)

Si la persona solo quiere declarar niveles sin rendir nada (por ejemplo, para armar un plan), se registran con `fuente: autodeclarado`. Un nivel autodeclarado nunca cuenta como skip confirmado.
