# Xpendit Rules Engine

[![CI](https://github.com/franco-anfossi/xpendit-rules-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/franco-anfossi/xpendit-rules-engine/actions/workflows/ci.yml)

Expense rules engine built for the Xpendit technical challenge. It validates expenses
against a company policy and returns one of three states: `APROBADO`, `PENDIENTE`, or
`RECHAZADO`, together with any alerts.

The project is built in three parts:

1. **Part 1 — Pure rules engine.** Core validation logic with no I/O; external data
   (exchange rates) is injected. Exhaustive unit tests.
2. **Part 2 — Exchange rate client.** Real integration with the Open Exchange Rates API.
3. **Part 3 — Batch analyzer.** Processes a historical CSV, detects anomalies, and
   produces `ANALISIS.md`.

> Status: complete (rules engine + Open Exchange Rates client + batch analyzer).

## Requirements

- **[uv](https://docs.astral.sh/uv/)** — the only tool you need to install by hand. It
  manages the virtual environment, the dependencies, and the Python toolchain.
- **Python 3.13+** — you do **not** need to install this yourself: `uv` downloads the
  required interpreter automatically. (3.13 is the declared minimum; earlier versions are
  not supported.)

### Installing uv

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# macOS (Homebrew)
brew install uv

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Other methods are in the [uv installation docs](https://docs.astral.sh/uv/getting-started/installation/).

## Setup

```bash
uv sync
```

This creates an isolated virtual environment, installs the locked dependencies, and
downloads the required Python version if it is missing — no manual Python or `pip` steps.

## Running the tests

```bash
uv run pytest
```

## Configuration

The exchange-rate client (Part 2) needs an Open Exchange Rates API key:

1. Create a free account and get your `app_id` at
   <https://openexchangerates.org/account/app-ids>.
2. Copy `.env.example` to `.env` and set your key:

   ```bash
   cp .env.example .env
   # then edit .env:
   # OXR_APP_ID=your_app_id_here
   ```

`.env` is git-ignored and never committed. The key is sent to the API in an
`Authorization` header (never in the URL), so it does not leak into logs.

## Running the batch analyzer

Processes `docs/gastos_historicos.csv`, applies the policy rules, detects anomalies, and
writes `ANALISIS.md` (also printed to stdout). Requires the API key (above).

```bash
uv run python scripts/analizar.py
```

The policy is read from `policy.json` (the format shown in the brief), so it can be edited
without touching code.

Options:

- `--as-of YYYY-MM-DD` — reference date for the age rule (default: today). The generated
  report records it, so the run is reproducible.
- `--csv <path>` — input file (default: the bundled historical CSV).
- `--policy <path>` — policy file (default: the bundled `policy.json`).
- `--output <path>` — where to write the report (default: `ANALISIS.md`).
