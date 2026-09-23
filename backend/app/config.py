from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://mend:mend@localhost:5432/mend"
    storage_dir: str = "storage"

    resend_api_key: str = ""
    email_from: str = "Mend <onboarding@resend.dev>"
    frontend_url: str = "http://localhost:5173"

    # Comma-separated list of origins the frontend is served from.
    allowed_origins: str = "http://localhost:5173"


settings = Settings()
