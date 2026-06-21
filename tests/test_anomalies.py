from datetime import date
from decimal import Decimal

from batch.anomalies import detect
from models import AlertCode


def codes_for(result, expense_id):
    return [alert.code for alert in result.alerts_by_expense.get(expense_id, [])]


def test_exact_duplicates_are_detected(make_expense, make_employee):
    rows = [
        (
            make_expense(id="g_001", amount="50", expense_date=date(2026, 6, 1)),
            make_employee(id="e1"),
        ),
        (
            make_expense(id="g_011", amount="50", expense_date=date(2026, 6, 1)),
            make_employee(id="e2"),
        ),
        (
            make_expense(id="g_002", amount="99", expense_date=date(2026, 6, 2)),
            make_employee(id="e1"),
        ),
    ]

    result = detect(rows)

    assert len(result.duplicate_groups) == 1
    group = result.duplicate_groups[0]
    assert set(group.expense_ids) == {"g_001", "g_011"}
    assert AlertCode.GASTO_DUPLICADO in codes_for(result, "g_001")
    assert AlertCode.GASTO_DUPLICADO in codes_for(result, "g_011")
    assert "g_002" not in result.alerts_by_expense


def test_different_employees_is_low_confidence(make_expense, make_employee):
    rows = [
        (
            make_expense(id="g_001", amount="50", expense_date=date(2026, 6, 1)),
            make_employee(id="e1"),
        ),
        (
            make_expense(id="g_011", amount="50", expense_date=date(2026, 6, 1)),
            make_employee(id="e2"),
        ),
    ]

    assert detect(rows).duplicate_groups[0].same_employee is False


def test_same_employee_is_high_confidence(make_expense, make_employee):
    rows = [
        (
            make_expense(id="g_a", amount="50", expense_date=date(2026, 6, 1)),
            make_employee(id="e1"),
        ),
        (
            make_expense(id="g_b", amount="50", expense_date=date(2026, 6, 1)),
            make_employee(id="e1"),
        ),
    ]

    assert detect(rows).duplicate_groups[0].same_employee is True


def test_duplicate_message_excludes_the_expenses_own_id(make_expense, make_employee):
    rows = [
        (
            make_expense(id="g_001", amount="50", expense_date=date(2026, 6, 1)),
            make_employee(id="e1"),
        ),
        (
            make_expense(id="g_011", amount="50", expense_date=date(2026, 6, 1)),
            make_employee(id="e2"),
        ),
    ]

    message = detect(rows).alerts_by_expense["g_001"][0].message

    assert "g_011" in message
    assert "g_001" not in message


def test_duplicate_group_exposes_its_key(make_expense, make_employee):
    rows = [
        (
            make_expense(
                id="g_001", amount="120", currency="USD", expense_date=date(2026, 5, 27)
            ),
            make_employee(id="e1"),
        ),
        (
            make_expense(
                id="g_002", amount="120", currency="USD", expense_date=date(2026, 5, 27)
            ),
            make_employee(id="e1"),
        ),
    ]

    group = detect(rows).duplicate_groups[0]

    assert group.amount == Decimal("120")
    assert group.currency == "USD"
    assert group.date == date(2026, 5, 27)


def test_negative_amounts_are_detected(make_expense, make_employee):
    rows = [
        (
            make_expense(id="g_neg", amount="-10", expense_date=date(2026, 6, 1)),
            make_employee(id="e1"),
        ),
    ]

    result = detect(rows)

    assert result.negative_ids == ["g_neg"]
    assert AlertCode.MONTO_NEGATIVO in codes_for(result, "g_neg")


def test_clean_data_has_no_anomalies(make_expense, make_employee):
    rows = [
        (
            make_expense(id="g_1", amount="50", expense_date=date(2026, 6, 1)),
            make_employee(id="e1"),
        ),
        (
            make_expense(id="g_2", amount="60", expense_date=date(2026, 6, 2)),
            make_employee(id="e2"),
        ),
    ]

    result = detect(rows)

    assert result.duplicate_groups == []
    assert result.negative_ids == []
    assert result.alerts_by_expense == {}
