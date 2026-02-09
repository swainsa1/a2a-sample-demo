"""Packaged server module exposing `app` for ASGI and used by the package entrypoint."""

import asyncio
from typing import Dict, Any
from fastapi import FastAPI

from a2a_demo.agents.models import FoundationModel
from a2a_demo.agents.supervisor_agent import SupervisorAgent
from a2a_demo.agents.sentiment_agent import SentimentAgent
from a2a_demo.agents.response_agent import ResponseAgent

app = FastAPI()

# Global runtime state for demo server
RUNTIME: Dict[str, Any] = {
    "registry": {},
    "tasks": [],
    "agent_tasks": [],
}


@app.on_event("startup")
async def startup_event():
    registry = {}

    sup_model = FoundationModel("SupervisorModel-v1")
    model_a = FoundationModel("SentimentModel-v1")
    model_b = FoundationModel("ResponseModel-v1")

    supervisor = SupervisorAgent("supervisor", sup_model, registry)
    sentiment = SentimentAgent("sentiment-agent", model_a, registry)
    responder = ResponseAgent("response-agent", model_b, registry)

    for a in (supervisor, sentiment, responder):
        registry[a.name] = a

    RUNTIME["registry"] = registry
    RUNTIME["supervisor"] = supervisor

    # Start agent handler loops
    loops = [asyncio.create_task(a.handle_loop()) for a in registry.values()]
    RUNTIME["agent_tasks"] = loops


@app.on_event("shutdown")
async def shutdown_event():
    registry = RUNTIME.get("registry", {})
    # send sentinel to stop handler loops
    for a in registry.values():
        await a.inbox.put(None)
    # optionally wait for tasks
    for t in RUNTIME.get("agent_tasks", []):
        try:
            await t
        except Exception:
            pass


@app.post("/assign")
async def assign(payload: Dict[str, Any]):
    """Assign tasks via the supervisor.

    Expected payload: {"tasks": [..], "children": [..]}
    """
    supervisor: SupervisorAgent = RUNTIME.get("supervisor")
    if not supervisor:
        return {"error": "supervisor not initialized"}

    # Support an orchestrated single-text workflow if `text` is provided
    if "text" in payload:
        text = payload.get("text")
        try:
            out = await supervisor.process_text(text)
            return {"status": "ok", "result": out}
        except Exception as e:
            return {"error": str(e)}

    tasks = payload.get("tasks") or []
    children = payload.get("children") or ["sentiment-agent", "response-agent"]
    await supervisor.assign_tasks(tasks, children)
    return {"status": "assigned", "count": len(tasks)}


@app.get("/results")
async def results():
    supervisor: SupervisorAgent = RUNTIME.get("supervisor")
    if not supervisor:
        return {"error": "supervisor not initialized"}
    return {"results": supervisor.results}


@app.get("/agents")
async def agents():
    registry = RUNTIME.get("registry", {})
    return {"agents": list(registry.keys())}
