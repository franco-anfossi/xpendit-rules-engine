from datetime import date

from batch.analyzer import analyze
from batch.loader import InvalidRow, LoadResult
from engine import RulesEngine
from models import AlertCode, Status

REF = date(2026, 6, 6)


def sales(make_employee, emp="e1"):
    return make_employee(id=emp, cost_center="sales_team")


def test_counts_statuses_and_merges_anomalies(
    policy, rates, make_expense, make_employee
):
    valid = [
        # unique, within policy -> APROBADO
        (
            make_expense(id="r1", amount="50", expense_date=date(2026, 6, 1)),
            sales(make_employee),
        ),
        # duplicate pair (same amount/currency/date) -> both PENDIENTE by anomaly
        (
            make_expense(id="r2", amount="50", expense_date=date(2026, 6, 5)),
            sales(make_employee, "e1"),
        ),
        (
            make_expense(id="r3", amount="50", expense_date=date(2026, 6, 5)),
            sales(make_employee, "e2"),
        ),
        # food over hard limit -> RECHAZADO
        (
            make_expense(id="r4", amount="200", expense_date=date(2026, 6, 2)),
            sales(make_employee),
        ),
        # food middle band -> PENDIENTE by policy
        (
            make_expense(id="r5", amount="120", expense_date=date(2026, 6, 3)),
            sales(make_employee),
        ),
    ]
    load_result = LoadResult(
        valid=valid, invalid=[InvalidRow(line=99, raw={}, reason="bad")]
    )

    report = analyze(load_result, RulesEngine(policy, rates), REF)

    assert report.status_counts[Status.APROBADO] == 1
    assert report.status_counts[Status.PENDIENTE] == 3
    assert report.status_counts[Status.RECHAZADO] == 1
    assert report.anomaly_driven_pending == 2
    assert len(report.duplicate_groups) == 1
    assert len(report.invalid_rows) == 1
    assert report.naive_calls == 5
    assert report.optimized_calls == 4  # unique dates: 06-01, 06-05, 06-02, 06-03
    assert report.reference_date == REF
    assert report.reason_counts[AlertCode.GASTO_DUPLICADO] == 2  # the duplicate pair


def test_negative_amount_becomes_pending(policy, rates, make_expense, make_employee):
    valid = [
        (
            make_expense(id="n1", amount="-5", expense_date=date(2026, 6, 1)),
            sales(make_employee),
        ),
    ]

    report = analyze(
        LoadResult(valid=valid, invalid=[]), RulesEngine(policy, rates), REF
    )

    assert report.negative_ids == ["n1"]
    assert report.status_counts[Status.PENDIENTE] == 1
