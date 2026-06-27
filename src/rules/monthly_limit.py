from models import Alert, AlertCode, Status
from rules.base import EvalContext, Outcome


class MonthlyLimitRule:
    """Reject an expense when it pushes the employee's rolling spend over the cap."""

    def evaluate(self, ctx: EvalContext) -> Outcome | None:
        limit = ctx.policy.monthly_limit
        if limit is None:
            return None

        total = ctx.amount_base + sum(
            prior.amount_base
            for prior in ctx.history
            if 0 <= (ctx.expense.date - prior.date).days <= limit.days
        )
        if total > limit.amount:
            return Outcome(
                Status.RECHAZADO,
                Alert(
                    code=AlertCode.LIMITE_MENSUAL_EXCEDIDO,
                    message=(
                        f"El empleado superó el límite de {limit.amount} "
                        f"{ctx.policy.base_currency} en {limit.days} días."
                    ),
                ),
            )
        return None
