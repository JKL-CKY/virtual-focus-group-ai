import asyncio
import edge_tts
import numpy as np
import soundfile as sf
from pathlib import Path
from typing import List, Tuple
from config import settings
from utils.file_manager import FileManager


VOICE_MAP = {
    "alloy": "zh-CN-XiaoxiaoNeural",
    "echo": "zh-CN-YunxiNeural",
    "fable": "zh-CN-XiaoyiNeural",
    "onyx": "zh-CN-YunyangNeural",
    "nova": "zh-CN-XiaohanNeural",
    "shimmer": "zh-CN-YunxiNeural",
    "male_young": "zh-CN-YunxiNeural",
    "male_mature": "zh-CN-YunyangNeural",
    "female_young": "zh-CN-XiaoxiaoNeural",
    "female_mature": "zh-CN-XiaoyiNeural",
}


class TTSService:
    def __init__(self):
        self.sample_rate = 24000

    def _get_voice(self, voice_preset: str) -> str:
        return VOICE_MAP.get(voice_preset, VOICE_MAP["alloy"])

    async def synthesize_speech(self, text: str, voice: str, output_path: Path) -> Path:
        voice_name = self._get_voice(voice)
        communicate = edge_tts.Communicate(text, voice_name)
        temp_mp3 = output_path.with_suffix(".mp3")
        await communicate.save(str(temp_mp3))

        audio_data, sr = sf.read(temp_mp3)
        if len(audio_data.shape) > 1:
            audio_data = np.mean(audio_data, axis=1)

        if sr != self.sample_rate:
            import librosa
            audio_data = librosa.resample(audio_data, orig_sr=sr, target_sr=self.sample_rate)

        sf.write(output_path, audio_data, self.sample_rate)
        temp_mp3.unlink(missing_ok=True)
        return output_path

    async def synthesize_turn(
        self,
        session_id: str,
        turn_index: int,
        speaker: str,
        text: str,
        voice: str
    ) -> Path:
        FileManager.ensure_session_dir(session_id)
        filename = f"turn_{turn_index:03d}_{speaker}.wav"
        output_path = settings.AUDIO_OUTPUT_DIR / session_id / filename
        return await self.synthesize_speech(text, voice, output_path)

    async def synthesize_all_turns(
        self,
        session_id: str,
        turns: List[Tuple[int, str, str, str]]
    ) -> List[Path]:
        tasks = []
        for turn_index, speaker, text, voice in turns:
            task = self.synthesize_turn(session_id, turn_index, speaker, text, voice)
            tasks.append(task)
        return await asyncio.gather(*tasks)

    def merge_audio_files(self, audio_paths: List[Path], output_path: Path, pause_ms: int = 500) -> Path:
        pause_samples = int(self.sample_rate * pause_ms / 1000)
        pause_audio = np.zeros(pause_samples, dtype=np.float32)

        audio_segments = []
        for path in audio_paths:
            data, sr = sf.read(path)
            if len(data.shape) > 1:
                data = np.mean(data, axis=1)
            if sr != self.sample_rate:
                import librosa
                data = librosa.resample(data, orig_sr=sr, target_sr=self.sample_rate)
            audio_segments.append(data)
            audio_segments.append(pause_audio)

        if audio_segments:
            audio_segments.pop()

        merged_audio = np.concatenate(audio_segments)
        sf.write(output_path, merged_audio, self.sample_rate)
        return output_path

    def get_audio_duration(self, audio_path: Path) -> float:
        data, sr = sf.read(audio_path)
        return len(data) / sr
