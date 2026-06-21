import argparse
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from batch.analyzer import analyze  # noqa: E402
from batch.caching import CachingRateProvider  # noqa: E402
from engine import RulesEngine  # noqa: E402
from batch.loader import load  # noqa: E402
from models import (  # noqa: E402
    AgingLimits,
    CategoryLimit,
    CostCenterRestriction,
    Policy,
)
from openexchange import OpenExchangeRatesClient  # noqa: E402
from batch.report import to_markdown  # noqa: E402
from settings import load_settings  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CSV = REPO_ROOT / "docs" / "gastos_historicos.csv"
DEFAULT_OUTPUT = REPO_ROOT / "ANALISIS.md"


def build_policy() -> Policy:
    """The example policy from the challenge brief."""
    return Policy(
        base_currency="USD",
        aging=AgingLimits(pending_days=30, rejected_days=60),
        category_limits={
            "food": CategoryLimit(approved_up_to=100, pending_up_to=150),
            "transport": CategoryLimit(approved_up_to=200, pending_up_to=200),
        },
        cost_center_restrictions=[
            CostCenterRestriction(
                cost_center="core_engineering", forbidden_category="food"
            ),
        ],
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze a batch of expenses.")
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--as-of", default=None, help="Reference date YYYY-MM-DD")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    reference_date = (
        date.fromisoformat(args.as_of) if args.as_of else date.today()
    )

    settings = load_settings()
    with OpenExchangeRatesClient.from_settings(settings) as client:
        engine = RulesEngine(build_policy(), CachingRateProvider(client))
        report = analyze(load(args.csv), engine, reference_date)

    markdown = to_markdown(report)
    args.output.write_text(markdown, encoding="utf-8")
    print(markdown)


if __name__ == "__main__":
    main()
