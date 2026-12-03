#!/usr/bin/env python3
"""Valida estructura, clasificaciones, escenarios TR, enlaces y resúmenes."""
from __future__ import annotations

import collections
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
MATRIX = ROOT / "Documentacion" / "criterios_provisionales" / "matriz_integracion_avisos_maestro.md"
TRACE_PLAN = ROOT / "Documentacion" / "criterios_provisionales" / "plan_trazabilidad_partidas.md"
SUMMARY_DOCS = (
    MATRIX,
    ROOT / "Documentacion" / "criterios_provisionales" / "README.md",
    ROOT / "Documentacion" / "criterios_provisionales" / "registro_eventos_aplicacion.md",
    ROOT / "Documentacion" / "01_arquitectura.md",
)
EXPECTED_ROWS = 157
EXPECTED_TRACE_SCENARIOS = {f"TR-{number:02d}" for number in range(1, 34)}
EXPECTED_LOCAL_LINKS = 150
VALID_CLASSES = set(range(1, 10))
VALID_STATES = (
    "FUERA DE ALCANCE JUSTIFICADO",
    "BLOQUEADO POR CONSULTA",
    "BLOQUEADO POR DUDA",
    "EN REVISION",
    "PENDIENTE",
    "PASS",
    "FAIL",
)
TRACE_COVERAGE_STATES = (
    "Instrumentado y verificado",
    "No implementado",
    "Consulta pendiente",
    "Sustituido o duplicado",
    "Regla textual o aclaración que no corresponde marcar como interpretación provisional",
    "Regla técnica o decisión del proyecto; no corresponde marcar como interpretación reglamentaria",
    "Evidencia insuficiente",
    "Evidencia insuficiente o implementación parcial",
)
TRACE_TEST_STATES = {
    "PENDIENTE",
    "EN REVISION",
    "PASS",
    "FAIL",
    "BLOQUEADO POR CONSULTA",
    "FUERA DE ALCANCE JUSTIFICADO",
}


class ValidationError(ValueError):
    """Error de contrato documental, también usado por las pruebas negativas."""


def die(message: str) -> None:
    raise ValidationError(message)


def split_cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def anchor_slugs(markdown: str) -> set[str]:
    anchors = set(re.findall(r'<a\s+[^>]*id=["\']([^"\']+)["\'][^>]*>', markdown, re.I))
    for heading in re.findall(r"^#{1,6}\s+(.+?)\s*#*\s*$", markdown, re.M):
        slug = heading.lower().strip()
        slug = re.sub(r"<[^>]+>", "", slug)
        slug = re.sub(r"[`*_~]", "", slug)
        slug = re.sub(r"[^\w\- ]", "", slug, flags=re.UNICODE)
        slug = re.sub(r"\s+", "-", slug)
        anchors.add(slug)
    return anchors


