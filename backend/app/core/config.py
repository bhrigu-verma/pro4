from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "SehatSaathi AI API"
    database_url: str = "sqlite:///./sehat.db"
    default_language: str = "hi"
    whatsapp_verify_token: str = "dev-verify-token"
    whatsapp_app_secret: str = ""  # For signature verification
    emergency_number: str = "108"
    debug_mode: bool = True
    allowed_origins: str = "http://localhost:3000,http://localhost:8000,http://127.0.0.1:8000"
    api_key: str = ""  # Optional API key for protected endpoints
    max_text_length: int = 5000  # Max input text length

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
