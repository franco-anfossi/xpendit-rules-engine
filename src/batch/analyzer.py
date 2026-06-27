from collections import defaultdict
from datetime import date

from batch import anomalies
from batch.loader import LoadResult
from batch.report import Report
from engine import RulesEngine
from models import Alert, AlertCode, Expense, Result, Status, most_severe


def _merge(result: Result, anomaly_alerts: list[Alert]) -> Result:
    """Fold anomaly alerts into a result: anomalies raise it to at least PENDIENTE."""
    if not anomaly_alerts:
        return result
    status = most_severe([result.status, Status.PENDIENTE])
    return Result(
        expense_id=result.expense_id,
        status=status,
        alerts=list(result.alerts) + anomaly_alerts,
    )


def analyze(
    load_result: LoadResult, engine: RulesEngine, reference_date: date
) -> Report:
    anomaly = anomalies.detect(load_result.valid)
    counts = {Status.APROBADO: 0, Status.PENDIENTE: 0, Status.RECHAZADO: 0}
    anomaly_driven_pending = 0
    reason_counts: dict[AlertCode, int] = defaultdict(int)

    expenses_by_employee: dict[str, list[Expense]] = defaultdict(list)
    for expense, employee in load_result.valid:
        expenses_by_employee[employee.id].append(expense)

    for expense, employee in load_result.valid:
        history = [
            other for other in expenses_by_employee[employee.id] if other is not expense
        ]
        result = engine.evaluate(expense, employee, reference_date, history)
        anomaly_alerts = anomaly.alerts_by_expense.get(expense.id, [])
        merged = _merge(result, anomaly_alerts)
        counts[merged.status] += 1
        if (
            anomaly_alerts
            and result.status is Status.APROBADO
            and merged.status is Status.PENDIENTE
        ):
            anomaly_driven_pending += 1
        for alert in merged.alerts:
            reason_counts[alert.code] += 1

    unique_dates = {expense.date for expense, _ in load_result.valid}
    return Report(
        reference_date=reference_date,
        status_counts=counts,
        anomaly_driven_pending=anomaly_driven_pending,
        reason_counts=dict(reason_counts),
        duplicate_groups=anomaly.duplicate_groups,
        negative_ids=anomaly.negative_ids,
        invalid_rows=load_result.invalid,
        naive_calls=len(load_result.valid),
        optimized_calls=len(unique_dates),
    )
