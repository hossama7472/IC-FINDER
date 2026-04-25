from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "IC Finder"
    api_prefix: str = "/api/v1"
    database_url: str = "sqlite:///./icfinder.db"
    secret_key: str = "change-this-in-production"
    access_token_expire_minutes: int = 60 * 24
    otp_expire_minutes: int = 10
    upload_dir: str = "uploads"
    default_subscription_price: float = 49.0

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
