from collections.abc import Mapping
from datetime import date
from decimal import Decimal, InvalidOperation

import httpx

from settings import Settings


class RateFetchError(Exception):
    """Raised when exchange rates cannot be fetched from the API."""


class OpenExchangeRatesClient:
    """Fetches exchange rates from Open Exchange Rates. Implements RateProvider."""

    def __init__(
        self,
        app_id: str,
        base_url: str = "https://openexchangerates.org/api",
        timeout: float = 10.0,
        client: httpx.Client | None = None,
    ):
        self._app_id = app_id
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._owns_client = client is None
        self._client = client or httpx.Client()

    @classmethod
    def from_settings(
        cls, settings: Settings, client: httpx.Client | None = None
    ) -> "OpenExchangeRatesClient":
        return cls(
            app_id=settings.app_id,
            base_url=settings.base_url,
            timeout=settings.timeout_seconds,
            client=client,
        )

    def close(self) -> None:
        """Close the HTTP client, but only if this instance created it."""
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> "OpenExchangeRatesClient":
        return self

    def __exit__(self, *exc_info) -> None:
        self.close()

    def rates_for(self, on: date) -> Mapping[str, Decimal]:
        url = f"{self._base_url}/historical/{on.isoformat()}.json"
        try:
            response = self._client.get(
                url,
                headers={"Authorization": f"Token {self._app_id}"},
                timeout=self._timeout,
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise RateFetchError(
                f"OXR returned {exc.response.status_code} for {on}"
            ) from exc
        except httpx.HTTPError as exc:
            raise RateFetchError(f"could not reach OXR for {on}: {exc}") from exc

        try:
            payload = response.json()
        except ValueError as exc:
            raise RateFetchError(f"invalid JSON from OXR for {on}") from exc

        rates = payload.get("rates")
        if not isinstance(rates, dict):
            raise RateFetchError(f"unexpected OXR response for {on}")

        try:
            return {
                currency: Decimal(str(value)) for currency, value in rates.items()
            }
        except InvalidOperation as exc:
            raise RateFetchError(f"non-numeric rate in OXR response for {on}") from exc
