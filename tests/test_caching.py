from datetime import date
from decimal import Decimal

from batch.caching import CachingRateProvider


class CountingProvider:
    def __init__(self, rates):
        self.calls = []
        self._rates = rates

    def rates_for(self, on):
        self.calls.append(on)
        return self._rates


def test_returns_inner_rates():
    inner = CountingProvider({"USD": Decimal("1"), "CLP": Decimal("900")})
    provider = CachingRateProvider(inner)

    assert provider.rates_for(date(2026, 6, 1))["CLP"] == Decimal("900")


def test_calls_inner_once_per_unique_date():
    inner = CountingProvider({"USD": Decimal("1")})
    provider = CachingRateProvider(inner)
    d1, d2 = date(2026, 6, 1), date(2026, 6, 2)

    provider.rates_for(d1)
    provider.rates_for(d1)
    provider.rates_for(d2)
    provider.rates_for(d1)

    assert inner.calls == [d1, d2]
