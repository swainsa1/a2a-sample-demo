from typing import Dict, Any
import re
from .agent import Agent
from .langgraph import LangGraphTool


class SentimentAgent(Agent):
    def __init__(self, name: str, model, registry: Dict[str, Agent]):
        super().__init__(name, model, registry)
        self.tool = LangGraphTool("sentiment-tool", model)

    async def on_message(self, message: Dict[str, Any]):
        if not isinstance(message, dict) or message.get("type") != "task":
            return

        text = message.get("task", "")
        task_id = message.get("task_id")
        # Ask the model for sentiment classification
        prompt = f"Classify the following text's sentiment as positive, negative, or neutral and give a one-sentence reason:\n\n{text}"
        try:
            raw = await self.tool.run(prompt)
        except Exception as e:
            raw = f"[tool error] {e}"

        # Try to extract sentiment from model output
        sentiment = None
        reason = raw.strip()
        m = re.search(r"\b(positive|negative|neutral)\b", raw, re.IGNORECASE)
        if m:
            sentiment = m.group(1).lower()

        # Fallback heuristic
        if not sentiment:
            text_l = text.lower()
            neg = sum(1 for w in ["bad", "sad", "angry", "frustrat", "upset", "delay"] if w in text_l)
            pos = sum(1 for w in ["good", "great", "happy", "glad", "pleased", "congrat"] if w in text_l)
            if neg > pos:
                sentiment = "negative"
                reason = f"matched negative keywords: {neg}"
            elif pos > neg:
                sentiment = "positive"
                reason = f"matched positive keywords: {pos}"
            else:
                sentiment = "neutral"
                reason = "no strong sentiment keywords found"

        result = {"sentiment": sentiment, "reason": reason}

        # Send result back to the requester
        reply = {
            "type": "result",
            "from": self.name,
            "to": message.get("from"),
            "task_id": task_id,
            "result": result,
        }
        await self.send(message.get("from"), reply)
