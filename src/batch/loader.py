import csv
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from models import Employee, Expense


@dataclass(frozen=True)
class InvalidRow:
    line: int
    raw: Mapping[str, Any]
    reason: str


@dataclass(frozen=True)
class LoadResult:
    valid: list[tuple[Expense, Employee]]
    invalid: list[InvalidRow]


def load(path: str | Path) -> LoadResult:
    valid: list[tuple[Expense, Employee]] = []
    invalid: list[InvalidRow] = []
    with open(path, newline="", encoding="utf-8") as handle:
        # The header is line 1, so the first data row is line 2.
        for line, row in enumerate(csv.DictReader(handle), start=2):
            try:
                expense = Expense(
                    id=row["gasto_id"],
                    amount=row["monto"],
                    currency=row["moneda"],
                    date=row["fecha"],
                    category=row["categoria"],
                )
                employee = Employee(
                    id=row["empleado_id"],
                    first_name=row["empleado_nombre"],
                    last_name=row["empleado_apellido"],
                    cost_center=row["empleado_cost_center"],
                )
            except (ValidationError, KeyError) as exc:
                invalid.append(InvalidRow(line=line, raw=row, reason=str(exc)))
                continue
            valid.append((expense, employee))
    return LoadResult(valid=valid, invalid=invalid)
