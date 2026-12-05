from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent
REPO_DIR = BACKEND_DIR.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    db_path: str = str(BACKEND_DIR / "safemeal.db")
    cors_origins: str = "http://localhost:5173"
    frontend_dist: str = str(REPO_DIR / "frontend" / "dist")

    # Upload limits (master spec §5)
    max_photos: int = 3
    max_photo_bytes: int = 4 * 1024 * 1024
    max_ingredients_chars: int = 1000
    max_custom_needs_chars: int = 200

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
