from datetime import date
from decimal import Decimal

from batch.anomalies import DuplicateGroup
from batch.loader import InvalidRow
from batch.report import Report, to_markdown
from models import Status


def sample_report():
    return Report(
        reference_date=date(2026, 6, 6),
        status_counts={Status.APROBADO: 10, Status.PENDIENTE: 5, Status.RECHAZADO: 2},
        anomaly_driven_pending=2,
        duplicate_groups=[
            DuplicateGroup(
                Decimal("120"), "USD", date(2026, 5, 27), ["g_002", "g_012"], True
            ),
            DuplicateGroup(
                Decimal("50"), "USD", date(2026, 6, 1), ["g_001", "g_011"], False
            ),
        ],
        negative_ids=[],
        invalid_rows=[InvalidRow(line=5, raw={}, reason="bad amount")],
        naive_calls=50,
        optimized_calls=25,
    )


def test_markdown_includes_reference_date_and_status_breakdown():
    md = to_markdown(sample_report())
    assert "2026-06-06" in md
    assert "APROBADO" in md and "10" in md
    assert "PENDIENTE" in md and "5" in md
    assert "RECHAZADO" in md and "2" in md


def test_markdown_lists_duplicates_with_confidence():
    md = to_markdown(sample_report())
    assert "g_002" in md and "g_012" in md
    assert "alta" in md  # same-employee group
    assert "baja" in md  # different-employee group


def test_markdown_includes_invalid_rows_and_n_plus_one_numbers():
    md = to_markdown(sample_report())
    assert "5" in md  # invalid row line / pending count
    assert "50" in md and "25" in md  # naive vs optimized calls
