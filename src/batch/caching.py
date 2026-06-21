from collections.abc import Mapping
from datetime import date
from decimal import Decimal

from rates import RateProvider


class CachingRateProvider:
    """Wraps a RateProvider and caches rates by date (one real call per unique date)."""

    def __init__(self, inner: RateProvider):
        self._inner = inner
        self._cache: dict[date, Mapping[str, Decimal]] = {}

    def rates_for(self, on: date) -> Mapping[str, Decimal]:
        if on not in self._cache:
            self._cache[on] = self._inner.rates_for(on)
        return self._cache[on]
