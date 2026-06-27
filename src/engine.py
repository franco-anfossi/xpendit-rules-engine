from collections.abc import Sequence
from datetime import date

from models import (
    Alert,
    AlertCode,
    Employee,
    Expense,
    Policy,
    Result,
    Status,
    most_severe,
)
from rates import RateProvider, UnknownCurrencyError, convert
from rules import default_rules
from rules.base import EvalContext, Outcome, PriorExpense, Rule


class RulesEngine:
    """Applies every rule to an expense and resolves the final status by severity."""

    def __init__(
        self,
        policy: Policy,
        rates: RateProvider,
        rules: Sequence[Rule] | None = None,
    ):
        self.policy = policy
        self.rates = rates
        self.rules = list(rules) if rules is not None else default_rules()

    def evaluate(
        self,
        expense: Expense,
        employee: Employee,
        reference_date: date,
        history: Sequence[Expense] = (),
    ) -> Result:
        try:
            table = self.rates.rates_for(expense.date)
            amount_base = convert(
                expense.amount, expense.currency, table, self.policy.base_currency
            )
        except UnknownCurrencyError:
            return Result(
                expense_id=expense.id,
                status=Status.PENDIENTE,
                alerts=[
                    Alert(
                        code=AlertCode.TASA_NO_DISPONIBLE,
                        message=(
                            f"No se pudo convertir '{expense.currency}' a "
                            f"'{self.policy.base_currency}'. Requiere revisión."
                        ),
                    )
                ],
            )

        ctx = EvalContext(
            expense=expense,
            employee=employee,
            policy=self.policy,
            reference_date=reference_date,
            amount_base=amount_base,
            history=self._convert_history(history),
        )
        outcomes = [
            outcome
            for rule in self.rules
            if (outcome := rule.evaluate(ctx)) is not None
        ]
        return self._resolve(expense.id, outcomes)

    def _convert_history(self, history: Sequence[Expense]) -> list[PriorExpense]:
        # Value each prior expense in the base currency using the rate for its own
        # date. One that can't be converted is dropped: it can't be summed, so it
        # simply doesn't count toward the cap.
        prior: list[PriorExpense] = []
        for past in history:
            try:
                table = self.rates.rates_for(past.date)
                amount_base = convert(
                    past.amount, past.currency, table, self.policy.base_currency
                )
            except UnknownCurrencyError:
                continue
            prior.append(PriorExpense(date=past.date, amount_base=amount_base))
        return prior

    def _resolve(self, expense_id: str, outcomes: list[Outcome]) -> Result:
        if not outcomes:
            return Result(expense_id=expense_id, status=Status.PENDIENTE, alerts=[])

        final = most_severe(o.status for o in outcomes)
        # Aggregate alerts from every non-approved rule, not only the winning status:
        # a rejected expense that is also too old shows both problems, giving the human
        # reviewer the full picture. Deliberate — the contract allows many alerts.
        alerts = [
            o.alert
            for o in outcomes
            if o.status is not Status.APROBADO and o.alert is not None
        ]
        return Result(expense_id=expense_id, status=final, alerts=alerts)
