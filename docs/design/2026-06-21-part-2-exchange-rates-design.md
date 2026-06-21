# Design — Part 2: Exchange Rate Client

Date: 2026-06-21
Status: approved

## 1. Context and goals

Replace the Part 1 `MockRateProvider` with a real integration to the Open Exchange Rates
API, **without changing the engine, rules, models, or any Part 1 test**. Because the
`RateProvider` Protocol already exists, this is "implement the interface for real" and
inject it.

This part is weighted on **error handling and secrets handling**. Success means: the API
key never appears in code, URLs, or logs; failures surface as clear, specific exceptions;
and the client is fully testable without touching the network.

## 2. Decisions

- **HTTP**: `httpx` (first-class timeouts; built-in `MockTransport` for network-free tests).
- **Config / secrets**: `pydantic-settings` loading from environment / `.env`.
- **Pure client in Part 2.** The client does one thing: fetch rates for a date. No cache,
  no state. The N+1 optimization is a `CachingRateProvider` decorator built in Part 3.
- **Infra failure is distinct from business result.** Network/API failures raise
  exceptions; they are NOT degraded to `PENDIENTE`. A missing rate for a known-good
  response is still a business outcome (`UnknownCurrencyError` -> `PENDIENTE` + alert),
  handled by the engine as in Part 1.

## 3. Module layout

```
src/
├── settings.py          # Settings (pydantic-settings) + MissingApiKeyError   [NEW]
├── openexchange.py      # OpenExchangeRatesClient + RateFetchError            [NEW]
├── rates.py             # UNCHANGED: RateProvider, MockRateProvider, convert, UnknownCurrencyError
├── engine.py models.py rules/   # UNCHANGED
tests/
├── test_settings.py     # [NEW]
└── test_openexchange.py # [NEW] — httpx.MockTransport, no network
.env.example             # OXR_APP_ID=your_app_id_here                          [NEW]
```

`rates.py` stays a single module (still below the ~300-line split trigger).

## 4. Pieces

**`settings.py`** — the only place that reads the environment:

```python
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="OXR_", extra="ignore")
    app_id: str                                       # OXR_APP_ID (required)
    base_url: str = "https://openexchangerates.org/api"
    timeout_seconds: float = 10.0
```

A missing `OXR_APP_ID` raises `MissingApiKeyError` with an actionable message instead of a
raw pydantic `ValidationError`.

**`openexchange.py`** — the HTTP client, single responsibility, implements `RateProvider`:

```python
class OpenExchangeRatesClient:
    def __init__(self, app_id, base_url, timeout, client: httpx.Client | None = None): ...
    @classmethod
    def from_settings(cls, settings: Settings) -> "OpenExchangeRatesClient": ...
    def rates_for(self, on: date) -> Mapping[str, Decimal]: ...
```

The `httpx.Client` is injectable so tests can pass a `MockTransport`-backed client.

## 5. Data flow

```
Settings (env/.env) -> OpenExchangeRatesClient.from_settings(settings)

client.rates_for(date):
  GET {base_url}/historical/{YYYY-MM-DD}.json
  header: Authorization: Token <app_id>          # key NOT in the URL/query
  -> { "base": "USD", "rates": { "USD": 1, "CLP": 900.5, ... }, ... }
  -> { cur: Decimal(str(v)) for cur, v in rates.items() }   # precise, no float drift
```

- **Historical endpoint by date** (not `latest`): each expense converts with its own day's
  rate.
- **Key in the `Authorization: Token` header**, never the query string — avoids leaking it
  in logs, URL history, or error messages.
- OXR includes `USD: 1` in `rates`, so `convert()` finds the base with no special-casing.

## 6. Error handling

Two specific exceptions. Neither becomes `PENDIENTE` — infra failures propagate to the
orchestrator (Part 3 batch), where retries/logging live.

| Exception | Where | When |
|-----------|-------|------|
| `MissingApiKeyError` | `settings.py` | `OXR_APP_ID` absent when loading config |
| `RateFetchError` | `openexchange.py` | HTTP 401/403/429/5xx, timeout, connection error, or malformed response (no `rates`) |

```python
try:
    resp = self._client.get(url, headers=..., timeout=self._timeout)
    resp.raise_for_status()
except httpx.HTTPStatusError as e:      # 4xx/5xx
    raise RateFetchError(f"OXR returned {e.response.status_code} for {on}") from e
except httpx.HTTPError as e:            # timeout / connection
    raise RateFetchError(f"could not reach OXR for {on}: {e}") from e
```

`RateFetchError` always chains the cause (`from e`) to keep the original traceback.

## 7. Testing (no network)

`httpx.MockTransport` injects canned responses.

**`test_openexchange.py`**
- Parses a sample OXR response into a `Decimal` map (values are `Decimal` and precise).
- Hits `/historical/{date}.json` and sends the `Authorization: Token` header.
- `401` / `429` / `500` -> `RateFetchError`.
- Timeout / connection error -> `RateFetchError`.
- Response without `rates` -> `RateFetchError`.
- Fetched rates feed `convert()` correctly (e.g. 900 CLP -> 1 USD).

**`test_settings.py`**
- Loads `app_id` from the environment -> `Settings.app_id`.
- Missing `OXR_APP_ID` -> `MissingApiKeyError` with an actionable message.

## 8. Secrets and dependencies

- `.env` is already git-ignored; add a committed `.env.example` with
  `OXR_APP_ID=your_app_id_here`.
- README gains a configuration section (how to get the `app_id`, create `.env`).
- New dependencies: `httpx`, `pydantic-settings`.

## 9. Out of scope (Part 3)

- `CachingRateProvider` decorator + the N+1 optimization (group calls by unique date).
- The CLI / composition root and an optional live smoke script.
