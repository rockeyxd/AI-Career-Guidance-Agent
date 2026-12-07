import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent
ENV_PATH = BASE_DIR / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=True)


class Settings:
    PROJECT_NAME: str = "CareerNexus AI — Multi-Agent Career Guidance System"
    VERSION: str = "2.4.0"
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
    PRIMARY_MODEL: str = os.getenv("GEMINI_PRIMARY_MODEL", "gemini-3.8-flash").strip()
    FALLBACK_MODEL: str = os.getenv("GEMINI_FALLBACK_MODEL", "gemini-2.5-flash").strip()

    @property
    def has_valid_api_key(self) -> bool:
        return bool(self.GEMINI_API_KEY and self.GEMINI_API_KEY != "your_gemini_api_key_here")


settings = Settings()
