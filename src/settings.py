from pydantic import ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict


class MissingApiKeyError(Exception):
    """Raised when the Open Exchange Rates API key is not configured."""


class Settings(BaseSettings):
    """Runtime configuration, read from the environment / .env file."""

    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="OXR_", extra="ignore"
    )

    app_id: str
    base_url: str = "https://openexchangerates.org/api"
    timeout_seconds: float = 10.0


def load_settings(env_file: str | None = ".env") -> Settings:
    """Load settings, raising a clear error when the API key is missing."""
    try:
        return Settings(_env_file=env_file)
    except ValidationError as exc:
        app_id_missing = any(
            error["type"] == "missing" and error["loc"] == ("app_id",)
            for error in exc.errors()
        )
        if app_id_missing:
            raise MissingApiKeyError(
                "Open Exchange Rates API key not found. Set OXR_APP_ID in your "
                "environment or in a .env file (see .env.example)."
            ) from exc
        raise
