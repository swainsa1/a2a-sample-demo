from typing import List, Dict, Any
from .agent import Agent


class SupervisorAgent(Agent):
    def __init__(self, name: str, model, registry: Dict[str, Agent]):
        super().__init__(name, model, registry)
        self.results: List[Dict[str, Any]] = []

    async def assign_tasks(self, tasks: List[str], children: List[str]):
        for i, task in enumerate(tasks):
            to = children[i % len(children)]
            message = {
                "type": "task",
                "from": self.name,
                "to": to,
                "task": task,
                "task_id": i,
            }
            print(f"[{self.name}] assigning task {i} to {to}: {task}")
            await self.send(to, message)

    async def on_message(self, message: Dict[str, Any]):
        if message.get("type") == "result":
            print(f"[{self.name}] got result from {message.get('from')}: {message.get('result')}")
            self.results.append(message)
        else:
            print(f"[{self.name}] unknown message: {message}")

    async def process_text(self, text: str, timeout: float = 10.0) -> Dict[str, Any]:
        registry = self.registry
        if "sentiment-agent" not in registry or "response-agent" not in registry:
            raise RuntimeError("Required child agents not registered")

        task1 = {"type": "task", "from": self.name, "to": "sentiment-agent", "task": text}
        sentiment_result = await self.send_and_wait("sentiment-agent", task1, timeout=timeout)

        sentiment_value = None
        if isinstance(sentiment_result, dict):
            sentiment_value = sentiment_result.get("sentiment")
        else:
            sentiment_value = sentiment_result

        task2 = {
            "type": "task",
            "from": self.name,
            "to": "response-agent",
            "task": text,
            "meta": {"sentiment": sentiment_value},
        }
        response_result = await self.send_and_wait("response-agent", task2, timeout=timeout)

        out = {"sentiment": sentiment_value, "response": response_result}
        self.results.append({"type": "result", "from": "orchestrator", "task_id": None, "result": out})
        return out