def validate_texts(
    matrix_text: str,
    plan_text: str,
    summary_texts: dict[Path, str],
    *,
    root: Path = ROOT,
    matrix_path: Path = MATRIX,
) -> dict[str, object]:
    """Valida documentos cargados; facilita probar fallos sin editar archivos."""
    lines = matrix_text.splitlines()
    header_line = next((line for line in lines if line.startswith("| ID | Problema / escenario |")), None)
    if header_line is None or len(split_cells(header_line)) != 12:
        die("el encabezado principal no tiene 12 columnas")

    rows: list[tuple[str, int, str]] = []
    for line_no, line in enumerate(lines, 1):
        if not (line.startswith("| CP-") or line.startswith("| A-D")):
            continue
        cells = split_cells(line)
        if len(cells) != 12:
            die(f"fila {line_no}: tiene {len(cells)} columnas, se esperaban 12")
        match = re.match(r"^(\d+)\s+—", cells[4])
        if not match:
            die(f"{cells[0]}: clasificación ausente o mal formada")
        category = int(match.group(1))
        if category not in VALID_CLASSES:
            die(f"{cells[0]}: clase inválida {category}")
        if not any(state in cells[11] for state in VALID_STATES):
            die(f"{cells[0]}: estado ausente o inválido en la última columna")
        rows.append((cells[0], category, cells[11]))

    ids = [row[0] for row in rows]
    if len(rows) != EXPECTED_ROWS:
        die(f"hay {len(rows)} filas, se esperaban {EXPECTED_ROWS}")
    if len(set(ids)) != len(ids):
        duplicates = sorted(identifier for identifier, count in collections.Counter(ids).items() if count > 1)
        die(f"IDs duplicados: {duplicates}")

    # El plan repite el inventario maestro; se validan filas, estados e IDs.
    inventory_start = plan_text.find("## Auditoría individual de cobertura del registro maestro")
    inventory_end = plan_text.find("\n## Matriz de escenarios de implementación y verificación", inventory_start)
    if inventory_start < 0 or inventory_end < 0:
        die("no se encuentra la sección de inventario del plan de trazabilidad")
    inventory_text = plan_text[inventory_start:inventory_end]
    trace_ids: list[str] = []
    for line_no, line in enumerate(inventory_text.splitlines(), 1):
        if not (line.startswith("| CP-") or line.startswith("| A-D")):
            continue
        cells = split_cells(line)
        if len(cells) != 5:
            die(f"inventario del plan, fila {line_no}: tiene {len(cells)} columnas, se esperaban 5")
        trace_id = cells[0]
        trace_ids.append(trace_id)
        if not any(cells[3].startswith(state) for state in TRACE_COVERAGE_STATES):
            die(f"{trace_id}: estado de cobertura desconocido en el plan")
    if len(trace_ids) != EXPECTED_ROWS or len(set(trace_ids)) != len(trace_ids):
        die(f"inventario del plan: {len(trace_ids)} filas, {len(set(trace_ids))} IDs únicos; se esperaban {EXPECTED_ROWS}")
    if set(trace_ids) != set(ids):
        die("los IDs del inventario de trazabilidad no coinciden con la matriz maestra")

    scenario_start = plan_text.find("## Matriz de escenarios de implementación y verificación")
    if scenario_start < 0:
        die("no se encuentra la matriz de escenarios TR")
    scenario_text = plan_text[scenario_start:]
    trace_scenarios: list[str] = []
    for line_no, line in enumerate(scenario_text.splitlines(), 1):
        if not line.startswith("| TR-"):
            continue
        cells = split_cells(line)
        if len(cells) != 8:
            die(f"matriz TR, fila {line_no}: tiene {len(cells)} columnas, se esperaban 8")
        trace_scenarios.append(cells[0])
        if cells[3] not in TRACE_TEST_STATES:
            die(f"{cells[0]}: estado de escenario inválido ({cells[3]})")
    scenario_counts = collections.Counter(trace_scenarios)
    missing_scenarios = sorted(EXPECTED_TRACE_SCENARIOS - set(trace_scenarios))
    duplicate_scenarios = sorted(
        scenario for scenario, count in scenario_counts.items() if count > 1
    )
    unexpected_scenarios = sorted(set(trace_scenarios) - EXPECTED_TRACE_SCENARIOS)
    if missing_scenarios or duplicate_scenarios or unexpected_scenarios:
        die(
            "matriz TR inválida: "
            f"faltantes={missing_scenarios}, duplicados={duplicate_scenarios}, "
            f"inesperados={unexpected_scenarios}; se requiere TR-01..TR-33 "
            "exactamente una vez"
        )

    counts = collections.Counter(category for _, category, _ in rows)
    if set(counts) != VALID_CLASSES:
        die(f"clases ausentes: esperadas {sorted(VALID_CLASSES)}, observadas {sorted(counts)}")
    if sum(counts.values()) != EXPECTED_ROWS:
        die(f"la suma de clasificaciones es {sum(counts.values())}, no {EXPECTED_ROWS}")

    count_items = "; ".join(f"clase {category} = {counts[category]}" for category in sorted(VALID_CLASSES))
    canonical = (
        "Distribución vigente de clasificaciones (calculada automáticamente desde las filas de la matriz): "
        f"{count_items}; total = {sum(counts.values())}. La clase 1 no implica que toda decisión del criterio emita un aviso."
    )
    for doc in SUMMARY_DOCS:
        text = summary_texts.get(doc)
        if text is None:
            die(f"no se proporcionó texto para el resumen {doc.relative_to(root)}")
        if text.count(canonical) != 1:
            die(f"resumen vigente no coincide exactamente con las filas en {doc.relative_to(root)}")

    link_pattern = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
    links = link_pattern.findall(matrix_text)
    local_count = 0
    broken: list[str] = []
    for raw_target in links:
        target = raw_target.strip().strip("<>")
        parsed = urlsplit(target)
        if parsed.scheme or parsed.netloc:
            continue
        local_count += 1
        relative = unquote(parsed.path)
        file_path = (matrix_path.parent / relative).resolve() if relative else matrix_path.resolve()
        if not file_path.is_file():
            broken.append(target)
            continue
        if parsed.fragment:
            target_text = file_path.read_text(encoding="utf-8")
            if unquote(parsed.fragment) not in anchor_slugs(target_text):
                broken.append(target)
    if local_count != EXPECTED_LOCAL_LINKS:
        die(f"hay {local_count} enlaces locales, se esperaban {EXPECTED_LOCAL_LINKS}")
    if broken:
        die(f"enlaces/anclas locales inválidos: {broken}")

    return {
        "rows": len(rows),
        "unique_ids": len(set(ids)),
        "counts": counts,
        "scenario_count": len(trace_scenarios),
        "local_links": local_count,
        "broken_links": len(broken),
        "canonical": canonical,
    }


def read_inputs() -> tuple[str, str, dict[Path, str]]:
    return (
        MATRIX.read_text(encoding="utf-8"),
        TRACE_PLAN.read_text(encoding="utf-8"),
        {doc: doc.read_text(encoding="utf-8") for doc in SUMMARY_DOCS},
    )


