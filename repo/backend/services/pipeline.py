import asyncio
from pathlib import Path
from typing import List
from config import settings
from utils.file_manager import FileManager
from api.schemas import (
    Persona,
    DiscussionRequest,
    DiscussionTurn,
    DiscussionResult,
    ProcessedTranscript,
    FocusGroupReport,
    EmailStatus,
    FullPipelineResponse
)
from services.llm_service import LLMService
from services.tts_service import TTSService
from services.audio_processor import AudioProcessor
from services.report_generator import ReportGenerator
from services.email_service import EmailService


class DiscussionPipeline:
    def __init__(self):
        self.llm_service = LLMService()
        self.tts_service = TTSService()
        self.audio_processor = AudioProcessor()
        self.report_generator = ReportGenerator()
        self.email_service = EmailService()

    def _find_persona_by_name(self, personas: List[Persona], name: str) -> Persona:
        for p in personas:
            if p.name == name:
                return p
        return personas[0]

    async def run_discussion(
        self,
        session_id: str,
        topic: str,
        personas: List[Persona],
        guidance: str = None
    ) -> DiscussionResult:
        FileManager.ensure_session_dir(session_id)

        transcript: List[DiscussionTurn] = []
        audio_files: List[Path] = []
        current_time = 0.0

        opening_content = await self.llm_service.generate_opening(topic, personas[0])
        opening_turn = DiscussionTurn(
            speaker=personas[0].name,
            persona=personas[0],
            content=opening_content,
            timestamp=current_time
        )
        transcript.append(opening_turn)

        audio_path = await self.tts_service.synthesize_turn(
            session_id, 0, personas[0].name, opening_content, personas[0].voice
        )
        audio_files.append(audio_path)
        opening_turn.audio_file = str(audio_path)

        duration = self.tts_service.get_audio_duration(audio_path)
        current_time += duration + 0.5

        num_rounds = min(settings.MAX_DISCUSSION_ROUNDS, 8)
        for round_idx in range(num_rounds):
            speaker_name, content = await self.llm_service.generate_next_turn(
                topic, personas, transcript, guidance
            )

            if not content.strip():
                continue

            speaker_persona = self._find_persona_by_name(personas, speaker_name)

            turn = DiscussionTurn(
                speaker=speaker_name,
                persona=speaker_persona,
                content=content,
                timestamp=current_time
            )
            transcript.append(turn)

            audio_path = await self.tts_service.synthesize_turn(
                session_id, len(audio_files), speaker_name, content, speaker_persona.voice
            )
            audio_files.append(audio_path)
            turn.audio_file = str(audio_path)

            duration = self.tts_service.get_audio_duration(audio_path)
            current_time += duration + 0.5

        summary = "\n".join([f"{t.speaker}: {t.content}" for t in transcript[:5]])
        closing_content = await self.llm_service.generate_closing(topic, personas[-1], summary)
        closing_turn = DiscussionTurn(
            speaker=personas[-1].name,
            persona=personas[-1],
            content=closing_content,
            timestamp=current_time
        )
        transcript.append(closing_turn)

        audio_path = await self.tts_service.synthesize_turn(
            session_id, len(audio_files), personas[-1].name, closing_content, personas[-1].voice
        )
        audio_files.append(audio_path)
        closing_turn.audio_file = str(audio_path)

        merged_audio_path = settings.AUDIO_OUTPUT_DIR / session_id / "full_discussion.wav"
        self.tts_service.merge_audio_files(audio_files, merged_audio_path)

        return DiscussionResult(
            session_id=session_id,
            topic=topic,
            transcript=transcript,
            audio_files=[str(p) for p in audio_files],
            merged_audio_file=str(merged_audio_path)
        )

    async def run_full_pipeline(
        self,
        request: DiscussionRequest
    ) -> FullPipelineResponse:
        session_id = FileManager.generate_session_id()

        try:
            discussion_result = await self.run_discussion(
                session_id,
                request.topic,
                request.personas,
                request.discussion_guidance
            )

            persona_names = [p.name for p in request.personas]
            processed_transcript = await self.audio_processor.process_audio(
                session_id,
                Path(discussion_result.merged_audio_file),
                persona_names
            )

            report = await self.report_generator.generate_report(
                session_id,
                request.topic,
                processed_transcript,
                request.personas
            )

            email_status = None
            if request.send_email:
                report_file = settings.REPORT_OUTPUT_DIR / session_id / "report.md"
                email_status = await self.email_service.send_report(
                    report,
                    report_file,
                    request.custom_emails
                )

            return FullPipelineResponse(
                session_id=session_id,
                status="completed",
                discussion_result=discussion_result,
                processed_transcript=processed_transcript,
                report=report,
                email_status=email_status
            )

        except Exception as e:
            return FullPipelineResponse(
                session_id=session_id,
                status="failed",
                error=str(e)
            )
