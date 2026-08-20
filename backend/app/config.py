from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    APP_NAME: str = "Auto Issue Solver (25% Milestone)"
    ENVIRONMENT: str = "development"
    PORT: int = 8000
    
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/auto_issue_solver"
    REDIS_URL: str = "redis://localhost:6379/0"
    
    GITHUB_APP_ID: int = 0
    GITHUB_APP_PRIVATE_KEY_PATH: str = "./github-app-private-key.pem"
    GITHUB_WEBHOOK_SECRET: str = ""
    
    LLM_PROVIDER: str = "gemini"
    OPENAI_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-2.5-flash"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
