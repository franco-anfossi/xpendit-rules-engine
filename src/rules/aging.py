from models import Alert, AlertCode, Status
from rules.base import EvalContext, Outcome


class AgingRule:
    """Classify an expense by its age, using the policy aging thresholds."""

    def evaluate(self, ctx: EvalContext) -> Outcome | None:
        days = (ctx.reference_date - ctx.expense.date).days
        aging = ctx.policy.aging

        if days <= aging.pending_days:
            return Outcome(Status.APROBADO)

        if days <= aging.rejected_days:
            return Outcome(
                Status.PENDIENTE,
                Alert(
                    code=AlertCode.LIMITE_ANTIGUEDAD,
                    message=(
                        f"Gasto excede los {aging.pending_days} días. "
                        "Requiere revisión."
                    ),
                ),
            )

        return Outcome(
            Status.RECHAZADO,
            Alert(
                code=AlertCode.LIMITE_ANTIGUEDAD,
                message=f"Gasto excede los {aging.rejected_days} días.",
            ),
        )
