"""Rule contract shared by every rule.

Defines the ``Rule`` Protocol, the ``Outcome`` returned by a rule (a status plus an
optional alert, or ``None`` when the rule does not apply), and the ``EvalContext`` passed
to every rule (expense, employee, policy, reference date, and pre-converted amount).

TODO(part-1): implement Rule Protocol, Outcome, EvalContext.
"""
