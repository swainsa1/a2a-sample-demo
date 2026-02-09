import asyncio
import random
import os
from typing import Any, Optional

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

try:
    import openai
except Exception:
    openai = None


class FoundationModel:
    def __init__(self, name: str, provider: Optional[str] = None, model: Optional[str] = None):
        api_key = os.getenv("OPENAI_API_KEY") or os.getenv("OPEN_API_API_KEY")
        self.name = name
        self.provider = provider or ("openai" if api_key else "stub")
        self.model_name = model or os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        if self.provider == "openai" and openai is not None and api_key:
            openai.api_key = api_key

    async def generate(self, prompt: str) -> str:
        api_key = os.getenv("OPENAI_API_KEY") or os.getenv("OPEN_API_API_KEY")
        if self.provider == "openai" and openai is not None and api_key:
            return await asyncio.to_thread(self._call_openai, prompt)
        await asyncio.sleep(random.uniform(0.2, 0.8))
        return f"{self.name} -> {prompt[::-1]}"

    def _call_openai(self, prompt: str) -> str:
        try:
            api_key = os.getenv("OPENAI_API_KEY") or os.getenv("OPEN_API_API_KEY")
            if hasattr(openai, "OpenAI"):
                client = openai.OpenAI(api_key=api_key) if api_key else openai.OpenAI()
                resp = client.chat.completions.create(
                    model=self.model_name,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=256,
                )
                try:
                    return resp.choices[0].message.content.strip()
                except Exception:
                    try:
                        return resp.choices[0]["message"]["content"].strip()
                    except Exception:
                        try:
                            return resp.choices[0]["text"].strip()
                        except Exception:
                            return str(resp)
            if hasattr(openai, "ChatCompletion"):
                resp = openai.ChatCompletion.create(
                    model=self.model_name,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=256,
                )
                try:
                    return resp.choices[0].message.content.strip()
                except Exception:
                    return str(resp)
            return "[openai error] unsupported openai package interface"
        except Exception as e:
            return f"[openai error] {e}"
