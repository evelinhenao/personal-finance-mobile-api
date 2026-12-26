from pathlib import Path 
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    APP_NAME: str = "Personal Finance API"
    APP_VERSION: str = "1.0.0"

    DATABASE_URL: str = (
        f"sqlite:///{(BASE_DIR / 'personal_finance.db').as_posix()}"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()
