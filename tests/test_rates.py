from datetime import date
from decimal import Decimal

import pytest

from rates import MockRateProvider, UnknownCurrencyError, convert


def test_convert_same_currency_is_identity():
    assert convert(Decimal("100"), "USD", {"USD": Decimal("1")}, "USD") == Decimal(
        "100"
    )


def test_convert_to_base_uses_usd_relative_rates():
    rates = {"USD": Decimal("1"), "CLP": Decimal("900")}
    # 900 CLP / 900 (CLP per USD) = 1 USD
    assert convert(Decimal("900"), "CLP", rates, "USD") == Decimal("1")


def test_convert_raises_on_unknown_currency():
    with pytest.raises(UnknownCurrencyError):
        convert(Decimal("10"), "JPY", {"USD": Decimal("1")}, "USD")


def test_mock_rate_provider_returns_rates_regardless_of_date():
    provider = MockRateProvider({"USD": Decimal("1"), "EUR": Decimal("0.5")})
    assert provider.rates_for(date(2026, 1, 1)) == {
        "USD": Decimal("1"),
        "EUR": Decimal("0.5"),
    }
