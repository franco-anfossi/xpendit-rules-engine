from collections.abc import Iterable
from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import Any

from pydantic import BaseModel


class Status(StrEnum):
    """Final state assigned to an expense by the rules engine."""

    APROBADO = "APROBADO"
    PENDIENTE = "PENDIENTE"
    RECHAZADO = "RECHAZADO"


_SEVERITY = {Status.APROBADO: 0, Status.PENDIENTE: 1, Status.RECHAZADO: 2}


def most_severe(statuses: Iterable[Status]) -> Status:
    """Return the most severe status (RECHAZADO > PENDIENTE > APROBADO)."""
    return max(statuses, key=_SEVERITY.__getitem__)


class AlertCode(StrEnum):
    """Stable codes for the alerts a rule can raise."""

    LIMITE_ANTIGUEDAD = "LIMITE_ANTIGUEDAD"
    LIMITE_CATEGORIA = "LIMITE_CATEGORIA"
    POLITICA_CENTRO_COSTO = "POLITICA_CENTRO_COSTO"
    TASA_NO_DISPONIBLE = "TASA_NO_DISPONIBLE"
    GASTO_DUPLICADO = "GASTO_DUPLICADO"
    MONTO_NEGATIVO = "MONTO_NEGATIVO"
    LIMITE_MENSUAL_EXCEDIDO = "LIMITE_MENSUAL_EXCEDIDO"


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


class CostCenterRestriction(BaseModel):
    """A category forbidden for a given cost center."""

    cost_center: str
    forbidden_category: str


class MonthlyLimit(BaseModel):
    """Rolling per-employee spending cap (in the policy base currency)."""

    amount: Decimal
    days: int


class Policy(BaseModel):
    """The set of rules a company defines to control spending."""

    base_currency: str
    aging: AgingLimits
    category_limits: dict[str, CategoryLimit]
    cost_center_restrictions: list[CostCenterRestriction]
    monthly_limit: MonthlyLimit | None = None


class Alert(BaseModel):
    """A note attached to a non-approved expense for the human reviewer."""

    code: AlertCode
    message: str


class Result(BaseModel):
    """The outcome of validating one expense."""

    expense_id: str
    status: Status
    alerts: list[Alert]

    def to_output(self) -> dict[str, Any]:
        """Render the result in the Spanish shape required by the challenge."""
        return {
            "gasto_id": self.expense_id,
            "status": self.status.value,
            "alertas": [
                {"codigo": alert.code.value, "mensaje": alert.message}
                for alert in self.alerts
            ],
        }
