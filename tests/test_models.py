from datetime import date
from decimal import Decimal

from models import (
    AgingLimits,
    Alert,
    AlertCode,
    CategoryLimit,
    CostCenterRestriction,
    Employee,
    Expense,
    Policy,
    Result,
    Status,
)


def test_status_is_a_string_enum_with_the_three_states():
    assert Status.APROBADO == "APROBADO"
    assert Status.PENDIENTE == "PENDIENTE"
    assert Status.RECHAZADO == "RECHAZADO"
    assert isinstance(Status.APROBADO, str)


def test_expense_amount_is_parsed_as_decimal():
    expense = Expense(
        id="g_001",
        amount="50.25",
        currency="USD",
        date="2026-06-01",
        category="food",
    )
    assert expense.amount == Decimal("50.25")
    assert isinstance(expense.amount, Decimal)
    assert expense.date == date(2026, 6, 1)


def test_expense_allows_negative_amounts():
    # Negative amounts are an anomaly detected later (Part 3), not a model error.
    expense = Expense(
        id="g_404",
        amount="-10",
        currency="USD",
        date="2026-06-01",
        category="food",
    )
    assert expense.amount == Decimal("-10")


def test_employee_holds_identity_and_cost_center():
    employee = Employee(
        id="e_001",
        first_name="Ana",
        last_name="Reyes",
        cost_center="core_engineering",
    )
    assert employee.cost_center == "core_engineering"
    assert employee.first_name == "Ana"


def test_policy_parses_nested_structure():
    policy = Policy(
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
    )
    assert policy.base_currency == "USD"
    assert policy.aging.rejected_days == 60
    assert policy.category_limits["food"].approved_up_to == Decimal("100")
    assert policy.cost_center_restrictions[0].forbidden_category == "food"


def test_result_to_output_matches_the_challenge_contract():
    result = Result(
        expense_id="g_123",
        status=Status.PENDIENTE,
        alerts=[
            Alert(
                code=AlertCode.LIMITE_ANTIGUEDAD,
                message="Gasto excede los 30 días. Requiere revisión.",
            )
        ],
    )
    assert result.to_output() == {
        "gasto_id": "g_123",
        "status": "PENDIENTE",
        "alertas": [
            {
                "codigo": "LIMITE_ANTIGUEDAD",
                "mensaje": "Gasto excede los 30 días. Requiere revisión.",
            }
        ],
    }


def test_approved_result_serializes_with_empty_alerts():
    result = Result(expense_id="g_125", status=Status.APROBADO, alerts=[])
    assert result.to_output() == {
        "gasto_id": "g_125",
        "status": "APROBADO",
        "alertas": [],
    }
