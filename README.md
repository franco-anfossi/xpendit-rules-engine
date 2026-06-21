# Xpendit Rules Engine

Expense rules engine built for the Xpendit technical challenge. It validates expenses
against a company policy and returns one of three states: `APROBADO`, `PENDIENTE`, or
`RECHAZADO`, together with any alerts.

The project is built in three parts:

1. **Part 1 — Pure rules engine.** Core validation logic with no I/O; external data
   (exchange rates) is injected. Exhaustive unit tests.
2. **Part 2 — Exchange rate client.** Real integration with the Open Exchange Rates API.
3. **Part 3 — Batch analyzer.** Processes a historical CSV, detects anomalies, and
   produces `ANALISIS.md`.

> Status: Parts 1 and 2 complete (rules engine + Open Exchange Rates client). Part 3 pending.

## Requirements

- Python >= 3.13
- [uv](https://docs.astral.sh/uv/)

## Setup

```bash
uv sync
```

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
