from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./mdct_local.db"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-4-hydrogen"
    admin_pin: str = "1234"
    seed_demo_data: bool = True

    @property
    def sqlalchemy_database_url(self) -> str:
        url = self.database_url.strip()
        # Normalize DigitalOcean / Heroku postgres:// URLs for SQLAlchemy + psycopg v3
        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql+psycopg://", 1)
        elif url.startswith("postgresql://") and "+psycopg" not in url:
            url = url.replace("postgresql://", "postgresql+psycopg://", 1)
        return url


settings = Settings()
