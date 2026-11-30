---
id: 7
titulo: Software Lifecycle & Delivery
modulo: II — Software Engineering
track: core
prerrequisitos: [6]
curada: false
---

# 07 · Software Lifecycle & Delivery

## Por qué importa en la era de la IA

Con IA, el volumen de cambios crece más rápido que la capacidad de revisarlos. El proceso de delivery (commits atómicos, revisión, CI, versionado, rollback) es el mecanismo que permite absorber ese volumen sin romper producción. Un cambio que no se puede revertir con un comando es un riesgo, lo haya escrito quien lo haya escrito.

## Temas

- Version control.
- Code review.
- Dependency management.
- Build systems.
- CI/CD.
- Versionado semántico.
- Backward compatibility.
- Technical debt.

## Criterio de skip (L3)

Puede llevar un cambio desde su implementación hasta producción de manera reproducible, controlada y reversible.

## Rúbrica

| Nivel | Evidencia observable |
|-------|----------------------|
| L0 | Usa git como "guardar"; no sabe revertir un cambio ni por qué falló un pipeline de CI. |
| L1 | Explica branches, merge vs. rebase, CI vs. CD y qué significa MAJOR.MINOR.PATCH. |
| L2 | Abre PRs, resuelve conflictos y corrige un CI rojo con guía; agrega dependencias sin fijar versiones. |
| L3 | Arma cambios atómicos y revisables, fija dependencias con lockfile, entiende y modifica un pipeline de CI, planifica cómo revertir antes de deployar y detecta cuándo un cambio rompe compatibilidad. |
| L4 | Diseña el flujo de delivery de un equipo (estrategia de branches, feature flags, deploys graduales, gestión de deuda técnica) y argumenta trade-offs entre velocidad y riesgo. |

## Preguntas de diagnóstico

1. **(L1)** Una librería pasa de 2.3.1 a 3.0.0. ¿Qué te dice el número, según semver?
   - *Buscar:* cambio MAJOR = incompatible hacia atrás; revisar changelog antes de actualizar.
2. **(L2)** Tu CI pasa en tu máquina y falla en el runner con un error de import. ¿Qué revisás?
   - *Buscar:* dependencias no fijadas o no declaradas, versión de Python, variables de entorno, archivos no commiteados; reproducir en entorno limpio.
3. **(L3)** Mergeaste un cambio que rompió producción. Hay otros dos commits encima. ¿Cómo revertís sin perder lo demás?
   - *Buscar:* `git revert <sha>` (nuevo commit que deshace), no reescribir historia publicada; redeploy; si hubo migración de datos, el revert de código no alcanza.
4. **(L3)** Necesitás renombrar una columna que consumen otros tres equipos. ¿Cómo lo deployás?
   - *Buscar:* expand/contract: agregar la nueva, escribir ambas, migrar consumidores, deprecar con fecha, borrar la vieja. Nunca un rename directo.
5. **(L4)** ¿Cómo decidís cuándo pagar deuda técnica?
   - *Buscar:* deuda medida por el costo que le agrega a los cambios frecuentes; pagar donde se trabaja; hacerla visible; no "sprints de refactor" desconectados del valor.
6. **(L4)** ¿Qué riesgos agrega revisar PRs generados mayormente por IA y cómo adaptarías el code review?
   - *Buscar:* PRs más grandes y homogéneos que cansan al revisor; exigir PRs chicos, descripción del porqué, tests que fallen sin el cambio, revisar contratos y bordes más que estilo.

## Ejercicios

### E1 — Reasoning: leer un historial [sin IA]

Dar la salida de `git log --oneline --graph` de una rama con un merge y un rebase mal hechos. Pedir qué pasó y en qué commit se introdujo un cambio dado.

*Qué buscar:* lectura del grafo; uso de `git bisect` como herramienta para el segundo punto.

### E2 — Diagnosis: build no reproducible

Dar un `requirements.txt` sin versiones fijadas y un CI que empezó a fallar sin cambios en el código. Pedir causa y fix.

*Qué buscar:* dependencia transitiva actualizada; lockfile (`uv lock`, `pip-tools`), versiones fijas y actualizaciones deliberadas (Dependabot/Renovate).

### E3 — Implementation: pipeline mínimo

Armar en un repo de prueba un workflow de CI (GitHub Actions o equivalente) que instale dependencias desde lockfile, corra lint y tests, y bloquee el merge si fallan. IA permitida.

*Qué buscar:* reproducibilidad (lockfile, versión fija del runtime), caché, que un test roto efectivamente bloquee.

### E4 — Defense: plan de rollback

Para un cambio que incluye código y una migración de esquema, escribir el plan de deploy y de rollback. ¿Qué pasa si hay que volver atrás después de que se escribieron datos nuevos?

*Qué buscar:* migraciones compatibles hacia atrás, separar deploy de migración, feature flag, reconocer que el rollback de datos no es simétrico.

## Recursos

- Jez Humble y David Farley, *Continuous Delivery*.
- Nicole Forsgren, Jez Humble y Gene Kim, *Accelerate*.
- Scott Chacon y Ben Straub, *Pro Git* (git-scm.com/book).
- Semantic Versioning 2.0.0 (semver.org).
- Titus Winters, Tom Manshreck y Hyrum Wright, *Software Engineering at Google*.

## Vehículos tecnológicos

git, GitHub Actions, uv / pip-tools / Poetry, Docker, Terraform (plan/apply), dbt (CI con `state:modified`), feature flags.
