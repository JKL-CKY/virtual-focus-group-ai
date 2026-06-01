from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List
from pathlib import Path
from api.schemas import (
    Persona,
    DiscussionRequest,
    DiscussionResult,
    ProcessedTranscript,
    FocusGroupReport,
    FullPipelineResponse
)
from services.pipeline import DiscussionPipeline
from config import settings

router = APIRouter(prefix="/api/v1", tags=["focus-group"])

pipeline = DiscussionPipeline()


@router.post("/run", response_model=FullPipelineResponse)
async def run_focus_group(request: DiscussionRequest):
    if len(request.personas) < 2:
        raise HTTPException(
            status_code=400,
            detail="至少需要2个虚拟用户参与讨论"
        )

    if len(request.personas) > settings.MAX_SPEAKERS:
        raise HTTPException(
            status_code=400,
            detail=f"最多支持{settings.MAX_SPEAKERS}个虚拟用户"
        )

    if not request.topic.strip():
        raise HTTPException(
            status_code=400,
            detail="讨论主题不能为空"
        )

    result = await pipeline.run_full_pipeline(request)

    if result.status == "failed":
        raise HTTPException(
            status_code=500,
            detail=result.error or "处理失败"
        )

    return result


@router.post("/discussion", response_model=DiscussionResult)
async def run_discussion_only(request: DiscussionRequest):
    if len(request.personas) < 2:
        raise HTTPException(status_code=400, detail="至少需要2个虚拟用户")

    from utils.file_manager import FileManager
    session_id = FileManager.generate_session_id()

    result = await pipeline.run_discussion(
        session_id,
        request.topic,
        request.personas,
        request.discussion_guidance
    )

    return result


@router.post("/process-audio/{session_id}", response_model=ProcessedTranscript)
async def process_audio(
    session_id: str,
    persona_names: List[str] = None
):
    audio_path = settings.AUDIO_OUTPUT_DIR / session_id / "full_discussion.wav"

    if not audio_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"会话 {session_id} 的音频文件不存在"
        )

    result = await pipeline.audio_processor.process_audio(
        session_id,
        audio_path,
        persona_names
    )

    return result


@router.post("/generate-report/{session_id}", response_model=FocusGroupReport)
async def generate_report(
    session_id: str,
    topic: str,
    personas: List[Persona]
):
    transcript_path = settings.TRANSCRIPT_OUTPUT_DIR / session_id / "transcript.json"

    if not transcript_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"会话 {session_id} 的转录文件不存在"
        )

    from utils.file_manager import FileManager
    import json

    transcript_data = await FileManager.load_json(transcript_path)

    from api.schemas import ProcessedTranscript, TranscriptSegment
    transcript = ProcessedTranscript(
        session_id=session_id,
        raw_transcript=transcript_data["raw_transcript"],
        segments=[TranscriptSegment(**s) for s in transcript_data["segments"]]
    )

    report = await pipeline.report_generator.generate_report(
        session_id,
        topic,
        transcript,
        personas
    )

    return report


@router.get("/report/{session_id}")
async def get_report(session_id: str):
    report_path = settings.REPORT_OUTPUT_DIR / session_id / "report.md"

    if not report_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"会话 {session_id} 的报告不存在"
        )

    from fastapi.responses import FileResponse
    return FileResponse(
        path=report_path,
        filename=f"focus_group_report_{session_id[:8]}.md",
        media_type="text/markdown"
    )


@router.get("/audio/{session_id}")
async def get_audio(session_id: str):
    audio_path = settings.AUDIO_OUTPUT_DIR / session_id / "full_discussion.wav"

    if not audio_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"会话 {session_id} 的音频文件不存在"
        )

    from fastapi.responses import FileResponse
    return FileResponse(
        path=audio_path,
        filename=f"discussion_{session_id[:8]}.wav",
        media_type="audio/wav"
    )


@router.get("/sessions")
async def list_sessions():
    sessions = []

    if settings.REPORT_OUTPUT_DIR.exists():
        for session_dir in settings.REPORT_OUTPUT_DIR.iterdir():
            if session_dir.is_dir():
                report_file = session_dir / "report.md"
                report_json = session_dir / "report.json"

                session_info = {
                    "session_id": session_dir.name,
                    "has_report": report_file.exists(),
                    "created_at": session_dir.stat().st_ctime
                }

                if report_json.exists():
                    import json
                    try:
                        with open(report_json, "r", encoding="utf-8") as f:
                            data = json.load(f)
                            session_info["topic"] = data.get("topic", "")
                    except:
                        pass

                sessions.append(session_info)

    sessions.sort(key=lambda x: x["created_at"], reverse=True)
    return {"sessions": sessions}


@router.get("/health")
async def health_check():
    return {"status": "healthy", "service": "virtual-focus-group-api"}
