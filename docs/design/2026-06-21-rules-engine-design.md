# Design — Xpendit Rules Engine

Date: 2026-06-21
Status: approved (Part 1)

## 1. Context and goals

Xpendit technical challenge. We build an expense **rules engine** in three parts that
build on each other. The deliverable is evaluated on **correctness, design, separation of
concerns, test quality, and handling of errors and secrets** — not just on "it works".

Key product decision: this is shipped as a **library + CLI**, not an HTTP API (the
challenge does not require one). The core is transport-agnostic, so exposing it over HTTP
later would be trivial — but building that now would be scope creep.

## 2. Architecture

```
   Expense + Employee + Policy
            |
            v
   RulesEngine ── runs every Rule independently ──> [Outcome, ...]
            |        (each: APROBADO / PENDIENTE / RECHAZADO / None)
            v
   Resolver (by severity: RECHAZADO > PENDIENTE > APROBADO) ──> final status + alerts
            |
            v
   Result { expense_id, status, alerts[] }
```

Two `Protocol` interfaces are the backbone of extensibility:

- **`Rule`** — `evaluate(ctx) -> Outcome | None`. Adding a rule = a new small class added
  to the engine's rule list. The engine and other rules don't change. `None` means
  "rule does not apply to this expense".
- **`RateProvider`** — `rates_for(date) -> Mapping[str, Decimal]`. A `MockRateProvider`
  serves Part 1 (and stays forever as the test double); the real Open Exchange Rates
  client implements the same interface in Part 2. The engine never knows which one it has.

## 3. Module layout (Part 1)

```
src/
├── models.py            # Expense, Employee, Policy, Result, Alert, Status (pydantic v2)
├── engine.py            # RulesEngine: runs rules + resolves final status
├── rates.py             # RateProvider (Protocol) + MockRateProvider
└── rules/
    ├── base.py          # Rule (Protocol), Outcome, EvalContext
    ├── aging.py         # Rule 1: expense age
    ├── category_limit.py# Rule 2: per-category amount limits (policy-driven)
    └── cost_center.py   # Rule 3: cost-center / category prohibitions
tests/                   # mirrors src/, focused on rules/ and engine
```

Parts 2 and 3 are intentionally not scaffolded yet.

## 4. Rules (policy-driven, "level 1" flexibility)

Rule *types* live in code; all their *values* come from the `Policy` JSON. Adding a new
category limit or a new cost-center prohibition is data-only, no code change. A fully
data-driven rule DSL is deliberately **out of scope** (over-engineering for 3 rule types).

| Rule | Source in policy | Behaviour |
|------|------------------|-----------|
| Aging | `limite_antiguedad.{pendiente_dias, rechazado_dias}` | `0..pend` APROBADO, `pend+1..rech` PENDIENTE, `>rech` RECHAZADO. Reference "today" is **injected** (no `datetime.now()` in core). Applies to every expense. |
| Category limit | `limites_por_categoria.<cat>.{aprobado_hasta, pendiente_hasta}` | Generic over any category with a limit. Compares the **amount converted to base currency**. Categories without a limit → rule does not apply. |
| Cost center | `reglas_centro_costo[]` (`cost_center` + `categoria_prohibida`) | Match → RECHAZADO. |

### Final status resolution
- Any RECHAZADO → RECHAZADO.
- Else any PENDIENTE → PENDIENTE.
- Else any APROBADO → APROBADO.
- Else (no rule applied) → PENDIENTE, no alerts (defensive fallback; in practice aging
  always produces a verdict, so this is unreachable — noted on purpose).

### Alerts
All alerts from non-approved outcomes are aggregated, so a human reviewer sees the full
picture even when several rules fire.

## 5. Data flow and money

- The engine converts `amount` to the policy base currency **once**, using the injected
  `RateProvider`, and places the result in `EvalContext`. Rules read `ctx.amount_base`;
  no rule talks to the provider directly, keeping rules pure and trivial to test.
- Money uses **`Decimal`**, never `float`, to avoid rounding errors.

## 6. Error handling

- **Unknown currency / missing rate** → engine catches it and returns PENDIENTE with an
  alert ("could not convert"), instead of crashing. Graceful degradation.
- **Category without a limit** → rule returns `None` (not an error).
- Input validation lives at the edges (pydantic). Part 1 constructs valid inputs; dirty
  CSV handling is Part 3's loader.

## 7. Data contract vs code identifiers

External contracts follow the challenge spec verbatim: CSV columns and policy JSON keys
are in Spanish (`gasto_id`, `moneda_base`, ...), and output values are fixed strings
(`APROBADO`/`PENDIENTE`/`RECHAZADO`, alert codes like `LIMITE_ANTIGUEDAD`). Python code
identifiers are in **English**, bridged via pydantic field aliases.

## 8. Testing strategy

- One test file per rule, exhaustive on **boundaries** (aging at 0/30/31/60/61 days;
  category at the exact threshold values; cost-center match/no-match).
- `pytest.mark.parametrize` for the boundary tables.
- `test_engine.py`: severity resolution, multi-alert aggregation, default case.
- All tests inject `MockRateProvider` → no network, fully reproducible.
