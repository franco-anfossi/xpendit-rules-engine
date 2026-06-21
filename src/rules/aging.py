from models import AlertCode
from rules.base import EvalContext, Outcome, classify_band


class AgingRule:
    """Classify an expense by its age, using the policy aging thresholds."""

    def evaluate(self, ctx: EvalContext) -> Outcome | None:
        days = (ctx.reference_date - ctx.expense.date).days
        aging = ctx.policy.aging
        return classify_band(
            days,
            aging.pending_days,
            aging.rejected_days,
            code=AlertCode.LIMITE_ANTIGUEDAD,
            pending_message=(
                f"Gasto excede los {aging.pending_days} días. Requiere revisión."
            ),
            rejected_message=f"Gasto excede los {aging.rejected_days} días.",
        )
