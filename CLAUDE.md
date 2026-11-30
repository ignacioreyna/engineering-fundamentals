# engineering-fundamentals

Marketplace de un solo plugin con el skill `formacion`: programa autoservicio de 34 unidades.

## Estructura

- `.claude-plugin/marketplace.json` — marketplace.
- `plugins/engineering-fundamentals/skills/formacion/` — el skill. `SKILL.md` es el router; `evaluacion.md`, `metodologia.md`, `catalogo.md`, `proyectos.md` son referencias; `unidades/NN-slug.md` una por unidad.
- `.claude/skills/formacion` — symlink al skill, para usarlo clonando el repo sin instalar el plugin.
- `scripts/validate_units.py` — valida frontmatter y secciones de cada unidad.

## Reglas

- Contenido en español rioplatense, sin emojis. Títulos de unidades en inglés.
- Toda unidad sigue la estructura de `unidades/16-data-processing-semantics.md`. Correr `python3 scripts/validate_units.py` antes de commitear.
- Toda unidad es curada: 4 ejercicios (Reasoning, Implementation, Diagnosis, Defense) con `#### Clave` y al menos uno `[sin IA]`; el validador lo exige. Las claves deben estar verificadas: si hay código o números, correrlos antes de escribir la clave.
- Recursos: solo fuentes reales; sin capítulos salvo certeza.
- Si cambia la lista de unidades, actualizar `catalogo.md`, `progreso-template.md` y `EXPECTED_COUNT` del validador.
- Bumpear `version` en `plugin.json` al cambiar el skill.
