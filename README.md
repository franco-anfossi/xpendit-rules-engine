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

> Status: Part 1 complete (pure rules engine + unit tests). Parts 2 and 3 pending.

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

Part 2 will require an Open Exchange Rates API key, provided via a `.env` file
(see `.env.example`). Not needed yet.
