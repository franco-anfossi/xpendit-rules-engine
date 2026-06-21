from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from models import Alert, AlertCode, Employee, Expense


@dataclass(frozen=True)
class DuplicateGroup:
    amount: Decimal
    currency: str
    date: date
    expense_ids: list[str]
    same_employee: bool


@dataclass
class AnomalyReport:
    duplicate_groups: list[DuplicateGroup] = field(default_factory=list)
    negative_ids: list[str] = field(default_factory=list)
    alerts_by_expense: dict[str, list[Alert]] = field(default_factory=dict)


def detect(rows: list[tuple[Expense, Employee]]) -> AnomalyReport:
    report = AnomalyReport()

    by_key: dict[tuple, list[tuple[Expense, Employee]]] = defaultdict(list)
    for expense, employee in rows:
        by_key[(expense.amount, expense.currency, expense.date)].append(
            (expense, employee)
        )

    for (amount, currency, on), members in by_key.items():
        if len(members) < 2:
            continue
        ids = [expense.id for expense, _ in members]
        same_employee = len({employee.id for _, employee in members}) == 1
        report.duplicate_groups.append(
            DuplicateGroup(
                amount=amount,
                currency=currency,
                date=on,
                expense_ids=ids,
                same_employee=same_employee,
            )
        )
        for expense_id in ids:
            others = ", ".join(other for other in ids if other != expense_id)
            report.alerts_by_expense.setdefault(expense_id, []).append(
                Alert(
                    code=AlertCode.GASTO_DUPLICADO,
                    message=f"Gasto duplicado: mismo monto, moneda y fecha que {others}.",
                )
            )

    for expense, _ in rows:
        if expense.amount < 0:
            report.negative_ids.append(expense.id)
            report.alerts_by_expense.setdefault(expense.id, []).append(
                Alert(
                    code=AlertCode.MONTO_NEGATIVO,
                    message=(
                        f"Monto negativo ({expense.amount} {expense.currency}): "
                        "posible error de datos."
                    ),
                )
            )

    return report
