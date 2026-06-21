from datetime import date, timedelta

from engine import RulesEngine
from models import AlertCode, Status

REFERENCE = date(2026, 6, 1)


def codes(result):
    return {alert.code for alert in result.alerts}


def test_recent_small_in_policy_expense_is_approved(
    policy, rates, make_expense, make_employee
):
    engine = RulesEngine(policy, rates)
    result = engine.evaluate(
        make_expense(amount="50", category="food", expense_date=REFERENCE),
        make_employee(cost_center="sales_team"),
        reference_date=REFERENCE,
    )
    assert result.status is Status.APROBADO
    assert result.alerts == []


def test_rejected_takes_priority_over_pending(
    policy, rates, make_expense, make_employee
):
    # Old (45 days -> PENDIENTE) AND food over hard limit (-> RECHAZADO).
    result = RulesEngine(policy, rates).evaluate(
        make_expense(
            amount="200", category="food", expense_date=REFERENCE - timedelta(days=45)
        ),
        make_employee(cost_center="sales_team"),
        reference_date=REFERENCE,
    )
    assert result.status is Status.RECHAZADO


def test_pending_takes_priority_over_approved(
    policy, rates, make_expense, make_employee
):
    result = RulesEngine(policy, rates).evaluate(
        make_expense(amount="120", category="food", expense_date=REFERENCE),
        make_employee(cost_center="sales_team"),
        reference_date=REFERENCE,
    )
    assert result.status is Status.PENDIENTE
    assert AlertCode.LIMITE_CATEGORIA in codes(result)


def test_alerts_are_aggregated_from_all_non_approved_rules(
    policy, rates, make_expense, make_employee
):
    result = RulesEngine(policy, rates).evaluate(
        make_expense(
            amount="200", category="food", expense_date=REFERENCE - timedelta(days=45)
        ),
        make_employee(cost_center="sales_team"),
        reference_date=REFERENCE,
    )
    assert codes(result) == {AlertCode.LIMITE_ANTIGUEDAD, AlertCode.LIMITE_CATEGORIA}


def test_cost_center_prohibition_is_rejected(
    policy, rates, make_expense, make_employee
):
    result = RulesEngine(policy, rates).evaluate(
        make_expense(amount="10", category="food", expense_date=REFERENCE),
        make_employee(cost_center="core_engineering"),
        reference_date=REFERENCE,
    )
    assert result.status is Status.RECHAZADO
    assert AlertCode.POLITICA_CENTRO_COSTO in codes(result)


def test_amount_is_converted_before_applying_limits(
    policy, rates, make_expense, make_employee
):
    # 135000 CLP / 900 = 150 USD -> within food pending band (PENDIENTE), not rejected.
    result = RulesEngine(policy, rates).evaluate(
        make_expense(
            amount="135000", currency="CLP", category="food", expense_date=REFERENCE
        ),
        make_employee(cost_center="sales_team"),
        reference_date=REFERENCE,
    )
    assert result.status is Status.PENDIENTE


def test_unknown_currency_is_pending_with_alert(
    policy, rates, make_expense, make_employee
):
    result = RulesEngine(policy, rates).evaluate(
        make_expense(amount="10", currency="JPY", expense_date=REFERENCE),
        make_employee(cost_center="sales_team"),
        reference_date=REFERENCE,
    )
    assert result.status is Status.PENDIENTE
    assert codes(result) == {AlertCode.TASA_NO_DISPONIBLE}


def test_output_contract_from_a_real_evaluation(
    policy, rates, make_expense, make_employee
):
    result = RulesEngine(policy, rates).evaluate(
        make_expense(id="g_124", amount="50", category="food", expense_date=REFERENCE),
        make_employee(cost_center="core_engineering"),
        reference_date=REFERENCE,
    )
    assert result.to_output() == {
        "gasto_id": "g_124",
        "status": "RECHAZADO",
        "alertas": [
            {
                "codigo": "POLITICA_CENTRO_COSTO",
                "mensaje": "El C.C. 'core_engineering' no puede reportar 'food'.",
            }
        ],
    }


def test_default_to_pending_when_no_rule_applies(
    policy, rates, make_expense, make_employee
):
    engine = RulesEngine(policy, rates, rules=[])
    result = engine.evaluate(
        make_expense(amount="10", category="food", expense_date=REFERENCE),
        make_employee(cost_center="sales_team"),
        reference_date=REFERENCE,
    )
    assert result.status is Status.PENDIENTE
    assert result.alerts == []
