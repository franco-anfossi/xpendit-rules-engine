from datetime import date, timedelta
from decimal import Decimal

import pytest

from models import (
    AgingLimits,
    AlertCode,
    CategoryLimit,
    Employee,
    Expense,
    Policy,
    Status,
)
from rules.aging import AgingRule
from rules.base import EvalContext

REFERENCE = date(2026, 6, 30)

POLICY = Policy(
    base_currency="USD",
    aging=AgingLimits(pending_days=30, rejected_days=60),
    category_limits={"food": CategoryLimit(approved_up_to="100", pending_up_to="150")},
    cost_center_restrictions=[],
)


def context_for_age(days: int) -> EvalContext:
    expense = Expense(
        id="g_1",
        amount="10",
        currency="USD",
        date=REFERENCE - timedelta(days=days),
        category="food",
    )
    employee = Employee(
        id="e_1", first_name="A", last_name="B", cost_center="sales_team"
    )
    return EvalContext(
        expense=expense,
        employee=employee,
        policy=POLICY,
        reference_date=REFERENCE,
        amount_base=Decimal("10"),
    )


@pytest.mark.parametrize("days", [0, 15, 30])
def test_recent_expense_is_approved(days):
    outcome = AgingRule().evaluate(context_for_age(days))
    assert outcome.status is Status.APROBADO
    assert outcome.alert is None


@pytest.mark.parametrize("days", [31, 45, 60])
def test_aging_between_thresholds_is_pending_with_alert(days):
    outcome = AgingRule().evaluate(context_for_age(days))
    assert outcome.status is Status.PENDIENTE
    assert outcome.alert.code is AlertCode.LIMITE_ANTIGUEDAD


@pytest.mark.parametrize("days", [61, 90])
def test_very_old_expense_is_rejected_with_alert(days):
    outcome = AgingRule().evaluate(context_for_age(days))
    assert outcome.status is Status.RECHAZADO
    assert outcome.alert.code is AlertCode.LIMITE_ANTIGUEDAD
