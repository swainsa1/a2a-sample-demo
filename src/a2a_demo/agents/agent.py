import asyncio
import uuid
from typing import Dict, Any, Optional, List


class Agent:
    """Base agent with inbox and registry."""

    def __init__(self, name: str, model, registry: Dict[str, "Agent"]):
        self.name = name
        self.model = model
        self.registry = registry
        self.inbox: asyncio.Queue = asyncio.Queue()
        self._pending: Dict[str, asyncio.Future] = {}

    async def send(self, to: str, message: Dict[str, Any]):
        target = self.registry.get(to)
        if not target:
            raise RuntimeError(f"Unknown agent: {to}")
        await target.inbox.put(message)

    async def send_and_wait(self, to: str, message: Dict[str, Any], timeout: Optional[float] = 10.0) -> Any:
        if "task_id" not in message or message.get("task_id") is None:
            message["task_id"] = uuid.uuid4().hex

        fut = asyncio.get_event_loop().create_future()
        self._pending[str(message["task_id"])] = fut
        try:
            await self.send(to, message)
            return await asyncio.wait_for(fut, timeout=timeout)
        finally:
            self._pending.pop(str(message["task_id"]), None)

    async def on_message(self, message: Dict[str, Any]):
        raise NotImplementedError()

    async def handle_loop(self):
        while True:
            msg = await self.inbox.get()
            if msg is None:
                break
            try:
                if isinstance(msg, dict) and msg.get("type") == "result":
                    tid = str(msg.get("task_id"))
                    fut = self._pending.get(tid)
                    if fut and not fut.done():
                        fut.set_result(msg.get("result"))
                await self.on_message(msg)
            except Exception as e:
                print(f"[{self.name}] error handling message: {e}")
