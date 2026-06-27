from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Protocol

from models import Alert, AlertCode, Employee, Expense, Policy, Status


@dataclass(frozen=True)
class PriorExpense:
    """A same-employee expense already converted to the policy base currency."""

    date: date
    amount_base: Decimal


@dataclass(frozen=True)
class EvalContext:
    """Everything a rule needs to evaluate an expense."""

    expense: Expense
    employee: Employee
    policy: Policy
    reference_date: date
    amount_base: Decimal
    # Same-employee expenses (excluding this one), pre-converted to base currency.
    history: Sequence[PriorExpense] = field(default_factory=tuple)


@dataclass(frozen=True)
class Outcome:
    """A rule's verdict: a status and an optional alert."""

    status: Status
    alert: Alert | None = None


def classify_band(
    value: Decimal | int,
    approved_up_to: Decimal | int,
    pending_up_to: Decimal | int,
    *,
    code: AlertCode,
    pending_message: str,
    rejected_message: str,
) -> Outcome:
    """Classify a value into APROBADO / PENDIENTE / RECHAZADO by two thresholds."""
    if value <= approved_up_to:
        return Outcome(Status.APROBADO)
    if value <= pending_up_to:
        return Outcome(Status.PENDIENTE, Alert(code=code, message=pending_message))
    return Outcome(Status.RECHAZADO, Alert(code=code, message=rejected_message))


class Rule(Protocol):
    """A single business rule applied to an expense."""

    def evaluate(self, ctx: EvalContext) -> Outcome | None:
        """Return an ``Outcome``, or ``None`` if the rule does not apply."""
        ...
