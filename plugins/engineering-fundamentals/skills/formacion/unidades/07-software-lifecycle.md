---
id: 7
titulo: Software Lifecycle & Delivery
modulo: II — Software Engineering
track: core
prerrequisitos: [6]
curada: true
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

### E1 — Reasoning: rangos de versión y semver [sin IA]

Una librería interna `pagos` está en la versión 2.3.0. Tres servicios la declaran así, sin lockfile:

- Servicio A: `pagos~=2.3.0`
- Servicio B: `pagos~=2.3`
- Servicio C: `pagos>=2.3`

Se publican las versiones 2.3.5, 2.4.0 y 3.0.0.

1. ¿Qué versiones puede instalar cada servicio en un build nuevo?
2. ¿Qué bump de versión corresponde a cada uno de estos cambios? (a) corrige un redondeo mal hecho; (b) agrega un parámetro opcional `moneda="ARS"`; (c) elimina la función `calcular_legacy()`; (d) cambia el default del parámetro `redondeo` de `"half_up"` a `"half_even"`.
3. ¿Qué servicio corre más riesgo y por qué?

#### Clave

1. A: 2.3.0 y 2.3.5 (`~=2.3.0` equivale a `>=2.3.0, ==2.3.*`). B: 2.3.0, 2.3.5 y 2.4.0 (`~=2.3` equivale a `>=2.3, ==2.*`). C: todas, incluida 3.0.0. Verificado con `packaging.specifiers`.
2. (a) patch; (b) minor; (c) major; (d) major: la firma no cambia, pero cambia el comportamiento observable para quien usaba el default. La trampa es (d): quien mira solo la firma lo clasifica como minor o patch.
3. C, porque puede recibir un major con cambios incompatibles en cualquier build. Pero ninguno está a salvo sin lockfile: A y B dependen de que la librería respete semver, y (d) muestra lo fácil que es no respetarlo.

- **L3:** rangos correctos y (d) clasificado como major.
- **L4:** separa el rango declarado (qué acepto) del lockfile (qué instalo), y propone actualizar deliberadamente (Renovate o Dependabot con tests) en vez de discutir si el rango debería ser más estricto o más laxo.

**Repregunta:** la 2.3.5 resulta ser la que cambia el default de `redondeo` (un cambio major publicado como patch). ¿Qué servicios lo reciben en un build nuevo y qué lo habría evitado? → **Esperado:** los tres: 2.3.5 entra en los tres rangos (verificado con `packaging.specifiers`). Ningún rango protege de una versión mal numerada; lo que lo evita es un lockfile más upgrades explícitos que corran los tests.

### E2 — Diagnosis: build de CI de un servicio con pandas

`requirements.txt`:

```
pandas>=1.5
```

Código, sin cambios hace tres meses:

```python
def agregar_fila(df, fila):
    return df.append(fila, ignore_index=True)
```

El CI pasaba. Hoy falla con `AttributeError: 'DataFrame' object has no attribute 'append'`. Nadie tocó el código. Pedir: causa, fix inmediato y fix de fondo.

#### Clave

- **Causa:** sin lockfile, el build resolvió la última pandas que cumple `>=1.5`, que ahora es 2.x o posterior. `DataFrame.append` se deprecó en pandas 1.4 y se eliminó en 2.0. Verificado: con pandas 1.5.3 corre; con pandas 3.x da exactamente ese error.
- **Fix inmediato:** `pd.concat([df, pd.DataFrame([fila])], ignore_index=True)`, o fijar `pandas<2` como parche temporal.
- **Fix de fondo:** un lockfile (`uv lock`, `pip-tools`) que fije también las dependencias transitivas, y actualizaciones en PRs propios (Renovate o Dependabot) que corran los tests. Así un upgrade rompe un PR de upgrade, no un PR cualquiera.
- **L3:** identifica la causa y propone el lockfile.
- **L4:** separa el arreglo del código de la política de dependencias, y menciona tratar los deprecation warnings antes de que se vuelvan errores.

**Repregunta:** si `requirements.txt` dijera `pandas==1.5.3` (versión exacta) pero sin lockfile, ¿se puede volver a romper el build sin tocar el código? → **Esperado:** sí. Las dependencias transitivas siguen sueltas: con numpy 2.x, `import pandas` 1.5.3 falla con `ValueError: numpy.dtype size changed, may indicate binary incompatibility`; y si la imagen de CI pasa a Python 3.12, pandas 1.5.3 no tiene wheel y falla al compilar (ambos verificados). Fijar el paquete directo no es fijar el entorno.

