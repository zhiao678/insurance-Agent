# Agent Service

FastAPI service for insurance product lookup, chat-thread management, and an insurance-advisor agent backed by PostgreSQL, LangGraph, Milvus, and Ollama.

## Requirements

- Python 3.14
- `uv`
- PostgreSQL
- Milvus
- Ollama with `qwen3-embedding:0.6b` available locally
- DeepSeek and MinerU API credentials

## Setup

```powershell
uv sync
Copy-Item .env.example .env
```

Set the database, model, MinerU, and Milvus values in `.env`. Do not commit `.env` or place real credentials in `.env.example`.

## Run

On Windows, start the service through the project entry point so the Selector event-loop policy is set before Psycopg initializes:

```powershell
uv run agent-service
```

On Linux or macOS, either use the same entry point or run Uvicorn directly:

```sh
uv run uvicorn app.main:app --host 0.0.0.0 --port 8001
```

The configured host and port can be changed with `APP_HOST` and `APP_PORT`. The health endpoint is `GET /health`; interactive API documentation is available at `/docs`.

## Build the RAG index

Ensure PostgreSQL, Milvus, Ollama, and the MinerU credentials are configured, then run:

```sh
uv run python scripts/ingest_rag.py
```

## Test

```sh
uv run python -m unittest discover -s tests -v
```

The tests cover API validation and serialization, chat-thread ownership handling, and the RAG ingestion product lookup.