def _expect_rejected(label: str, expected_message: str, *args, **kwargs) -> None:
    try:
        validate_texts(*args, **kwargs)
    except ValidationError as exc:
        if expected_message not in str(exc):
            raise AssertionError(
                f"{label}: detectó el defecto, pero el mensaje no coincide: {exc}"
            ) from exc
        print(f"OK prueba negativa {label}: {exc}")
        return
    raise AssertionError(f"{label}: el validador aceptó una entrada inválida")


def self_test() -> None:
    """Demuestra que detecta escenarios faltantes/duplicados, enlaces y resumen."""
    matrix, plan, summaries = read_inputs()
    validate_texts(matrix, plan, summaries)

    scenario_lines = [line for line in plan.splitlines() if line.startswith("| TR-")]
    row_33 = next(line for line in scenario_lines if line.startswith("| TR-33 |"))
    missing_plan = plan.replace(row_33 + "\n", "", 1)
    _expect_rejected(
        "escenario faltante", "faltantes=['TR-33']", matrix, missing_plan,
        summaries,
    )

    duplicate_plan = plan + "\n" + row_33 + "\n"
    _expect_rejected(
        "escenario duplicado", "duplicados=['TR-33']", matrix,
        duplicate_plan, summaries,
    )

    unexpected_plan = plan.replace("| TR-33 |", "| TR-34 |", 1)
    _expect_rejected(
        "escenario inesperado", "inesperados=['TR-34']", matrix,
        unexpected_plan, summaries,
    )

    link_pattern = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)]+)\)")
    broken_matrix = matrix
    for match in link_pattern.finditer(matrix):
        raw_target = match.group(2)
        parsed = urlsplit(raw_target.strip().strip("<>"))
        if not parsed.scheme and not parsed.netloc:
            new_target = parsed.path + "__destino_inexistente__"
            if parsed.fragment:
                new_target += "#" + parsed.fragment
            broken_matrix = (
                matrix[:match.start(2)] + new_target + matrix[match.end(2):]
            )
            break
    else:
        raise AssertionError("no se encontró un enlace local para la prueba negativa")
    _expect_rejected(
        "enlace roto", "enlaces/anclas locales inválidos", broken_matrix,
        plan, summaries,
    )

    broken_anchor_matrix = matrix
    for match in link_pattern.finditer(matrix):
        raw_target = match.group(2)
        parsed = urlsplit(raw_target.strip().strip("<>"))
        if not parsed.scheme and not parsed.netloc and parsed.fragment:
            new_target = parsed.path + "#__ancla_inexistente__"
            broken_anchor_matrix = (
                matrix[:match.start(2)] + new_target + matrix[match.end(2):]
            )
            break
    else:
        raise AssertionError("no se encontró un enlace local con ancla para la prueba negativa")
    _expect_rejected(
        "ancla rota", "enlaces/anclas locales inválidos", broken_anchor_matrix,
        plan, summaries,
    )

    first_summary = SUMMARY_DOCS[1]
    wrong_summaries = dict(summaries)
    canonical = validate_texts(matrix, plan, summaries)["canonical"]
    incorrect_canonical = re.sub(r"clase 1 = \d+", "clase 1 = 999", canonical, count=1)
    assert incorrect_canonical != canonical, "la autoprueba debe alterar el resumen vigente"
    wrong_summaries[first_summary] = wrong_summaries[first_summary].replace(
        canonical, incorrect_canonical, 1
    )
    _expect_rejected(
        "resumen de clasificaciones incorrecto",
        f"resumen vigente no coincide exactamente con las filas en {first_summary.relative_to(ROOT)}",
        matrix, plan, wrong_summaries,
    )
    print("OK autoprueba documental: escenarios, enlace y resumen; sin escribir archivos")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args == ["--self-test"]:
        try:
            self_test()
        except (AssertionError, ValidationError) as exc:
            print(f"ERROR: autoprueba documental: {exc}", file=sys.stderr)
            return 1
        return 0
    if args:
        print("Uso: validar_matriz_integracion_avisos.py [--self-test]", file=sys.stderr)
        return 2

    matrix_text, plan_text, summary_texts = read_inputs()
    try:
        result = validate_texts(matrix_text, plan_text, summary_texts)
    except ValidationError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    counts = result["counts"]
    print(
        f"OK filas={result['rows']} ids_unicos={result['unique_ids']} columnas=12"
    )
    print(
        "OK clases="
        + ", ".join(f"{key}:{counts[key]}" for key in sorted(counts))
        + f" suma={sum(counts.values())}"
    )
    print(
        f"OK escenarios_TR={result['scenario_count']}/33 IDs=TR-01..TR-33 "
        "sin faltantes/duplicados/inesperados"
    )
    print(
        f"OK enlaces_locales={result['local_links']}/{EXPECTED_LOCAL_LINKS} "
        f"destinos_y_anclas_verificados={result['local_links']} rotos=0"
    )
    print("OK resumenes vigentes concordantes en matriz, README, registro de avisos y arquitectura")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
