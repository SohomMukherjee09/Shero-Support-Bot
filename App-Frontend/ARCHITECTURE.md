# Shero Support Bot — Frontend System Architecture

## 1. System Overview

`shero_frontend` is the **Streamlit Web UI** for **Shero Support Bot**, an e-commerce AI customer support chatbot. It communicates exclusively with the FastAPI backend over HTTP/NDJSON via [`api_client.py`](./src/shero_frontend/api_client.py), including thread history persistence via `/threads`.

```mermaid
flowchart TD
    User["User (Customer / Support)"] --> App["Streamlit App Shell (Sidebar & Threads)"]

    subgraph Views["Workspace Views"]
        Chat["Chat View"]
        Eval["Evaluation View"]
    end

    App --> Views
    Views --> Cite["Citation Tooltips & Cards"]
    Views --> API["FastAPI Backend"]
```

---

## 2. Package & Module Layout ([App-Frontend/src/shero_frontend/](./src/shero_frontend/))

| Module | Responsibility | Key Files |
|---|---|---|
| Root App & Config | Streamlit entrypoint, session initialization, logo, root `.env` & API URL config | [`app.py`](./src/shero_frontend/app.py), [`config.py`](./src/shero_frontend/config.py) |
| HTTP Client | Typed `httpx` wrapper for all FastAPI endpoints, session headers, error normalisation, and NDJSON streaming | [`api_client.py`](./src/shero_frontend/api_client.py) |
| Caching & Executors | Streamlit `@st.cache_data` API wrappers, cache invalidation, and shared `ThreadPoolExecutor` for async chat | [`cache.py`](./src/shero_frontend/cache.py) |
| UI Helpers | Label/timestamp formatting, status badge styling, correlation ID tracking, and toast error notifications | [`helpers.py`](./src/shero_frontend/helpers.py) |
| [`components/`](./src/shero_frontend/components/) | Reusable Streamlit UI components for sidebar navigation/threads and interactive inline citation tooltips | [`sidebar.py`](./src/shero_frontend/components/sidebar.py), [`citations.py`](./src/shero_frontend/components/citations.py) |
| [`views/`](./src/shero_frontend/views/) | Modular Streamlit workspace views for customer support chat and evaluation metrics | [`chat_view.py`](./src/shero_frontend/views/chat_view.py), [`evaluation_view.py`](./src/shero_frontend/views/evaluation_view.py) |

---

## 3. Data & Storage Architecture

### Persistence & Configuration
- **Backend-Owned Thread Persistence**: Chat threads and message histories are stored by the backend and accessed over HTTP via [`api_client.py`](./src/shero_frontend/api_client.py) (`/threads`, `/threads/{thread_id}`, `/threads/{thread_id}/messages`). The frontend maintains no local database.
- **Configuration ([`config.py`](./src/shero_frontend/config.py))**: Loads root `.env`, sets `API_BASE_URL` from `API_URL` (defaulting to `http://127.0.0.1:8000`), and sets `TOP_K` (default `5`).

---

## 4. UI Workspaces & Views ([`views/`](./src/shero_frontend/views/))

1. **Shell & Navigation ([`app.py`](./src/shero_frontend/app.py), [`components/sidebar.py`](./src/shero_frontend/components/sidebar.py))**:
   - **Sidebar**: Hosts the **New Chat** button, saved thread list (switch/delete), the **Evaluation** button, and the live backend status indicator (`cached_check_health`).
2. **Customer Support Chat ([`chat_view.py`](./src/shero_frontend/views/chat_view.py))**:
   - Multi-turn Q&A for FAQs, orders, and conversations scoped by `thread_id`.
   - Runs queries on a background `ThreadPoolExecutor` (`get_chat_executor`) with `@st.fragment(run_every="0.3s")` polling (`_poll_pending_chat`), displays streaming thinking steps, and renders interactive inline citation tooltips linked to source cards ([`components/citations.py`](./src/shero_frontend/components/citations.py)).
3. **Evaluation ([`evaluation_view.py`](./src/shero_frontend/views/evaluation_view.py))**:
   - Displays retrieval and answer quality metrics from `/evaluation/scorecard` and provides buttons to re-ingest the corpus or trigger a new evaluation run.

---

## 5. Backend Integration & Streaming ([`api_client.py`](./src/shero_frontend/api_client.py))

- **Request Context**: `_build_headers` attaches optional `X-Session-Id` and request context headers on backend calls.
- **Error Handling**: `_parse_response` normalises HTTP errors, backend `{error_code, message}` payloads, and connection failures into uniform result dictionaries. Errors are surfaced in the UI as styled red toast notifications (`render_api_error`).
- **Streaming**: `stream_knowledge_query` consumes `application/x-ndjson` events from `POST /knowledge/query` to update thinking steps and deliver the final answer with citations.

---

## 6. Observability & Testing

### Observability & Diagnostics
The frontend surfaces backend readiness in the sidebar via `cached_check_health` (`GET /health`) and tracks `last_correlation_id` in Streamlit session state for tracing requests back to backend logs. Backend and network failures are caught in [`api_client.py`](./src/shero_frontend/api_client.py) and displayed as red toast notifications rather than unhandled tracebacks.

### Testing ([`tests/`](./tests/))
Tests under [`tests/`](./tests/) run offline without a live backend or Streamlit server:

1. **API Client ([`test_api_client.py`](./tests/test_api_client.py))** — Uses `httpx.MockTransport` to verify knowledge queries, `/threads` CRUD operations, error payload parsing, NDJSON streaming, and unreachable-backend handling.
2. **UI Views ([`test_ui_views.py`](./tests/test_ui_views.py))** — Tests UI helpers, citation formatting, background job handling, and view rendering with mocked Streamlit/API calls.
