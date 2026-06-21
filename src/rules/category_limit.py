from models import Alert, AlertCode, Status
from rules.base import EvalContext, Outcome


class CategoryLimitRule:
    """Compare the converted amount against the policy limit for its category."""

    def evaluate(self, ctx: EvalContext) -> Outcome | None:
        limit = ctx.policy.category_limits.get(ctx.expense.category)
        if limit is None:
            return None

        amount = ctx.amount_base
        category = ctx.expense.category

        if amount <= limit.approved_up_to:
            return Outcome(Status.APROBADO)

        if amount <= limit.pending_up_to:
            return Outcome(
                Status.PENDIENTE,
                Alert(
                    code=AlertCode.LIMITE_CATEGORIA,
                    message=(
                        f"Gasto de '{category}' excede el límite aprobado. "
                        "Requiere revisión."
                    ),
                ),
            )

        return Outcome(
            Status.RECHAZADO,
            Alert(
                code=AlertCode.LIMITE_CATEGORIA,
                message=f"Gasto de '{category}' excede el límite permitido.",
            ),
        )
