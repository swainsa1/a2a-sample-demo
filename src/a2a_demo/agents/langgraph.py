from typing import Any


class LangGraphTool:
    def __init__(self, name: str, model: Any):
        self.name = name
        self.model = model

    async def run(self, prompt: str) -> str:
        result = await self.model.generate(prompt)
        return result
