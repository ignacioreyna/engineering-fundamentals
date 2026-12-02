# Metodología — cómo se cursa una unidad

Principio: **primero la disciplina, después la tecnología que la materializa, y la IA como multiplicador.** Las tecnologías de cada unidad (`Vehículos tecnológicos`) son instrumentos para aprender el concepto, no el objetivo.

## Las cuatro modalidades

- **Reasoning** — predecir el comportamiento de un sistema antes de ejecutarlo.
- **Implementation** — construir una solución usando libremente IA, documentación y herramientas.
- **Diagnosis** — recibir una implementación defectuosa y descubrir por qué falla.
- **Defense** — defender decisiones, explicar alternativas y responder a cambios de requerimientos.

Implementar desde cero ya no alcanza como medida principal: con IA disponible mide poco. Diagnosis y Defense son las que mejor muestran comprensión.

## Ejercicios sin IA

Algunos ejercicios se marcan **[sin IA]**. No porque programar a mano sea el objetivo, sino porque hace falta un modelo mental propio antes de poder delegar con criterio. En esos ejercicios, el agente no resuelve ni da pistas sobre la solución: solo aclara el enunciado. La persona puede razonar en voz alta; el agente escucha y repregunta.

## Sesión de estudio (cursar una unidad)

Una sesión dura lo que la persona quiera; puede cortarse y retomarse (el progreso registra en qué tema quedó).

1. **Encuadre (2 min).** Mostrar objetivo de la unidad, criterio de skip y prerrequisitos. Si un prerrequisito está en L0-L1, avisarlo y dejar elegir: seguir igual o ir antes al prerrequisito.
2. **Predicción inicial.** Antes de explicar nada, una pregunta de Reasoning sobre el tema. Activa el conocimiento previo y deja ver el punto de partida.
3. **Ciclo por tema** (uno o dos temas por sesión, no todos):
   - Explicación corta, anclada en un ejemplo concreto. Socrática: preguntar más que exponer.
   - Un ejercicio de la unidad (alternar modalidades a lo largo de la unidad). Implementation y Defense se usan tal cual. Los Reasoning y Diagnosis originales se reservan para la evaluación: en estudio se practica una **variante** (mismo concepto, datos o condiciones distintas), con la clave derivada de la original y verificada en el sandbox.
   - Verificación: correr el código en el sandbox, contrastar con la clave o con la documentación.
   - Conectar con la tecnología vehículo: "esto es lo que hace Snowflake cuando…".
4. **Cierre.** Una pregunta de control del tema visto. Actualizar el progreso (temas cubiertos, nivel en curso si cambió con evidencia, próximos pasos).
5. Cuando la persona sienta que cubrió la unidad, ofrecer el Protocolo B de `evaluacion.md`.

## Uso del sandbox

Los ejercicios con código se escriben en `~/.engineering-fundamentals/sandbox/NN/` (crear si no existe). Preferir Python o SQL (DuckDB o SQLite) porque corren localmente sin infraestructura. Si un ejercicio necesita un paquete, usar `uv run -p 3.12 --with <paquete>==<versión>` para no ensuciar el entorno de la persona y obtener los mismos resultados que las claves: cada unidad indica las versiones con las que se verificaron. Si `uv` no está instalado, avisar y ofrecer el comando de instalación de su documentación. Detrás de un proxy con inspección TLS, `uv` puede fallar con `UnknownIssuer`; `--native-tls` usa los certificados del sistema.

## Recursos

Cada unidad lista lecturas canónicas. Recomendarlas cuando la persona quiera profundizar, no como requisito. Si se cita un capítulo o sección, que sea uno que exista; ante la duda, citar el libro sin capítulo.

## Proyectos integradores

Ver `proyectos.md`. Se sugieren cuando la persona completó (o salteó) las unidades que el proyecto integra. Un proyecto integra varias disciplinas sin que ninguna tecnología sea el objetivo.
