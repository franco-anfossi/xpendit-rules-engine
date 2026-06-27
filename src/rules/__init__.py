from rules.aging import AgingRule
from rules.base import Rule
from rules.category_limit import CategoryLimitRule
from rules.cost_center import CostCenterRule
from rules.monthly_limit import MonthlyLimitRule


def default_rules() -> list[Rule]:
    """The standard set of rules applied by the engine, in evaluation order."""
    return [
        AgingRule(),
        CategoryLimitRule(),
        CostCenterRule(),
        MonthlyLimitRule(),
    ]
