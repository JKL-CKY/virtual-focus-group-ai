import asyncio
import whisper
import numpy as np
import librosa
from pathlib import Path
from typing import List, Dict, Any, Optional
from pyannote.audio import Pipeline
from config import settings
from api.schemas import TranscriptSegment, ProcessedTranscript


class AudioProcessor:
    def __init__(self):
        self.whisper_model = None
        self.diarization_pipeline = None
        self.sample_rate = 16000

    def _load_whisper(self, model_size: str = "base"):
        if self.whisper_model is None:
            self.whisper_model = whisper.load_model(model_size)
        return self.whisper_model

    def _load_diarization_pipeline(self):
        if self.diarization_pipeline is None:
            self.diarization_pipeline = Pipeline.from_pretrained(
                "pyannote/speaker-diarization-3.1",
                use_auth_token=settings.PYANNOTE_AUTH_TOKEN
            )
        return self.diarization_pipeline

    def load_audio(self, audio_path: Path) -> np.ndarray:
        audio, sr = librosa.load(str(audio_path), sr=self.sample_rate, mono=True)
        return audio

    def preprocess_audio(self, audio: np.ndarray) -> np.ndarray:
        audio = librosa.effects.trim(audio, top_db=20)[0]
        audio = librosa.util.normalize(audio)
        return audio

    async def transcribe_with_whisper(self, audio_path: Path) -> Dict[str, Any]:
        loop = asyncio.get_event_loop()
        model = await loop.run_in_executor(None, self._load_whisper, "medium")

        def _transcribe():
            result = model.transcribe(
                str(audio_path),
                language="zh",
                word_timestamps=True,
                verbose=False
            )
            return result

        return await loop.run_in_executor(None, _transcribe)

    async def diarize_speakers(self, audio_path: Path) -> List[Dict[str, Any]]:
        loop = asyncio.get_event_loop()
        pipeline = await loop.run_in_executor(None, self._load_diarization_pipeline)

        def _diarize():
            diarization = pipeline(str(audio_path))
            segments = []
            for turn, _, speaker in diarization.itertracks(yield_label=True):
                segments.append({
                    "start": turn.start,
                    "end": turn.end,
                    "speaker": speaker
                })
            return segments

        return await loop.run_in_executor(None, _diarize)

    def _match_speaker_to_segment(
        self,
        whisper_segment: Dict[str, Any],
        diarization_segments: List[Dict[str, Any]]
    ) -> str:
        seg_start = whisper_segment.get("start", 0)
        seg_end = whisper_segment.get("end", 0)
        seg_mid = (seg_start + seg_end) / 2

        best_speaker = "SPEAKER_00"
        best_overlap = 0

        for dia_seg in diarization_segments:
            overlap_start = max(seg_start, dia_seg["start"])
            overlap_end = min(seg_end, dia_seg["end"])
            overlap = max(0, overlap_end - overlap_start)

            if overlap > best_overlap:
                best_overlap = overlap
                best_speaker = dia_seg["speaker"]

            if dia_seg["start"] <= seg_mid <= dia_seg["end"]:
                return dia_seg["speaker"]

        return best_speaker

    def map_speakers_to_personas(
        self,
        diarization_speakers: List[str],
        persona_names: List[str]
    ) -> Dict[str, str]:
        speaker_mapping = {}
        for i, speaker in enumerate(sorted(set(diarization_speakers))):
            if i < len(persona_names):
                speaker_mapping[speaker] = persona_names[i]
            else:
                speaker_mapping[speaker] = f"参与者{i+1}"
        return speaker_mapping

    async def process_audio(
        self,
        session_id: str,
        audio_path: Path,
        persona_names: Optional[List[str]] = None
    ) -> ProcessedTranscript:
        whisper_result = await self.transcribe_with_whisper(audio_path)

        diarization_segments = []
        try:
            diarization_segments = await self.diarize_speakers(audio_path)
        except Exception as e:
            print(f"Diarization skipped: {e}")

        segments = []
        raw_transcript_parts = []
        speakers_used = []

        for seg in whisper_result.get("segments", []):
            text = seg.get("text", "").strip()
            if not text:
                continue

            if diarization_segments:
                speaker = self._match_speaker_to_segment(seg, diarization_segments)
            else:
                speaker = f"SPEAKER_{len(segments) % max(1, len(persona_names or [1])):02d}"

            speakers_used.append(speaker)

            segment = TranscriptSegment(
                start=float(seg.get("start", 0)),
                end=float(seg.get("end", 0)),
                speaker=speaker,
                text=text
            )
            segments.append(segment)
            raw_transcript_parts.append(f"[{segment.start:.1f}s - {segment.end:.1f}s] {speaker}: {text}")

        if persona_names and diarization_segments:
            speaker_mapping = self.map_speakers_to_personas(speakers_used, persona_names)
            for seg in segments:
                seg.speaker = speaker_mapping.get(seg.speaker, seg.speaker)

            raw_transcript_parts = []
            for seg in segments:
                raw_transcript_parts.append(f"[{seg.start:.1f}s - {seg.end:.1f}s] {seg.speaker}: {seg.text}")

        raw_transcript = "\n".join(raw_transcript_parts)

        transcript_path = settings.TRANSCRIPT_OUTPUT_DIR / session_id / "transcript.json"
        transcript_data = {
            "session_id": session_id,
            "raw_transcript": raw_transcript,
            "segments": [s.dict() for s in segments]
        }

        from utils.file_manager import FileManager
        await FileManager.save_json(transcript_data, transcript_path)

        return ProcessedTranscript(
            session_id=session_id,
            raw_transcript=raw_transcript,
            segments=segments
        )

    def analyze_audio_features(self, audio_path: Path) -> Dict[str, Any]:
        audio, sr = librosa.load(str(audio_path), sr=self.sample_rate)

        duration = len(audio) / sr
        rms = np.sqrt(np.mean(audio ** 2))
        zcr = np.mean(librosa.feature.zero_crossing_rate(audio))

        mfccs = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=13)
        mfcc_mean = np.mean(mfccs, axis=1).tolist()

        spectral_centroid = np.mean(librosa.feature.spectral_centroid(y=audio, sr=sr))
        spectral_bandwidth = np.mean(librosa.feature.spectral_bandwidth(y=audio, sr=sr))

        return {
            "duration_seconds": duration,
            "rms_volume": float(rms),
            "zero_crossing_rate": float(zcr),
            "spectral_centroid": float(spectral_centroid),
            "spectral_bandwidth": float(spectral_bandwidth),
            "mfcc_means": mfcc_mean
        }
