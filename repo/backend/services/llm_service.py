import json
from typing import List, Dict, Any, Tuple
from openai import AsyncOpenAI
from config import settings
from api.schemas import Persona, DiscussionTurn


class LLMService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL

    def _build_persona_prompt(self, persona: Persona) -> str:
        interests = ", ".join(persona.interests) if persona.interests else "暂无"
        return f"""你现在扮演以下消费者角色参与焦点小组讨论：
【角色信息】
姓名: {persona.name}
年龄: {persona.age}岁
性别: {persona.gender}
职业: {persona.occupation}
性格: {persona.personality}
背景: {persona.background}
兴趣爱好: {interests}

请完全代入这个角色，用自然的口语化中文表达，每轮发言控制在30-80字。
发言要符合角色的身份、年龄和性格特点，可以表达真实的想法、疑问或赞同。
不要暴露你是AI，就像真实消费者一样参与讨论。"""

    def _build_system_prompt(self, topic: str, personas: List[Persona], guidance: str = None) -> str:
        persona_descriptions = "\n".join([
            f"- {p.name}（{p.age}岁，{p.occupation}，{p.personality}）"
            for p in personas
        ])
        guidance_text = guidance or "请自由讨论，畅所欲言。"
        return f"""你是一个焦点小组讨论的协调者。
【讨论主题】
{topic}

【参与者】
{persona_descriptions}

【讨论规则】
1. 参与者轮流发言，每次一人发言
2. 发言要自然真实，符合各自的角色设定
3. 可以表达赞同、反对、疑问或补充
4. 讨论要有深度，逐步深入主题
5. {guidance_text}

我会给你当前的讨论历史，请你选择下一位发言者并生成其发言内容。
返回JSON格式：{{"speaker": "发言者姓名", "content": "发言内容"}}"""

    async def generate_next_turn(
        self,
        topic: str,
        personas: List[Persona],
        discussion_history: List[DiscussionTurn],
        guidance: str = None
    ) -> Tuple[str, str]:
        system_prompt = self._build_system_prompt(topic, personas, guidance)

        history_text = "\n".join([
            f"[{turn.timestamp:.1f}s] {turn.speaker}: {turn.content}"
            for turn in discussion_history
        ]) if discussion_history else "（讨论刚刚开始）"

        user_prompt = f"""当前讨论历史：
{history_text}

请选择下一位发言者（可以重复之前的发言者，也可以让还没发言的人参与），并生成其发言内容。
只返回JSON，不要有其他内容。"""

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.9,
            max_tokens=200
        )

        content = response.choices[0].message.content.strip()
        try:
            result = json.loads(content)
            return result.get("speaker", personas[0].name), result.get("content", "")
        except json.JSONDecodeError:
            speaker = personas[len(discussion_history) % len(personas)].name
            return speaker, content

    async def generate_opening(self, topic: str, persona: Persona) -> str:
        system_prompt = self._build_persona_prompt(persona)
        user_prompt = f"焦点小组讨论开始，主题是：{topic}。请你作为第一个发言者，表达你对这个话题的初步看法或提出问题。"

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.8,
            max_tokens=150
        )
        return response.choices[0].message.content.strip()

    async def generate_closing(self, topic: str, persona: Persona, discussion_summary: str) -> str:
        system_prompt = self._build_persona_prompt(persona)
        user_prompt = f"焦点小组讨论即将结束。总结一下讨论内容：{discussion_summary[:500]}...\n\n请你作为总结发言者，用一两句话分享你的最终感受或最大收获。"

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=100
        )
        return response.choices[0].message.content.strip()
