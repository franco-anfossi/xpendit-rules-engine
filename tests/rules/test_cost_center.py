from models import AlertCode, Status
from rules.cost_center import CostCenterRule


def test_forbidden_pair_is_rejected_with_alert(make_context):
    ctx = make_context(cost_center="core_engineering", category="food")
    outcome = CostCenterRule().evaluate(ctx)
    assert outcome.status is Status.RECHAZADO
    assert outcome.alert.code is AlertCode.POLITICA_CENTRO_COSTO


def test_same_cost_center_with_allowed_category_does_not_apply(make_context):
    ctx = make_context(cost_center="core_engineering", category="software")
    assert CostCenterRule().evaluate(ctx) is None


def test_forbidden_category_for_a_different_cost_center_does_not_apply(make_context):
    ctx = make_context(cost_center="sales_team", category="food")
    assert CostCenterRule().evaluate(ctx) is None
