from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://mend:mend@localhost:5432/mend"
    storage_dir: str = "storage"

    # Any S3-compatible object store (Supabase Storage, Cloudflare R2, AWS S3).
    # When s3_bucket is set, images live there; when blank, they live on local
    # disk under storage_dir (dev default).
    s3_endpoint_url: str = ""
    s3_region: str = "us-east-1"
    s3_access_key_id: str = ""
    s3_secret_access_key: str = ""
    s3_bucket: str = ""

    resend_api_key: str = ""
    email_from: str = "Mend <onboarding@resend.dev>"
    frontend_url: str = "http://localhost:5173"

    # Comma-separated list of origins the frontend is served from.
    allowed_origins: str = "http://localhost:5173"


settings = Settings()
