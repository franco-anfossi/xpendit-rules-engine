from datetime import date
from decimal import Decimal

import httpx
import pytest

from openexchange import OpenExchangeRatesClient, RateFetchError
from rates import convert
from settings import Settings

ON = date(2026, 6, 1)


def make_client(handler, app_id="test_key"):
    transport = httpx.MockTransport(handler)
    return OpenExchangeRatesClient(app_id, client=httpx.Client(transport=transport))


def test_parses_rates_as_decimal():
    def handler(request):
        return httpx.Response(
            200, json={"base": "USD", "rates": {"USD": 1, "CLP": 900.5, "EUR": 0.91}}
        )

    rates = make_client(handler).rates_for(ON)
    assert rates["CLP"] == Decimal("900.5")
    assert isinstance(rates["CLP"], Decimal)


def test_requests_historical_endpoint_with_auth_header():
    captured = {}

    def handler(request):
        captured["url"] = str(request.url)
        captured["auth"] = request.headers.get("Authorization")
        return httpx.Response(200, json={"rates": {"USD": 1}})

    make_client(handler, app_id="secret123").rates_for(ON)
    assert captured["url"].endswith("/historical/2026-06-01.json")
    assert captured["auth"] == "Token secret123"


@pytest.mark.parametrize("status", [401, 403, 429, 500])
def test_http_error_status_raises_rate_fetch_error(status):
    def handler(request):
        return httpx.Response(status, json={"error": True})

    with pytest.raises(RateFetchError):
        make_client(handler).rates_for(ON)


def test_connection_error_raises_rate_fetch_error():
    def handler(request):
        raise httpx.ConnectError("boom")

    with pytest.raises(RateFetchError):
        make_client(handler).rates_for(ON)


def test_response_without_rates_raises_rate_fetch_error():
    def handler(request):
        return httpx.Response(200, json={"error": "not_found"})

    with pytest.raises(RateFetchError):
        make_client(handler).rates_for(ON)


def test_non_numeric_rate_value_raises_rate_fetch_error():
    def handler(request):
        return httpx.Response(200, json={"rates": {"USD": 1, "CLP": "oops"}})

    with pytest.raises(RateFetchError):
        make_client(handler).rates_for(ON)


def test_fetched_rates_feed_convert():
    def handler(request):
        return httpx.Response(200, json={"rates": {"USD": 1, "CLP": 900}})

    rates = make_client(handler).rates_for(ON)
    assert convert(Decimal("900"), "CLP", rates, "USD") == Decimal("1")


def test_invalid_json_body_raises_rate_fetch_error():
    def handler(request):
        return httpx.Response(200, text="not json")

    with pytest.raises(RateFetchError):
        make_client(handler).rates_for(ON)


def test_from_settings_wires_configuration():
    settings = Settings(
        app_id="key42", base_url="https://example.test/api/", timeout_seconds=3.0
    )
    client = OpenExchangeRatesClient.from_settings(settings)
    assert client._app_id == "key42"
    assert client._base_url == "https://example.test/api"
    assert client._timeout == 3.0
