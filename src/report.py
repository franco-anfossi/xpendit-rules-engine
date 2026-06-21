from dataclasses import dataclass
from datetime import date

from anomalies import DuplicateGroup
from loader import InvalidRow
from models import Status


@dataclass
class Report:
    reference_date: date
    status_counts: dict[Status, int]
    anomaly_driven_pending: int
    duplicate_groups: list[DuplicateGroup]
    negative_ids: list[str]
    invalid_rows: list[InvalidRow]
    naive_calls: int
    optimized_calls: int