### E3 — Implementation: encontrar el commit que rompió algo

IA permitida. En el sandbox, correr este script dentro de un directorio vacío. Crea un repo con 50 commits:

```bash
#!/bin/bash
# Crea un repo con 50 commits; el commit 37 introduce un bug en calc.py
set -e
git init -q
git config user.email t@t
git config user.name t
printf 'def total(items):\n    return sum(items)\n' > calc.py
printf 'from calc import total\nassert total([1, 2, 3]) == 6\nassert total([]) == 0\nprint("ok")\n' > check.py
git add .
git commit -qm "commit 1: calc inicial"
for i in $(seq 2 50); do
  if [ "$i" -eq 37 ]; then
    printf 'def total(items):\n    return sum(items[1:]) if len(items) > 2 else sum(items)\n' > calc.py
  fi
  echo "cambio $i" >> CHANGELOG.md
  git add .
  git commit -qm "commit $i"
done
```

`python3 check.py` falla en HEAD y pasaba en el primer commit. Encontrar el commit que introdujo el bug **sin leer los 50 diffs**, y explicar cuántas veces debería correr el test.

#### Clave

- `git bisect start HEAD <primer-commit>` y después `git bisect run python3 check.py`. Resultado: el commit con mensaje `commit 37`. Verificado: bisect corrió el test 5 veces (del orden de log2(49) ≈ 5,6), en lugar de hasta 49.
- Condición para `bisect run`: el script devuelve 0 si el commit está bien y distinto de 0 si está mal (125 significa "este commit no se puede testear, saltealo").
- **L3:** llega al commit 37 con bisect y explica la cuenta logarítmica.
- **L4:** explica qué hace falta para que bisect sirva en un repo real: commits atómicos que compilan y pasan los tests. Si la mitad de la historia está rota, bisect no aísla nada; es un argumento a favor de commits chicos y verdes.

### E4 — Defense: renombrar una columna sin downtime

Un servicio lee y escribe `users.user_name`. Hay que renombrarla a `full_name`. Corren 3 instancias con deploy rolling (durante unos minutos conviven versión vieja y nueva) y otros dos servicios leen la tabla. El plan inicial del equipo: una migración `ALTER TABLE users RENAME COLUMN user_name TO full_name` y el código nuevo, en el mismo release.

Pedir: qué se rompe, un plan alternativo con rollback posible en cada paso, y qué pasa si hay que volver atrás después de que se escribieron datos nuevos.

#### Clave

Puntos que una buena respuesta cubre:

- **Qué se rompe:** durante el rolling, las instancias viejas fallan contra la columna renombrada (o las nuevas, si la migración corre después). Los otros dos servicios se rompen hasta que se actualicen. Y no hay rollback del código sin revertir también la migración.
- **Expand/contract (parallel change):** (1) agregar `full_name` nullable; (2) código que escribe en ambas columnas y lee de la vieja; (3) backfill de `full_name`; (4) código que lee de la nueva y sigue escribiendo en ambas; (5) migrar a los otros consumidores; (6) dejar de escribir la vieja; (7) borrar `user_name` cuando las métricas o los logs muestren que nadie la lee.
- **Cada paso se revierte solo**, porque el esquema siempre es compatible con la versión anterior del código. Deploy de código y migración de esquema van separados.
- **El rollback de datos no es simétrico:** si se borra la columna vieja y después hay que volver, lo escrito solo en la nueva hay que copiarlo de vuelta. Por eso el paso destructivo va último y aparte.
- **L3:** identifica la incompatibilidad durante el rolling y propone expand/contract.
- **L4:** dimensiona el costo (más deploys, período de doble escritura), decide cuándo no vale la pena (tabla chica, un solo consumidor, ventana de mantenimiento aceptable) y dice cómo se verifica cada paso.

## Recursos

- Jez Humble y David Farley, *Continuous Delivery*.
- Nicole Forsgren, Jez Humble y Gene Kim, *Accelerate*.
- Scott Chacon y Ben Straub, *Pro Git* (git-scm.com/book).
- Semantic Versioning 2.0.0 (semver.org).
- Titus Winters, Tom Manshreck y Hyrum Wright, *Software Engineering at Google*.

## Vehículos tecnológicos

git, GitHub Actions, uv / pip-tools / Poetry, Docker, Terraform (plan/apply), dbt (CI con `state:modified`), feature flags.
