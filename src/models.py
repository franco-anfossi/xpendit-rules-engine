"""Domain models: Expense, Employee, Policy, and the validation Result.

Pydantic v2 models in English. The Spanish data contract (CSV columns, policy JSON keys,
required output shape) is handled at the boundaries, not here:
- input parsing lives in the loaders,
- the required output shape is produced by ``Result.to_output()``.

Money is represented with ``Decimal``.
"""

from datetime import date
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel


class Status(str, Enum):
    """Final state assigned to an expense by the rules engine."""

    APROBADO = "APROBADO"
    PENDIENTE = "PENDIENTE"
    RECHAZADO = "RECHAZADO"


class AlertCode(str, Enum):
    """Stable codes for the alerts a rule can raise."""

    LIMITE_ANTIGUEDAD = "LIMITE_ANTIGUEDAD"
    LIMITE_CATEGORIA = "LIMITE_CATEGORIA"
    POLITICA_CENTRO_COSTO = "POLITICA_CENTRO_COSTO"


class Expense(BaseModel):
    """An expense reported by an employee."""

    id: str
    amount: Decimal
    currency: str
    date: date
    category: str


class Employee(BaseModel):
    """The employee who reported an expense."""

    id: str
    first_name: str
    last_name: str
    cost_center: str


class AgingLimits(BaseModel):
    """Day thresholds for the expense-age rule."""

    pending_days: int
    rejected_days: int


class CategoryLimit(BaseModel):
    """Amount thresholds (in the policy base currency) for a category."""

    approved_up_to: Decimal
    pending_up_to: Decimal


class CostCenterRule(BaseModel):
    """A category forbidden for a given cost center."""

    cost_center: str
    forbidden_category: str


class Policy(BaseModel):
    """The set of rules a company defines to control spending."""

    base_currency: str
    aging: AgingLimits
    category_limits: dict[str, CategoryLimit]
    cost_center_rules: list[CostCenterRule]


class Alert(BaseModel):
    """A note attached to a non-approved expense for the human reviewer."""

    code: AlertCode
    message: str


class Result(BaseModel):
    """The outcome of validating one expense."""

    expense_id: str
    status: Status
    alerts: list[Alert]

    def to_output(self) -> dict:
        """Render the result in the Spanish shape required by the challenge."""
        return {
            "gasto_id": self.expense_id,
            "status": self.status.value,
            "alertas": [
                {"codigo": alert.code.value, "mensaje": alert.message}
                for alert in self.alerts
            ],
        }
