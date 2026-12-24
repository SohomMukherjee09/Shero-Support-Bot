# Shero Support Bot — Frontend Web UI

Streamlit frontend for **Shero Support Bot**, an e-commerce AI customer support chatbot. For component layout and API details, see [ARCHITECTURE.md](./ARCHITECTURE.md).

## Overview

`shero_frontend` is a **Streamlit** chat interface that communicates with the **FastAPI backend** over HTTP and NDJSON streaming:

- **Customer Support Chat**: Multi-turn Q&A for FAQs, orders, and conversations with non-blocking background execution, streaming thinking steps, and inline citation tooltips linked to source cards.
- **Evaluation Scorecard**: Inspect retrieval and answer quality metrics, trigger corpus re-ingestion, and run evaluations.
- **Backend-Synced Thread Persistence**: Saved chat threads and message histories are persisted by the backend via the `/threads` API (no separate frontend database).
- **Toast Error Notifications**: API and connection errors are surfaced as red toast notifications in the UI.

## Prerequisites

- Python `3.11+` and [`uv`](https://docs.astral.sh/uv/) (managed from the [root project](../pyproject.toml))
- The FastAPI backend running on `http://127.0.0.1:8000` (override via `API_URL` in the root `.env`)

## Quick Start (from repo root)

```powershell
# 1. Install dependencies (if not already done)
uv sync

# 2. Start the Streamlit UI
uv run streamlit run App-Frontend/src/shero_frontend/app.py --server.port 8124
```

Open `http://127.0.0.1:8124` in your browser.

## Using the UI

- **Sidebar Controls**: Click **New Chat** to start a fresh conversation, switch or delete saved threads under **Recents**, open **Evaluation**, and monitor live backend status.
- **Chat**: Ask questions about FAQs, orders, or conversations with expandable source citations.

## Development & Tests (from repo root)

```powershell
uv run pytest App-Frontend/tests
uv run ruff check App-Frontend/src App-Frontend/tests
```
