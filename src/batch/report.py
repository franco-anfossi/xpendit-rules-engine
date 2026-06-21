from dataclasses import dataclass
from datetime import date

from batch.anomalies import DuplicateGroup
from batch.loader import InvalidRow
from models import Status


@dataclass
class Report:
    reference_date: date
    status_counts: dict[Status, int]
    anomaly_driven_pending: int
    duplicate_groups: list[DuplicateGroup]
    negative_ids: list[str]
    invalid_rows: list[InvalidRow]
    naive_calls: int
    optimized_calls: int


def to_markdown(report: Report) -> str:
    counts = report.status_counts
    lines = [
        f"# Análisis de Gastos — al {report.reference_date.isoformat()}",
        "",
        "## Desglose por estado",
        f"- APROBADO: {counts[Status.APROBADO]}",
        f"- PENDIENTE: {counts[Status.PENDIENTE]} "
        f"({report.anomaly_driven_pending} por anomalía)",
        f"- RECHAZADO: {counts[Status.RECHAZADO]}",
        "",
        "## Anomalías detectadas",
        f"### Duplicados exactos: {len(report.duplicate_groups)} grupos",
    ]

    for group in report.duplicate_groups:
        confidence = "alta confianza" if group.same_employee else "baja confianza"
        ids = ", ".join(group.expense_ids)
        lines.append(
            f"- {group.amount} {group.currency} {group.date.isoformat()} "
            f"→ {ids} ({confidence})"
        )

    lines.append(f"### Montos negativos: {len(report.negative_ids)}")
    lines.extend(f"- {negative_id}" for negative_id in report.negative_ids)

    lines += ["", f"## Filas inválidas descartadas: {len(report.invalid_rows)}"]
    lines.extend(f"- línea {row.line}: {row.reason}" for row in report.invalid_rows)

    lines += [
        "",
        "## Optimización N+1",
        "Las tasas solo dependen de la fecha, así que el cliente real se "
        "envuelve en un `CachingRateProvider` (decorador sobre `RateProvider`) "
        "que cachea por fecha: una sola llamada real por fecha única, en lugar "
        "de una por gasto.",
        "",
        f"- Naive: {report.naive_calls} llamadas (una por gasto).",
        f"- Optimizado: {report.optimized_calls} llamadas (una por fecha única).",
    ]
    return "\n".join(lines) + "\n"
