import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
from openai import AsyncOpenAI
from config import settings
from api.schemas import FocusGroupReport, ProcessedTranscript, Persona


class ReportGenerator:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL

    def _build_persona_summary(self, personas: List[Persona]) -> str:
        lines = ["## 参与者画像\n"]
        for p in personas:
            interests = ", ".join(p.interests) if p.interests else "多样"
            lines.append(f"### {p.name}")
            lines.append(f"- **年龄**: {p.age}岁")
            lines.append(f"- **性别**: {p.gender}")
            lines.append(f"- **职业**: {p.occupation}")
            lines.append(f"- **性格**: {p.personality}")
            lines.append(f"- **背景**: {p.background}")
            lines.append(f"- **兴趣**: {interests}\n")
        return "\n".join(lines)

    def _build_transcript_for_analysis(self, transcript: ProcessedTranscript) -> str:
        lines = []
        for seg in transcript.segments:
            lines.append(f"[{seg.start:.1f}s] {seg.speaker}: {seg.text}")
        return "\n".join(lines)

    async def _analyze_with_llm(
        self,
        topic: str,
        transcript_text: str,
        personas: List[Persona]
    ) -> Dict[str, Any]:
        persona_names = ", ".join([p.name for p in personas])

        system_prompt = f"""你是一位专业的市场研究员和焦点小组分析专家。
你的任务是分析焦点小组讨论的文字记录，提炼出有价值的消费者洞察。

【讨论主题】
{topic}

【参与者】
{persona_names}

请提供深度、专业、可操作的分析。你的分析将直接用于产品决策和市场营销策略制定。"""

        user_prompt = f"""请分析以下焦点小组讨论记录，并返回结构化的JSON分析结果。

【讨论记录】
{transcript_text}

请返回以下JSON结构（确保是有效的JSON，不要有额外的文本）：
{{
    "executive_summary": "3-5句话的执行摘要，概括本次讨论的核心发现",
    "key_insights": [
        "5-8条关键洞察，每条是一句完整的话"
    ],
    "pain_points": [
        "3-5条消费者提到的痛点或不满"
    ],
    "opportunities": [
        "3-5条市场机会或改进方向"
    ],
    "participant_feedback": {{
        "参与者姓名": "对该参与者发言特点和主要观点的简短总结"
    }},
    "recommendations": [
        "4-6条具体可执行的建议"
    ]
}}"""

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.4,
            max_tokens=3000,
            response_format={"type": "json_object"}
        )

        content = response.choices[0].message.content.strip()
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            return {
                "executive_summary": "分析完成，但JSON解析失败。请查看完整讨论记录。",
                "key_insights": ["需要手动分析讨论记录"],
                "pain_points": [],
                "opportunities": [],
                "participant_feedback": {},
                "recommendations": []
            }

    def _generate_markdown(
        self,
        session_id: str,
        topic: str,
        analysis: Dict[str, Any],
        personas: List[Persona],
        full_transcript: str
    ) -> str:
        now = datetime.now().strftime("%Y年%m月%d日 %H:%M:%S")

        markdown = f"""# 虚拟焦点小组报告

**报告编号**: {session_id}
**生成时间**: {now}
**讨论主题**: {topic}
**参与人数**: {len(personas)}人

---

## 执行摘要

{analysis.get("executive_summary", "")}

---

{self._build_persona_summary(personas)}
---

## 关键洞察

{chr(10).join([f"- {insight}" for insight in analysis.get("key_insights", [])])}

---

## 消费者痛点

{chr(10).join([f"- {point}" for point in analysis.get("pain_points", [])])}

---

## 市场机会

{chr(10).join([f"- {opp}" for opp in analysis.get("opportunities", [])])}

---

## 参与者反馈分析

"""

        for name, feedback in analysis.get("participant_feedback", {}).items():
            markdown += f"### {name}\n{feedback}\n\n"

        markdown += f"""---

## 行动建议

{chr(10).join([f"{i+1}. {rec}" for i, rec in enumerate(analysis.get("recommendations", []))])}

---

## 完整讨论记录

{full_transcript}

---

*本报告由AI自动生成，基于虚拟消费者焦点小组讨论。*
"""
        return markdown

    async def generate_report(
        self,
        session_id: str,
        topic: str,
        transcript: ProcessedTranscript,
        personas: List[Persona]
    ) -> FocusGroupReport:
        transcript_text = self._build_transcript_for_analysis(transcript)

        analysis = await self._analyze_with_llm(topic, transcript_text, personas)

        markdown_content = self._generate_markdown(
            session_id, topic, analysis, personas, transcript.raw_transcript
        )

        report_path = settings.REPORT_OUTPUT_DIR / session_id / "report.md"
        from utils.file_manager import FileManager
        await FileManager.save_text(markdown_content, report_path)

        report_json_path = settings.REPORT_OUTPUT_DIR / session_id / "report.json"
        report_data = {
            "session_id": session_id,
            "topic": topic,
            "executive_summary": analysis.get("executive_summary", ""),
            "key_insights": analysis.get("key_insights", []),
            "pain_points": analysis.get("pain_points", []),
            "opportunities": analysis.get("opportunities", []),
            "participant_feedback": analysis.get("participant_feedback", {}),
            "recommendations": analysis.get("recommendations", []),
            "full_discussion": transcript.raw_transcript,
            "markdown_content": markdown_content
        }
        await FileManager.save_json(report_data, report_json_path)

        return FocusGroupReport(
            session_id=session_id,
            topic=topic,
            executive_summary=analysis.get("executive_summary", ""),
            key_insights=analysis.get("key_insights", []),
            pain_points=analysis.get("pain_points", []),
            opportunities=analysis.get("opportunities", []),
            participant_feedback=analysis.get("participant_feedback", {}),
            recommendations=analysis.get("recommendations", []),
            full_discussion=transcript.raw_transcript,
            markdown_content=markdown_content
        )
