"""Environment-based configuration for CyberGuard 2.0."""

import os

from dotenv import load_dotenv

load_dotenv()


def _as_bool(value: str | None, *, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


class Config:
    """Base settings; secrets must be supplied through the local environment."""

    SECRET_KEY = os.getenv("SECRET_KEY") or None
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", "sqlite:///cyberguard.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DEBUG = _as_bool(os.getenv("DEBUG"))
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
    AWS_REGION = os.getenv("AWS_REGION") or None
