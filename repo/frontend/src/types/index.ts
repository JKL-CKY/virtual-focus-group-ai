export interface Persona {
  name: string
  age: number
  gender: string
  occupation: string
  personality: string
  background: string
  voice: string
  interests: string[]
}

export interface DiscussionRequest {
  topic: string
  personas: Persona[]
  discussion_guidance?: string
  send_email: boolean
  custom_emails?: string[]
}

export interface DiscussionTurn {
  speaker: string
  persona: Persona
  content: string
  timestamp: number
  audio_file?: string
}

export interface DiscussionResult {
  session_id: string
  topic: string
  transcript: DiscussionTurn[]
  audio_files: string[]
  merged_audio_file: string
}

export interface TranscriptSegment {
  start: number
  end: number
  speaker: string
  text: string
}

export interface ProcessedTranscript {
  session_id: string
  raw_transcript: string
  segments: TranscriptSegment[]
}

export interface FocusGroupReport {
  session_id: string
  topic: string
  executive_summary: string
  key_insights: string[]
  pain_points: string[]
  opportunities: string[]
  participant_feedback: Record<string, string>
  recommendations: string[]
  full_discussion: string
  markdown_content: string
}

export interface EmailStatus {
  sent: boolean
  recipients: string[]
  error?: string
}

export interface FullPipelineResponse {
  session_id: string
  status: string
  discussion_result?: DiscussionResult
  processed_transcript?: ProcessedTranscript
  report?: FocusGroupReport
  email_status?: EmailStatus
  error?: string
}

export interface SessionInfo {
  session_id: string
  topic?: string
  has_report: boolean
  created_at: number
}
