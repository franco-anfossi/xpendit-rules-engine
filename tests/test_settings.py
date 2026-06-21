import pytest
from pydantic import ValidationError

from settings import MissingApiKeyError, load_settings


def test_loads_app_id_from_environment(monkeypatch):
    monkeypatch.setenv("OXR_APP_ID", "abc123")
    settings = load_settings(env_file=None)
    assert settings.app_id == "abc123"


def test_has_sensible_defaults(monkeypatch):
    monkeypatch.setenv("OXR_APP_ID", "abc123")
    settings = load_settings(env_file=None)
    assert settings.base_url == "https://openexchangerates.org/api"
    assert settings.timeout_seconds == 10.0


def test_missing_app_id_raises_missing_api_key_error(monkeypatch):
    monkeypatch.delenv("OXR_APP_ID", raising=False)
    with pytest.raises(MissingApiKeyError):
        load_settings(env_file=None)


def test_other_validation_errors_are_not_reported_as_missing_key(monkeypatch):
    monkeypatch.setenv("OXR_APP_ID", "abc")
    monkeypatch.setenv("OXR_TIMEOUT_SECONDS", "notafloat")
    with pytest.raises(ValidationError):
        load_settings(env_file=None)
