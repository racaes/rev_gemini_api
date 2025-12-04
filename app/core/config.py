"""Application configuration management."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import AnyUrl, Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Env-driven parameters for the FastAPI service."""

    gemini_secure_1psid: str | None = Field(None, alias="GEMINI_SECURE_1PSID")
    gemini_secure_1psidts: str | None = Field(None, alias="GEMINI_SECURE_1PSIDTS")
    gemini_cookie_path: Path | None = Field(None, alias="GEMINI_COOKIE_PATH")
    gemini_proxy: AnyUrl | None = Field(None, alias="GEMINI_PROXY")
    default_model: str = Field("gemini-2.5-flash", alias="DEFAULT_MODEL")
    log_level: str = Field("INFO", alias="LOG_LEVEL")
    auto_close: bool = Field(False, alias="GEMINI_AUTO_CLOSE")
    close_delay: int = Field(300, alias="GEMINI_CLOSE_DELAY")
    auto_refresh: bool = Field(True, alias="GEMINI_AUTO_REFRESH")
    model_aliases: dict[str, str] = Field(
        default_factory=lambda: {
            # OpenAI-style names
            "gpt-4o-mini": "gemini-2.5-flash",
            "gpt-4o": "gemini-2.5-pro",
            "gpt-4.1-mini": "gemini-3.0-pro",
            # Custom model names from VS Code settings
            "gemini-flash": "gemini-2.5-flash",
            "gemini-pro": "gemini-2.5-pro",
            "gemini-3-pro": "gemini-3.0-pro",
        }
    )

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @model_validator(mode="before")
    @classmethod
    def _blank_strings_to_none(cls, data: Any) -> Any:
        """Allow optional env vars to be left blank in .env files."""
        if isinstance(data, dict):
            for key in ("GEMINI_SECURE_1PSID", "GEMINI_SECURE_1PSIDTS", "GEMINI_COOKIE_PATH", "GEMINI_PROXY"):
                if key in data and isinstance(data[key], str) and data[key].strip() == "":
                    data[key] = None
        return data

    def resolve_model(self, requested: str | None) -> str:
        """Return a Gemini model header for a requested OpenAI-style name."""
        if not requested:
            return self.default_model
        if requested in self.model_aliases:
            return self.model_aliases[requested]
        return requested


settings = Settings()  # type: ignore[call-arg]
