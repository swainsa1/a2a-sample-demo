from typing import Dict, Any
from .agent import Agent
from .langgraph import LangGraphTool


class ResponseAgent(Agent):
    def __init__(self, name: str, model, registry: Dict[str, Agent]):
        super().__init__(name, model, registry)
        self.tool = LangGraphTool("response-tool", model)

    async def on_message(self, message: Dict[str, Any]):
        if not isinstance(message, dict) or message.get("type") != "task":
            return

        text = message.get("task", "")
        meta = message.get("meta", {}) or {}
        sentiment = meta.get("sentiment")
        task_id = message.get("task_id")

        tone = "calm and supportive"
        if sentiment == "negative":
            tone = "reassuring and empathetic"
        elif sentiment == "positive":
            tone = "upbeat and encouraging"

        prompt = (
            f"You are a {tone} assistant. Given the user text below, produce a short (1-2 sentence)"
            f" supportive response that addresses their situation.\n\nUser text: {text}"
        )

        try:
            resp = await self.tool.run(prompt)
        except Exception as e:
            resp = f"[tool error] {e}"

        # Send result back
        reply = {
            "type": "result",
            "from": self.name,
            "to": message.get("from"),
            "task_id": task_id,
            "result": resp,
        }
        await self.send(message.get("from"), reply)
