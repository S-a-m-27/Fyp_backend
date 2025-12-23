from functools import  lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings
from dotenv import load_dotenv
import os

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR/ ".env"

if ENV_FILE.exists():
    load_dotenv(dotenv_path=ENV_FILE,override=True)
    print("Env File Loaded")

else:
    print("No .env file found - using environment variables")

database_url = os.getenv("DATABASE_URL")
print("Database URL:", database_url)
class Settings (BaseSettings):
    Database_url : str
    JWT_SECRET_KEY : str
    JWT_ALGORITHM : str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60


    class config:
        env_file =str (ENV_FILE) if ENV_FILE.exists() else None
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"
@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings =Settings()

