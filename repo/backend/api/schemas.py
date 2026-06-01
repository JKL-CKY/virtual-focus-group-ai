from typing import List, Optional
from pydantic import BaseModel, Field


class Persona(BaseModel):
    name: str = Field(..., description="虚拟用户姓名")
    age: int = Field(..., description="年龄")
    gender: str = Field(..., description="性别")
    occupation: str = Field(..., description="职业")
    personality: str = Field(..., description="性格特征")
    background: str = Field(..., description="背景描述")
    voice: str = Field(default="alloy", description="TTS语音音色")
    interests: List[str] = Field(default_factory=list, description="兴趣爱好")


class DiscussionRequest(BaseModel):
    topic: str = Field(..., description="讨论主题")
    personas: List[Persona] = Field(..., description="虚拟用户画像列表")
    discussion_guidance: Optional[str] = Field(None, description="讨论引导说明")
    send_email: bool = Field(default=True, description="是否发送邮件")
    custom_emails: Optional[List[str]] = Field(None, description="自定义收件人邮箱")


class DiscussionTurn(BaseModel):
    speaker: str
    persona: Persona
    content: str
    timestamp: float
    audio_file: Optional[str] = None


class DiscussionResult(BaseModel):
    session_id: str
    topic: str
    transcript: List[DiscussionTurn]
    audio_files: List[str]
    merged_audio_file: str


class TranscriptSegment(BaseModel):
    start: float
    end: float
    speaker: str
    text: str


class ProcessedTranscript(BaseModel):
    session_id: str
    raw_transcript: str
    segments: List[TranscriptSegment]


class FocusGroupReport(BaseModel):
    session_id: str
    topic: str
    executive_summary: str
    key_insights: List[str]
    pain_points: List[str]
    opportunities: List[str]
    participant_feedback: dict
    recommendations: List[str]
    full_discussion: str
    markdown_content: str


class EmailStatus(BaseModel):
    sent: bool
    recipients: List[str]
    error: Optional[str] = None


class FullPipelineResponse(BaseModel):
    session_id: str
    status: str
    discussion_result: Optional[DiscussionResult] = None
    processed_transcript: Optional[ProcessedTranscript] = None
    report: Optional[FocusGroupReport] = None
    email_status: Optional[EmailStatus] = None
    error: Optional[str] = None
