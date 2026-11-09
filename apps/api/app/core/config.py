from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str
    seed_admin_display_name: str = "Administrator"
    seed_admin_email_address: str = "admin@local.invalid"
    seed_admin_password: SecretStr = SecretStr("admin")
    seed_test_display_name: str = "Test User"
    seed_test_email_address: str = "test-user@local.invalid"
    seed_test_password: SecretStr = SecretStr("test")
    supabase_jwks_url: str | None = None # No none for prod?
    supabase_jwt_issuer: str | None = None
    supabase_jwt_audience: str = "authenticated"

    # Comma-separated list of browser origins allowed to call the API.
    # Defaults to "*" so a temporary deployment works out of the box; set it
    # to the deployed web origin(s) to lock CORS down.
    cors_origins: str = "*"

    storage_backend: str = "local"
    # future migration to Cloudflare R2 object storage for images
    r2_account_id: str | None = None
    r2_bucket: str | None = None
    r2_access_key_id: str | None = None
    r2_secret_access_key: SecretStr | None = None
    r2_public_base_url: str | None = None

    gemini_api_key: SecretStr | None = None
    embedding_model: str = "gemini-embedding-001"
    embedding_dimensions: int = 768
    embedding_batch_size: int = 100
    embedding_requests_per_minute: int = 90
    embedding_max_retries: int = 5
    chat_model: str = "gemini-3.5-flash-lite"
    chat_request_timeout_ms: int = Field(default=20_000, gt=0)
    # Transient upstream failures (429/5xx, dropped connections) are retried a
    # few times with a short backoff
    chat_retry_attempts: int = Field(default=3, ge=1)
    chat_retry_initial_delay_ms: int = Field(default=250, ge=0)
    chat_retry_max_delay_ms: int = Field(default=2_000, gt=0)
    vector_top_k: int = 8

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]


settings = get_settings()
