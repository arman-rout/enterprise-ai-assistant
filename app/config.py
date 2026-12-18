from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./enterprise.db"
    secret_key: str = "dev-only-secret-change-me-before-real-use"
    token_minutes: int = 60
    admin_password: str = "Admin@123"
    llm_api_key: str = ""
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-4o-mini"
    max_upload_mb: int = 5


settings = Settings()
