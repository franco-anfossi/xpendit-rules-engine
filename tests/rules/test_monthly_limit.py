from datetime import date
from decimal import Decimal

from models import (
    AgingLimits,
    AlertCode,
    Employee,
    Expense,
    MonthlyLimit,
    Policy,
    Status,
)
from rules.base import EvalContext, PriorExpense
from rules.monthly_limit import MonthlyLimitRule

_DEFAULT_LIMIT = MonthlyLimit(amount="2000", days=30)


def _ctx(
    *,
    amount_base,
    history=(),
    monthly_limit: MonthlyLimit | None = _DEFAULT_LIMIT,
    expense_date=date(2026, 6, 30),
) -> EvalContext:
    policy = Policy(
        base_currency="USD",
        aging=AgingLimits(pending_days=30, rejected_days=60),
        category_limits={},
        cost_center_restrictions=[],
        monthly_limit=monthly_limit,
    )
    return EvalContext(
        expense=Expense(
            id="g", amount="0", currency="USD", date=expense_date, category="food"
        ),
        employee=Employee(id="e", first_name="A", last_name="B", cost_center="x"),
        policy=policy,
        reference_date=expense_date,
        amount_base=Decimal(str(amount_base)),
        history=history,
    )


def test_policy_without_monthly_limit_does_not_apply():
    ctx = _ctx(amount_base="5000", monthly_limit=None)
    assert MonthlyLimitRule().evaluate(ctx) is None


def test_total_under_limit_does_not_apply():
    ctx = _ctx(
        amount_base="500",
        history=[PriorExpense(date(2026, 6, 20), Decimal("1000"))],
    )
    assert MonthlyLimitRule().evaluate(ctx) is None


def test_total_exactly_at_limit_does_not_apply():
    # 2000 exact is allowed; only spending *more than* 2000 rejects.
    ctx = _ctx(
        amount_base="1000",
        history=[PriorExpense(date(2026, 6, 20), Decimal("1000"))],
    )
    assert MonthlyLimitRule().evaluate(ctx) is None


def test_total_over_limit_is_rejected_with_alert():
    ctx = _ctx(
        amount_base="1000.01",
        history=[PriorExpense(date(2026, 6, 20), Decimal("1000"))],
    )
    outcome = MonthlyLimitRule().evaluate(ctx)
    assert outcome.status is Status.RECHAZADO
    assert outcome.alert.code is AlertCode.LIMITE_MENSUAL_EXCEDIDO


def test_history_outside_the_window_is_ignored():
    # 40 days before the expense -> outside the 30-day window, so total = 1500.
    ctx = _ctx(
        amount_base="1500",
        history=[PriorExpense(date(2026, 5, 21), Decimal("1000"))],
        expense_date=date(2026, 6, 30),
    )
    assert MonthlyLimitRule().evaluate(ctx) is None


def test_history_on_the_window_edge_is_counted():
    # Exactly 30 days before -> within the window: total = 1500 + 600 = 2100 > 2000.
    ctx = _ctx(
        amount_base="1500",
        history=[PriorExpense(date(2026, 5, 31), Decimal("600"))],
        expense_date=date(2026, 6, 30),
    )
    assert MonthlyLimitRule().evaluate(ctx).status is Status.RECHAZADO
