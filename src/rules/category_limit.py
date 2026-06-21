from models import AlertCode
from rules.base import EvalContext, Outcome, classify_band


class CategoryLimitRule:
    """Compare the converted amount against the policy limit for its category."""

    def evaluate(self, ctx: EvalContext) -> Outcome | None:
        limit = ctx.policy.category_limits.get(ctx.expense.category)
        if limit is None:
            return None

        category = ctx.expense.category
        return classify_band(
            ctx.amount_base,
            limit.approved_up_to,
            limit.pending_up_to,
            code=AlertCode.LIMITE_CATEGORIA,
            pending_message=(
                f"Gasto de '{category}' excede el límite aprobado. Requiere revisión."
            ),
            rejected_message=f"Gasto de '{category}' excede el límite permitido.",
        )
