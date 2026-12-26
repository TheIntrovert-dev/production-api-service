import json
from typing import Annotated

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

INSECURE_SECRET_VALUES = frozenset(
    {
        "",
        "development-only-change-this-secret",
        "replace-this-with-a-long-random-secret",
        "changeme",
        "secret",
    }
)


class Settings(BaseSettings):
    app_name: str = "Production API Service"
    environment: str = "development"
    debug: bool = False
    secret_key: str = "development-only-change-this-secret"
    access_token_expire_minutes: int = 30
    database_url: str = "sqlite:///./app.db"
    cors_origins: Annotated[list[str], NoDecode] = ["http://localhost:3000"]

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, str):
            stripped = value.strip()
            if stripped.startswith("["):
                parsed = json.loads(stripped)
                if isinstance(parsed, list):
                    return [str(origin).strip() for origin in parsed if str(origin).strip()]
            return [origin.strip() for origin in stripped.split(",") if origin.strip()]
        return value

    @model_validator(mode="after")
    def validate_production_settings(self) -> "Settings":
        if self.environment.strip().lower() == "production":
            if self.secret_key.strip() in INSECURE_SECRET_VALUES or len(self.secret_key) < 32:
                raise ValueError(
                    "SECRET_KEY must be set to a unique random value of at least 32 characters "
                    "when ENVIRONMENT is production."
                )
            if self.debug:
                raise ValueError("DEBUG must be false when ENVIRONMENT is production.")
            if "*" in self.cors_origins:
                raise ValueError(
                    "CORS_ORIGINS must not contain '*' when credentials are enabled in production."
                )
        return self


settings = Settings()
