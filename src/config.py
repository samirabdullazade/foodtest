import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

# 1. .env faylındakı məlumatları Windows sistem mühitinə (os.environ) yükləyirik
load_dotenv()

class Settings(BaseSettings):
    APP_ENV: str = "development"
    LOG_LEVEL: str = "INFO"
    PORT: int = 8000

    LLM_PROVIDER: str
    LLM_MODEL: str
    OPENAI_API_KEY: str

    USDA_API_KEY: str

    DATABASE_URL: str
    CACHE_TTL_SECONDS: int = 86400

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()

# 2. Kursun AI modulu tam oxuya bilsin deyə USDA_API_KEY-i os.environ-a məcburi bərabər edirik
os.environ["USDA_API_KEY"] = settings.USDA_API_KEY
