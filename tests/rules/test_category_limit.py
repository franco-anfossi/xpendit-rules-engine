import pytest

from models import AlertCode, Status
from rules.category_limit import CategoryLimitRule


def test_category_without_limit_does_not_apply(make_context):
    ctx = make_context(category="software", amount_base="9999")
    assert CategoryLimitRule().evaluate(ctx) is None


@pytest.mark.parametrize("amount", ["0", "50", "100"])
def test_amount_within_approved_limit_is_approved(make_context, amount):
    ctx = make_context(category="food", amount_base=amount)
    outcome = CategoryLimitRule().evaluate(ctx)
    assert outcome.status is Status.APROBADO
    assert outcome.alert is None


@pytest.mark.parametrize("amount", ["101", "150"])
def test_amount_between_limits_is_pending_with_alert(make_context, amount):
    ctx = make_context(category="food", amount_base=amount)
    outcome = CategoryLimitRule().evaluate(ctx)
    assert outcome.status is Status.PENDIENTE
    assert outcome.alert.code is AlertCode.LIMITE_CATEGORIA


@pytest.mark.parametrize("amount", ["151", "1000"])
def test_amount_above_pending_limit_is_rejected_with_alert(make_context, amount):
    ctx = make_context(category="food", amount_base=amount)
    outcome = CategoryLimitRule().evaluate(ctx)
    assert outcome.status is Status.RECHAZADO
    assert outcome.alert.code is AlertCode.LIMITE_CATEGORIA


def test_transport_has_a_zero_width_pending_band(make_context):
    # transport has approved_up_to == pending_up_to == 200, so there is no PENDIENTE
    # band: 200 approves, 201 rejects (guards the 200/201 off-by-one).
    assert (
        CategoryLimitRule()
        .evaluate(make_context(category="transport", amount_base="200"))
        .status
        is Status.APROBADO
    )
    assert (
        CategoryLimitRule()
        .evaluate(make_context(category="transport", amount_base="201"))
        .status
        is Status.RECHAZADO
    )
