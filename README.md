# a2a-sample-demo

Demo project showing 3 agents (Supervisor, Sentiment, Response) communicating via an in-memory agent-to-agent (a2a) protocol. The Supervisor orchestrates sentiment analysis followed by a supportive response generation.

## Project Structure

```
src/a2a_demo/
├── __main__.py          # Package entrypoint (starts uvicorn server)
├── server.py            # FastAPI ASGI server
├── run_demo.py          # CLI demo runner
└── agents/
    ├── agent.py         # Base agent with inbox/send/handle_loop
    ├── models.py        # FoundationModel wrapper (OpenAI + stub fallback)
    ├── langgraph.py     # Minimal single-tool LangGraph wrapper
    ├── supervisor_agent.py   # Orchestrates sentiment → response
    ├── sentiment_agent.py    # Sentiment classification
    └── response_agent.py     # Supportive response generation
```

## Quick Start (uv - Recommended)

This project uses [Astral uv](https://docs.astral.sh/uv/) for packaging and dependency management.

1. Install `uv`: https://docs.astral.sh/uv/getting-started/installation/

2. Start the server:
```bash
uv run a2a-demo
```

3. Test the orchestrated endpoint:
```bash
curl -X POST http://127.0.0.1:8000/assign \
  -H "Content-Type: application/json" \
  -d '{"text":"I got my driver lic renewed after long delay."}' | jq
```

**Expected response:**
```json
{
  "status": "ok",
  "result": {
    "sentiment": "positive",
    "response": "That's great news! Congratulations on getting your driver's license renewed..."
  }
}
```

## Alternative: Manual Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Start the server
uvicorn a2a_demo.server:app --reload

# Or run the CLI demo
python -m a2a_demo.run_demo
```

## OpenAI Integration

To use real OpenAI models instead of the stub fallback:

1. Create a `.env` file in the project root:
```bash
OPENAI_API_KEY=sk-...
```

2. Restart the server — `FoundationModel` will auto-detect the API key and use OpenAI.

Supported env vars: `OPENAI_API_KEY` or `OPEN_API_API_KEY`

## API Endpoints

- **POST /assign** — Orchestrate sentiment + response for input text
  - Body: `{"text": "your text here"}`
- **GET /results** — View all collected results
- **GET /agents** — List active agent names

## How It Works

1. **Supervisor** receives text and sends it to **SentimentAgent**
2. **SentimentAgent** classifies sentiment (positive/negative/neutral) using LangGraph + FoundationModel
3. **Supervisor** receives sentiment result, then sends text + sentiment context to **ResponseAgent**
4. **ResponseAgent** generates a supportive response tailored to the detected sentiment
5. **Supervisor** returns combined result: `{sentiment, response}`

Each agent runs an async message loop; agents communicate via in-memory queues using the a2a protocol (message dicts with `type`, `from`, `to`, `task`, `result`).
