from collections.abc import Mapping
from datetime import date
from decimal import Decimal
from typing import Protocol


class UnknownCurrencyError(Exception):
    """Raised when a currency has no available exchange rate."""


class RateProvider(Protocol):
    """Source of exchange rates relative to USD for a given date."""

    def rates_for(self, on: date) -> Mapping[str, Decimal]:
        """Return ``{currency: units per 1 USD}`` for the given date."""
        ...


class MockRateProvider:
    """In-memory rate provider for tests; returns the same rates for any date."""

    def __init__(self, rates: Mapping[str, Decimal]):
        self._rates = dict(rates)

    def rates_for(self, on: date) -> Mapping[str, Decimal]:
        return self._rates


def convert(
    amount: Decimal, currency: str, rates: Mapping[str, Decimal], base: str
) -> Decimal:
    """Convert ``amount`` from ``currency`` to ``base`` using USD-relative rates."""
    try:
        from_rate = rates[currency]
        base_rate = rates[base]
    except KeyError as exc:
        raise UnknownCurrencyError(f"no rate for {exc}") from exc
    return amount * base_rate / from_rate
