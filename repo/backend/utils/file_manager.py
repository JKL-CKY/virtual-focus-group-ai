import uuid
import json
import aiofiles
from pathlib import Path
from typing import Any, Dict


class FileManager:
    @staticmethod
    def generate_session_id() -> str:
        return str(uuid.uuid4())

    @staticmethod
    async def save_json(data: Dict[str, Any], file_path: Path) -> None:
        async with aiofiles.open(file_path, "w", encoding="utf-8") as f:
            await f.write(json.dumps(data, ensure_ascii=False, indent=2))

    @staticmethod
    async def load_json(file_path: Path) -> Dict[str, Any]:
        async with aiofiles.open(file_path, "r", encoding="utf-8") as f:
            content = await f.read()
            return json.loads(content)

    @staticmethod
    async def save_text(content: str, file_path: Path) -> None:
        async with aiofiles.open(file_path, "w", encoding="utf-8") as f:
            await f.write(content)

    @staticmethod
    async def save_bytes(data: bytes, file_path: Path) -> None:
        async with aiofiles.open(file_path, "wb") as f:
            await f.write(data)

    @staticmethod
    def get_audio_path(session_id: str, filename: str) -> Path:
        from config import settings
        return settings.AUDIO_OUTPUT_DIR / session_id / filename

    @staticmethod
    def ensure_session_dir(session_id: str) -> None:
        from config import settings
        (settings.AUDIO_OUTPUT_DIR / session_id).mkdir(parents=True, exist_ok=True)
        (settings.TRANSCRIPT_OUTPUT_DIR / session_id).mkdir(parents=True, exist_ok=True)
        (settings.REPORT_OUTPUT_DIR / session_id).mkdir(parents=True, exist_ok=True)
