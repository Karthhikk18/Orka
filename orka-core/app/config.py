from typing import List
import os

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "ORKA"
    API_V1_STR: str = "/api/v1"

    # Set a unique, high-entropy SECRET_KEY in every non-local environment.
    # The development fallback is intentionally not suitable for deployment.
    SECRET_KEY: str = os.getenv("SECRET_KEY", "local-development-only-change-me")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./orka.db")
    SQLITE_FALLBACK_URL: str = "sqlite:///./orka.db"
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    BACKEND_CORS_ORIGINS: List[str] = [
        origin.strip()
        for origin in os.getenv(
            "BACKEND_CORS_ORIGINS",
            "http://localhost:3000,http://localhost:8000,http://127.0.0.1:3000,http://127.0.0.1:8000",
        ).split(",")
        if origin.strip()
    ]


settings = Settings()
