# Shero Support Bot — Backend Architecture

This document describes the backend architecture for **Shero Support Bot** (`App-Backend/`), aligned with the end-to-end architecture flow and API design.

**Tech stack:** Python 3.11+, FastAPI, SQLite, synthetic CSV datasets, optional external FAQ provider configured via `.env`, managed as a `uv` monorepo (`shero-support-bot`).

---

**Core boundary:** Reviewer replies are **never** inserted back into the chatbot conversation. They are exposed only through the Track Ticket endpoints (`GET /tickets/{ticket_id}` for customers, `GET /admin/tickets/{ticket_id}` for reviewers/admins).

---

## 1. Backend Folder Structure

```text
App-Backend/
├── ARCHITECTURE.md
├── README.md
├── data/
│   └── knowledge_base/         # FAQ & knowledge base datasets
├── reports/                    # Backend evaluation reports
├── scripts/                    # Data loading & reset utilities
├── storage/                    # Local SQLite DB & runtime logs (gitignored)
├── src/
│   └── shero_backend/
│       ├── agents/             # Chatbot & ticket creation agents
│       ├── api/                # FastAPI app & route handlers
│       │   └── routes/         # auth, chat, orders, tickets, admin, health
│       ├── config/             # Settings, .env loading, DB connection, logging
│       ├── models/             # SQLite ORM / table definitions
│       ├── rag/                # Answer generation, prompts, citations
│       │   ├── ingestion/      # CSV validation, loading, chunking, indexing
│       │   └── retrieval/      # Primary FAQ retrieval, keyword fallback, alternate FAQ
│       ├── repositories/       # Data access layer (users, faqs, orders, tickets, audit)
│       ├── schemas/            # Pydantic request/response schemas
│       ├── services/           # Business logic (intent, lookup, ticket creation, review)
│       └── tools/              # Agent tools (faq_retrieval, order_lookup, ticket_tool)
└── tests/
    ├── evaluation/             # Retrieval & workflow evaluation tests
    └── integration/            # API & DB integration tests
```

---

## 2. FastAPI Routes

### Authentication

| Method | Route | Purpose | Access |
|---|---|---|---|
| `POST` | `/auth/login` | Authenticate user and issue session/token | Public |
| `POST` | `/auth/logout` | Invalidate current session | Signed-in |
| `GET` | `/auth/me` | Return current user ID and role | Signed-in |

Password hashing and server-verified sessions/tokens are enforced. Client-supplied roles are never trusted.

### Health, Chatbot & Orders

| Method | Route | Purpose | Access |
|---|---|---|---|
| `GET` | `/health` | Backend health check | Public |
| `POST` | `/chat` | Route message through chatbot agent & tools; persist conversation | Customer |
| `GET` | `/conversations` | List current customer's conversations | Customer |
| `GET` | `/conversations/{conversation_id}/messages` | Read own conversation history | Customer |
| `GET` | `/orders/{order_id}` | Retrieve owned order status/details | Customer |

### Customer Tickets & Tracking

| Method | Route | Purpose | Access |
|---|---|---|---|
| `POST` | `/tickets` | Escalate issue via ticket creation agent and enqueue for review | Customer |
| `GET` | `/tickets` | List tickets belonging to current customer | Customer |
| `GET` | `/tickets/{ticket_id}` | Show ticket status, decision, and **published** reviewer reply | Ticket owner |

Backend resolves customer identity from authentication, verifies ownership of the conversation and order, loads history from SQLite, and generates the ticket summary server-side.

### Admin / Human Reviewer

| Method | Route | Purpose | Access |
|---|---|---|---|
| `GET` | `/admin/tickets` | List/filter review queue (status, date, assignment) | Reviewer/Admin |
| `GET` | `/admin/tickets/{ticket_id}` | Full ticket, summary, customer & order details, internal notes | Reviewer/Admin |
| `GET` | `/admin/conversations/{conversation_id}/messages` | Inspect full case conversation history | Reviewer/Admin |
| `PATCH` | `/admin/tickets/{ticket_id}/assign` | Assign ticket to a reviewer | Reviewer/Admin |
| `PATCH` | `/admin/tickets/{ticket_id}` | Update status, decision, `public_reply`, and optional `internal_note` | Assigned reviewer/Admin |
| `GET` | `/admin/tickets/{ticket_id}/audit` | View audit trail of ticket changes and reviewer actions | Admin / authorized reviewer |

---

## 3. FAQ Fallback Chain

1. **Primary FAQ Retrieval** — search approved FAQ knowledge (`faqs` table / `faq.csv`).
2. **Keyword Search Fallback** — run local keyword matching if primary retrieval misses or errors.
3. **Alternate FAQ Source (Optional)** — query external provider configured via `.env` with timeout and safe error handling.
4. **Escalation Offer** — if no trusted answer is found, never fabricate an answer; offer human escalation to create a ticket.

All answers record which retrieval `source` produced them. API keys remain strictly server-side.

```dotenv
DATABASE_URL=sqlite:///./App-Backend/storage/support.db
ALT_FAQ_API_URL=
ALT_FAQ_API_KEY=
ALT_FAQ_TIMEOUT_SECONDS=5
```

---

## 4. Ticket States & Decisions

Keep `status` and `decision` as separate fields so an approved refund can remain `pending_action` until executed by a separate business workflow.

- **Statuses:** `queued`, `in_review`, `pending_customer`, `pending_action`, `resolved`, `rejected`
- **Decisions:** `refund`, `return`, `replacement`, `out_of_policy`, `more_information_needed`

---

## 5. SQLite Data Model

| Table | Core Fields |
|---|---|
| `users` | `id`, `name`, `email`, `password_hash`, `role` |
| `faqs` | `id`, `question`, `answer`, `category`, `active` |
| `orders` | `order_id`, `customer_id`, `status`, `item`, `created_at` |
| `conversations` | `id`, `customer_id`, `created_at` |
| `messages` | `id`, `conversation_id`, `sender`, `content`, `created_at` |
| `tickets` | `id`, `customer_id`, `order_id`, `conversation_id`, `summary`, `status`, `decision`, `assignee_id`, `public_reply`, `internal_note`, `created_at`, `updated_at` |
| `ticket_audit` | `id`, `ticket_id`, `actor_id`, `action`, `created_at` |

### CSV Validation (Day 1)

Before importing `faq.csv` (30–50 rows), `orders.csv` (100–300 rows), and `conversations.csv` into SQLite:
- Validate required column names
- Verify unique primary IDs
- Reject/handle missing required values
- Validate date formats
- Verify order-to-customer references

---

## 6. Security & Safeguards

- Authenticate users and enforce role-based access control on every protected route.
- Enforce resource ownership checks on orders, conversations, and tickets (prevent IDOR).
- Never expose `internal_note` in customer-facing responses.
- Keep secrets in `.env` (commit only `.env.example`).
- Record all reviewer changes in `ticket_audit`.
- Use only synthetic data during development and testing.
