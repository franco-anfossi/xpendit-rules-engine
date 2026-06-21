from models import Alert, AlertCode, Status
from rules.base import EvalContext, Outcome


class CostCenterRule:
    """Reject expenses whose cost-center / category pair is forbidden by policy."""

    def evaluate(self, ctx: EvalContext) -> Outcome | None:
        for restriction in ctx.policy.cost_center_restrictions:
            if (
                restriction.cost_center == ctx.employee.cost_center
                and restriction.forbidden_category == ctx.expense.category
            ):
                return Outcome(
                    Status.RECHAZADO,
                    Alert(
                        code=AlertCode.POLITICA_CENTRO_COSTO,
                        message=(
                            f"El C.C. '{restriction.cost_center}' no puede reportar "
                            f"'{restriction.forbidden_category}'."
                        ),
                    ),
                )
        return None
