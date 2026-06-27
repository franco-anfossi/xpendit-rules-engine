from dataclasses import dataclass
from datetime import date

from batch.anomalies import DuplicateGroup
from batch.loader import InvalidRow
from models import AlertCode, Status

_REASON_LABELS = {
    AlertCode.LIMITE_ANTIGUEDAD: "Antigüedad",
    AlertCode.LIMITE_CATEGORIA: "Límite de categoría",
    AlertCode.POLITICA_CENTRO_COSTO: "Centro de costo",
    AlertCode.TASA_NO_DISPONIBLE: "Tasa no disponible",
    AlertCode.GASTO_DUPLICADO: "Duplicado",
    AlertCode.MONTO_NEGATIVO: "Monto negativo",
    AlertCode.LIMITE_MENSUAL_EXCEDIDO: "Límite mensual",
}


@dataclass
class Report:
    reference_date: date
    status_counts: dict[Status, int]
    anomaly_driven_pending: int
    reason_counts: dict[AlertCode, int]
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
        "## Motivos de rechazo / pendiente",
        "_Gastos que gatillaron cada regla (un gasto puede gatillar varias)._",
    ]
    for code, total in sorted(
        report.reason_counts.items(), key=lambda kv: kv[1], reverse=True
    ):
        lines.append(f"- {_REASON_LABELS.get(code, code.value)}: {total}")

    lines += [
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
        "---",
        "## Nota técnica: optimización N+1",
        "Las tasas solo dependen de la fecha, así que el cliente real se "
        "envuelve en un `CachingRateProvider` (decorador sobre `RateProvider`) "
        "que cachea por fecha: una sola llamada real por fecha única, en lugar "
        "de una por gasto. Cada llamada ya trae todas las monedas del día.",
        "",
        f"- Naive: {report.naive_calls} llamadas (una por gasto).",
        f"- Optimizado: {report.optimized_calls} llamadas (una por fecha única).",
    ]
    return "\n".join(lines) + "\n"
