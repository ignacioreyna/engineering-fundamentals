# engineering-fundamentals

Marketplace de un solo plugin con el skill `formacion`: programa autoservicio de 34 unidades.

## Estructura

- `.claude-plugin/marketplace.json` — marketplace.
- `plugins/engineering-fundamentals/skills/formacion/` — el skill. `SKILL.md` es el router; `evaluacion.md`, `metodologia.md`, `catalogo.md`, `proyectos.md` son referencias; `sondeo.md` tiene una pregunta L1-L2 y una L3 por unidad para el diagnóstico general; `unidades/NN-slug.md` una por unidad.
- `.claude/skills/formacion` — symlink al skill, para usarlo clonando el repo sin instalar el plugin.
- `scripts/validate_units.py` — valida frontmatter, secciones, ejercicios y repreguntas de cada unidad, y que `sondeo.md` cubra las 34.

## Reglas

- Contenido en español rioplatense, sin emojis. Títulos de unidades en inglés.
- Toda unidad sigue la estructura de `unidades/16-data-processing-semantics.md`. Correr `python3 scripts/validate_units.py` antes de commitear.
- Toda unidad es curada: 4 ejercicios (Reasoning, Implementation, Diagnosis, Defense) con `#### Clave` y al menos uno `[sin IA]`; el validador lo exige. Las claves deben estar verificadas: si hay código o números, correrlos antes de escribir la clave.
- Cada Reasoning y Diagnosis lleva en su clave `**Repregunta:** … → **Esperado:** …`. Sus títulos nombran el área, nunca el defecto ni el resultado (el título es una pista gratis).
- La fila L3 de la rúbrica tiene que poder demostrarse en una evaluación en sesión (Protocolo B): nada de entregables como ADRs o "en producción".
- Los comandos de ejercicios usan `uv run -p 3.12 --with <pkg>==<versión>`, con las versiones con las que se verificó la clave. Detrás de un proxy con inspección TLS, `uv` necesita `--native-tls`.
- Si se agrega o cambia una unidad, actualizar su entrada en `sondeo.md` (preguntas que no sean ninguno de los E1-E4).
- Recursos: solo fuentes reales; sin capítulos salvo certeza.
- Si cambia la lista de unidades, actualizar `catalogo.md`, `progreso-template.md`, `sondeo.md` y `EXPECTED_COUNT` del validador.
- Bumpear `version` en `plugin.json` al cambiar el skill.
