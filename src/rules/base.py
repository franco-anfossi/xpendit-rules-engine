from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Protocol

from models import Alert, Employee, Expense, Policy, Status


@dataclass(frozen=True)
class EvalContext:
    """Everything a rule needs to evaluate an expense."""

    expense: Expense
    employee: Employee
    policy: Policy
    reference_date: date
    amount_base: Decimal


@dataclass(frozen=True)
class Outcome:
    """A rule's verdict: a status and an optional alert."""

    status: Status
    alert: Alert | None = None


class Rule(Protocol):
    """A single business rule applied to an expense."""

    def evaluate(self, ctx: EvalContext) -> Outcome | None:
        """Return an ``Outcome``, or ``None`` if the rule does not apply."""
        ...
