import argparse
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from batch.analyzer import analyze  # noqa: E402
from batch.caching import CachingRateProvider  # noqa: E402
from batch.loader import load  # noqa: E402
from batch.report import to_markdown  # noqa: E402
from engine import RulesEngine  # noqa: E402
from openexchange import OpenExchangeRatesClient  # noqa: E402
from policy_loader import load_policy  # noqa: E402
from settings import load_settings  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CSV = REPO_ROOT / "docs" / "gastos_historicos.csv"
DEFAULT_POLICY = REPO_ROOT / "policy.json"
DEFAULT_OUTPUT = REPO_ROOT / "ANALISIS.md"


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze a batch of expenses.")
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--policy", type=Path, default=DEFAULT_POLICY)
    parser.add_argument("--as-of", default=None, help="Reference date YYYY-MM-DD")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    reference_date = date.fromisoformat(args.as_of) if args.as_of else date.today()
    policy = load_policy(json.loads(args.policy.read_text(encoding="utf-8")))

    settings = load_settings()
    with OpenExchangeRatesClient.from_settings(settings) as client:
        engine = RulesEngine(policy, CachingRateProvider(client))
        report = analyze(load(args.csv), engine, reference_date)

    markdown = to_markdown(report)
    args.output.write_text(markdown, encoding="utf-8")
    print(markdown)


if __name__ == "__main__":
    main()
