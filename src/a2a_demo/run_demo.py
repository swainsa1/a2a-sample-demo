"""Run a small demo of a2a supervisor and two task agents.

Usage:
    python -m a2a_demo.run_demo

This script creates three agents, gives each agent its own FoundationModel
instance, and demonstrates the simple a2a protocol in-memory.
"""

import asyncio
from a2a_demo.agents.supervisor_agent import SupervisorAgent
from a2a_demo.agents.sentiment_agent import SentimentAgent
from a2a_demo.agents.response_agent import ResponseAgent
from a2a_demo.agents.models import FoundationModel


async def main():
    registry = {}

    # Create per-agent foundation models (distinct identities)
    sup_model = FoundationModel("SupervisorModel-v1")
    model_a = FoundationModel("SentimentModel-v1")
    model_b = FoundationModel("ResponseModel-v1")

    # Instantiate agents (they receive the registry to perform send lookups)
    supervisor = SupervisorAgent("supervisor", sup_model, registry)
    worker_a = SentimentAgent("sentiment-agent", model_a, registry)
    worker_b = ResponseAgent("response-agent", model_b, registry)

    # Register agents so they can address each other by name
    for a in (supervisor, worker_a, worker_b):
        registry[a.name] = a

    # Start each agent's handler loop
    tasks = [asyncio.create_task(a.handle_loop()) for a in registry.values()]

    # Supervisor assigns a few tasks using the a2a protocol
    tasks_to_assign = [
        "Analyze customer feedback",
        "Produce a short summary",
        "Suggest 3 ML hyperparams",
    ]

    await supervisor.assign_tasks(tasks_to_assign, ["sentiment-agent", "response-agent"])

    # Wait for results to arrive
    await asyncio.sleep(2)

    # Shutdown: send None sentinel to each agent
    for a in registry.values():
        await a.inbox.put(None)

    await asyncio.gather(*tasks)


if __name__ == "__main__":
    asyncio.run(main())
