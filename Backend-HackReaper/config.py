import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    """Application configuration loaded from environment variables."""

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")

    # Development default uses SQLite. Docker Compose uses PostgreSQL through DATABASE_URL.
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{BASE_DIR / 'instance' / 'hackreaper.db'}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
    }

    # Security / ingestion controls
    INGESTION_API_KEY = os.getenv("INGESTION_API_KEY", "")
    INGESTION_HMAC_SECRET = os.getenv("INGESTION_HMAC_SECRET", "")
    REQUIRE_INGESTION_AUTH = os.getenv("REQUIRE_INGESTION_AUTH", "true").lower() == "true"
    INGESTION_RATE_LIMIT_PER_MINUTE = int(os.getenv("INGESTION_RATE_LIMIT_PER_MINUTE", "120"))

    # Payload limit: honeypot events are log records, not file uploads.
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH", str(128 * 1024)))

    # CORS: comma-separated origins. Use * for demo/local integration.
    CORS_ORIGINS = [origin.strip() for origin in os.getenv("CORS_ORIGINS", "*").split(",") if origin.strip()]

    JSON_SORT_KEYS = False
