"""RulesEngine: runs every rule over an expense and resolves the final status.

Converts the amount to the policy base currency once (via an injected ``RateProvider``),
builds the ``EvalContext``, runs all rules, and resolves the final status by severity.

TODO(part-1): implement the engine and the severity resolver.
"""
