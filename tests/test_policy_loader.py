import json
from decimal import Decimal
from pathlib import Path

from policy_loader import load_policy

BUNDLED_POLICY = Path(__file__).parents[1] / "policy.json"

RAW = {
    "moneda_base": "USD",
    "limite_antiguedad": {"pendiente_dias": 30, "rechazado_dias": 60},
    "limites_por_categoria": {
        "food": {"aprobado_hasta": 100, "pendiente_hasta": 150},
        "transport": {"aprobado_hasta": 200, "pendiente_hasta": 200},
    },
    "reglas_centro_costo": [
        {"cost_center": "core_engineering", "categoria_prohibida": "food"}
    ],
}


def test_maps_spanish_json_to_the_english_policy_model():
    policy = load_policy(RAW)

    assert policy.base_currency == "USD"
    assert policy.aging.pending_days == 30
    assert policy.aging.rejected_days == 60
    assert policy.category_limits["food"].approved_up_to == Decimal("100")
    assert policy.category_limits["transport"].pending_up_to == Decimal("200")
    restriction = policy.cost_center_restrictions[0]
    assert restriction.cost_center == "core_engineering"
    assert restriction.forbidden_category == "food"


def test_maps_the_monthly_limit_when_present():
    raw = {**RAW, "limite_mensual_empleado": {"monto": 2000, "dias": 30}}

    policy = load_policy(raw)

    assert policy.monthly_limit is not None
    assert policy.monthly_limit.amount == Decimal("2000")
    assert policy.monthly_limit.days == 30


def test_monthly_limit_is_none_when_absent():
    assert load_policy(RAW).monthly_limit is None


def test_bundled_policy_json_loads():
    policy = load_policy(json.loads(BUNDLED_POLICY.read_text(encoding="utf-8")))

    assert "food" in policy.category_limits
    assert policy.base_currency == "USD"
    assert policy.monthly_limit is not None
    assert policy.monthly_limit.amount == Decimal("2000")
