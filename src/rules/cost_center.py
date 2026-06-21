from models import Alert, AlertCode, Status
from rules.base import EvalContext, Outcome


class CostCenterRule:
    """Reject expenses whose cost-center / category pair is forbidden by policy."""

    def evaluate(self, ctx: EvalContext) -> Outcome | None:
        for rule in ctx.policy.cost_center_rules:
            if (
                rule.cost_center == ctx.employee.cost_center
                and rule.forbidden_category == ctx.expense.category
            ):
                return Outcome(
                    Status.RECHAZADO,
                    Alert(
                        code=AlertCode.POLITICA_CENTRO_COSTO,
                        message=(
                            f"El C.C. '{rule.cost_center}' no puede reportar "
                            f"'{rule.forbidden_category}'."
                        ),
                    ),
                )
        return None
