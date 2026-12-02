#!/usr/bin/env python3
"""Valida las unidades (frontmatter, secciones, ejercicios, repreguntas) y sondeo.md.

Uso: python3 scripts/validate_units.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "plugins/engineering-fundamentals/skills/formacion"
UNITS_DIR = SKILL_DIR / "unidades"
SONDEO = SKILL_DIR / "sondeo.md"
EXPECTED_COUNT = 34

REQUIRED_KEYS = ["id", "titulo", "modulo", "track", "prerrequisitos", "curada"]
REQUIRED_SECTIONS = [
    "## Por qué importa en la era de la IA",
    "## Temas",
    "## Criterio de skip (L3)",
    "## Rúbrica",
    "## Preguntas de diagnóstico",
    "## Ejercicios",
    "## Recursos",
    "## Vehículos tecnológicos",
]
VALID_TRACKS = {"core", "data-platform", "complementaria"}


def parse_frontmatter(text: str) -> dict:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        return {}
    fields = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return fields


def validate(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errors = []
    fm = parse_frontmatter(text)
    for key in REQUIRED_KEYS:
        if key not in fm:
            errors.append(f"falta frontmatter '{key}'")
    if fm.get("track") and fm["track"] not in VALID_TRACKS:
        errors.append(f"track inválido: {fm['track']}")
    if fm.get("id") and not path.name.startswith(f"{int(fm['id']):02d}-"):
        errors.append("el id no coincide con el nombre del archivo")
    for section in REQUIRED_SECTIONS:
        if section not in text:
            errors.append(f"falta sección '{section}'")
    for level in ["L0", "L1", "L2", "L3", "L4"]:
        if f"| {level} |" not in text:
            errors.append(f"rúbrica sin fila {level}")
    if fm.get("curada") == "true":
        claves = text.count("#### Clave")
        if claves < 4:
            errors.append(f"unidad curada con {claves} '#### Clave' (mínimo 4)")
        if "[sin IA]" not in text:
            errors.append("unidad curada sin ejercicio '[sin IA]'")
    verificables = len(re.findall(r"^### E\d — (?:Reasoning|Diagnosis)\b", text, re.M))
    repreguntas = len(re.findall(r"^\*\*Repregunta:\*\* .+ → \*\*Esperado:\*\* .+", text, re.M))
    if repreguntas < verificables:
        errors.append(f"{verificables} ejercicios Reasoning/Diagnosis y {repreguntas} repreguntas")
    return errors


def validate_sondeo(units: list[Path]) -> list[str]:
    if not SONDEO.exists():
        return ["falta sondeo.md"]
    text = SONDEO.read_text(encoding="utf-8")
    errors = []
    for path in units:
        nn = path.name[:2]
        match = re.search(rf"^### {nn} — .*?(?=^### |\Z)", text, re.M | re.S)
        if not match:
            errors.append(f"sondeo.md sin entrada {nn}")
            continue
        for level in ("L1-L2", "L3"):
            if not re.search(rf"^- \*\*{level}:\*\* .+\*Buscar:\*", match.group(0), re.M):
                errors.append(f"sondeo.md {nn} sin pregunta {level} con *Buscar:*")
    return errors


def main() -> int:
    units = sorted(UNITS_DIR.glob("[0-9][0-9]-*.md"))
    failed = False
    if len(units) != EXPECTED_COUNT:
        print(f"Se esperaban {EXPECTED_COUNT} unidades, hay {len(units)}")
        failed = True
    for path in units:
        errors = validate(path)
        if errors:
            failed = True
            print(f"{path.name}:")
            for error in errors:
                print(f"  - {error}")
    sondeo_errors = validate_sondeo(units)
    if sondeo_errors:
        failed = True
        print("sondeo.md:")
        for error in sondeo_errors:
            print(f"  - {error}")
    if not failed:
        print(f"OK: {len(units)} unidades y sondeo.md válidos")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
