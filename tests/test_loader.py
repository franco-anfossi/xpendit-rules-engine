from datetime import date
from decimal import Decimal
from pathlib import Path

from batch.loader import load

REAL_CSV = Path(__file__).parents[1] / "docs" / "gastos_historicos.csv"

HEADER = (
    "gasto_id,empleado_id,empleado_nombre,empleado_apellido,"
    "empleado_cost_center,categoria,monto,moneda,fecha"
)


def write_csv(tmp_path, *rows):
    path = tmp_path / "gastos.csv"
    path.write_text("\n".join([HEADER, *rows]) + "\n", encoding="utf-8")
    return path


def test_valid_row_maps_spanish_columns_to_english_models(tmp_path):
    path = write_csv(
        tmp_path, "g_001,e_002,Bruno,Soto,sales_team,food,50,USD,2026-06-01"
    )

    result = load(path)

    assert result.invalid == []
    assert len(result.valid) == 1
    expense, employee = result.valid[0]
    assert expense.id == "g_001"
    assert expense.amount == Decimal("50")
    assert expense.currency == "USD"
    assert expense.date == date(2026, 6, 1)
    assert expense.category == "food"
    assert employee.id == "e_002"
    assert employee.first_name == "Bruno"
    assert employee.last_name == "Soto"
    assert employee.cost_center == "sales_team"


def test_invalid_rows_are_set_aside_with_a_reason(tmp_path):
    path = write_csv(
        tmp_path,
        "g_001,e_002,Bruno,Soto,sales_team,food,50,USD,2026-06-01",
        "g_002,e_002,Bruno,Soto,sales_team,food,oops,USD,2026-06-01",  # bad amount
        "g_003,e_002,Bruno,Soto,sales_team,food,30,USD,not-a-date",  # bad date
    )

    result = load(path)

    assert len(result.valid) == 1
    assert result.valid[0][0].id == "g_001"
    assert len(result.invalid) == 2
    assert {row.line for row in result.invalid} == {3, 4}  # header is line 1
    assert all(row.reason for row in result.invalid)


def test_negative_amount_is_valid_not_invalid(tmp_path):
    path = write_csv(
        tmp_path, "g_404,e_002,Bruno,Soto,sales_team,food,-10,USD,2026-06-01"
    )

    result = load(path)

    assert result.invalid == []
    assert result.valid[0][0].amount == Decimal("-10")


def test_loads_the_real_historical_csv():
    result = load(REAL_CSV)

    assert len(result.valid) == 50
    assert result.invalid == []
