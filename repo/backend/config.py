import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


class Settings:
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4-1106-preview")
    OPENAI_TTS_MODEL = os.getenv("OPENAI_TTS_MODEL", "tts-1")

    PYANNOTE_AUTH_TOKEN = os.getenv("PYANNOTE_AUTH_TOKEN", "")

    SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
    SMTP_USERNAME = os.getenv("SMTP_USERNAME", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    SMTP_FROM_EMAIL = os.getenv("SMTP_FROM_EMAIL", "")

    MARKETING_EMAILS = os.getenv("MARKETING_EMAILS", "").split(",")

    BASE_DIR = Path(__file__).parent
    AUDIO_OUTPUT_DIR = BASE_DIR / os.getenv("AUDIO_OUTPUT_DIR", "./data/audio")
    TRANSCRIPT_OUTPUT_DIR = BASE_DIR / os.getenv("TRANSCRIPT_OUTPUT_DIR", "./data/transcripts")
    REPORT_OUTPUT_DIR = BASE_DIR / os.getenv("REPORT_OUTPUT_DIR", "./data/reports")

    MAX_DISCUSSION_ROUNDS = int(os.getenv("MAX_DISCUSSION_ROUNDS", 8))
    MAX_SPEAKERS = int(os.getenv("MAX_SPEAKERS", 6))

    def ensure_directories(self):
        self.AUDIO_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        self.TRANSCRIPT_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        self.REPORT_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.ensure_directories()
