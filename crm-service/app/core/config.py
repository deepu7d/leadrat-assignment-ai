from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration, all overridable through environment variables."""

    model_config = SettingsConfigDict(env_file=("../.env", ".env"), extra="ignore")

    app_name: str = "CRM Service"
    app_version: str = "1.0.0"

    # postgresql+asyncpg://user:password@host:port/dbname
    database_url: str = "postgresql+asyncpg://crm:crm@localhost:5432/crm"
    db_echo: bool = False

    # Comma separated list, or "*" for everything.
    cors_origins: str = "*"

    # Default length of a site visit slot, used for conflict detection and
    # for the /broker-agents/available endpoint.
    default_slot_minutes: int = 60

    # Pagination guard rails.
    default_page_size: int = 20
    max_page_size: int = 200

    @property
    def cors_origin_list(self) -> list[str]:
        if self.cors_origins.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
