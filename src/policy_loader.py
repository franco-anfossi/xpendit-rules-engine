from collections.abc import Mapping
from typing import Any

from models import (
    AgingLimits,
    CategoryLimit,
    CostCenterRestriction,
    MonthlyLimit,
    Policy,
)


def load_policy(raw: Mapping[str, Any]) -> Policy:
    """Map the challenge's Spanish policy JSON onto the English Policy model."""
    monthly = raw.get("limite_mensual_empleado")
    return Policy(
        base_currency=raw["moneda_base"],
        aging=AgingLimits(
            pending_days=raw["limite_antiguedad"]["pendiente_dias"],
            rejected_days=raw["limite_antiguedad"]["rechazado_dias"],
        ),
        category_limits={
            category: CategoryLimit(
                approved_up_to=limits["aprobado_hasta"],
                pending_up_to=limits["pendiente_hasta"],
            )
            for category, limits in raw["limites_por_categoria"].items()
        },
        cost_center_restrictions=[
            CostCenterRestriction(
                cost_center=restriction["cost_center"],
                forbidden_category=restriction["categoria_prohibida"],
            )
            for restriction in raw["reglas_centro_costo"]
        ],
        monthly_limit=(
            MonthlyLimit(amount=monthly["monto"], days=monthly["dias"])
            if monthly is not None
            else None
        ),
    )
