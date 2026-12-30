"""Application configuration backed by environment variables and optional .env files."""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed environment settings shared across backend routers and services."""

    model_config = SettingsConfigDict(
        env_file=("../.env", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    DATABASE_URL: str = "mysql+pymysql://portfolio:portfolio@localhost:3306/portfolio_db"
    DB_SSL_ENABLED: str = "auto"  # "auto" | "true" | "false"
    DB_SSL_CA: str = ""
    AUTO_CREATE_TABLES: bool = True
    AUTO_SEED: bool = True

    # WARNING: Dev-only placeholder secret. Always override JWT_SECRET_KEY in production.
    JWT_SECRET_KEY: str = "dev-only-insecure-secret-change-in-production-vinothini-portfolio"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440

    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000,http://localhost:8080"

    ADMIN_EMAIL: str = "admin@example.com"
    ADMIN_PASSWORD: str = "ChangeMe123!"
    ADMIN_NAME: str = "Vinothini R"

    AI_PROVIDER: str = "auto"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2"

    # Optional SMTP settings for sending Admin message replies directly via email
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = ""
    SMTP_USE_TLS: bool = True

    @property
    def cors_origins_list(self) -> list[str]:
        """Parse comma-separated CORS origins cleanly."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def smtp_configured(self) -> bool:
        """Return True when minimum SMTP settings are present for outbound email."""
        return bool(self.SMTP_HOST.strip() and (self.SMTP_FROM_EMAIL.strip() or self.SMTP_USER.strip()))


settings = Settings()
