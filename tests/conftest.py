from datetime import date
from decimal import Decimal

import pytest

from models import (
    AgingLimits,
    CategoryLimit,
    CostCenterRestriction,
    Employee,
    Expense,
    MonthlyLimit,
    Policy,
)
from rates import MockRateProvider
from rules.base import EvalContext


@pytest.fixture
def policy() -> Policy:
    return Policy(
        base_currency="USD",
        aging=AgingLimits(pending_days=30, rejected_days=60),
        category_limits={
            "food": CategoryLimit(approved_up_to="100", pending_up_to="150"),
            "transport": CategoryLimit(approved_up_to="200", pending_up_to="200"),
        },
        cost_center_restrictions=[
            CostCenterRestriction(
                cost_center="core_engineering", forbidden_category="food"
            ),
        ],
        monthly_limit=MonthlyLimit(amount="2000", days=30),
    )


@pytest.fixture
def rates() -> MockRateProvider:
    return MockRateProvider(
        {
            "USD": Decimal("1"),
            "CLP": Decimal("900"),
            "EUR": Decimal("0.5"),
            "MXN": Decimal("20"),
        }
    )


@pytest.fixture
def make_expense():
    def _make(
        *,
        id="g_1",
        amount="10",
        currency="USD",
        expense_date=date(2026, 6, 1),
        category="food",
    ) -> Expense:
        return Expense(
            id=id,
            amount=str(amount),
            currency=currency,
            date=expense_date,
            category=category,
        )

    return _make


@pytest.fixture
def make_employee():
    def _make(*, id="e_1", cost_center="sales_team") -> Employee:
        return Employee(id=id, first_name="A", last_name="B", cost_center=cost_center)

    return _make


@pytest.fixture
def make_context(policy, make_expense, make_employee):
    def _make(
        *,
        amount_base="0",
        category="food",
        cost_center="sales_team",
        currency="USD",
        expense_date=date(2026, 6, 1),
        reference_date=date(2026, 6, 1),
        history=(),
    ) -> EvalContext:
        # Expense.amount is irrelevant here; rules read amount_base, set below.
        return EvalContext(
            expense=make_expense(
                currency=currency, expense_date=expense_date, category=category
            ),
            employee=make_employee(cost_center=cost_center),
            policy=policy,
            reference_date=reference_date,
            amount_base=Decimal(str(amount_base)),
            history=history,
        )

    return _make
