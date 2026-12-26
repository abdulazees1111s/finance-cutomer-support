# FinBase RAG Customer Support Assistant

A grounded Retrieval-Augmented Generation (RAG) banking support assistant for FinBase policies (Fixed Deposits, UPI, Credit Cards, Savings Accounts, Personal Loans, and KYC). It combines a **FastAPI** backend and **ChromaDB** vector store (`gemini-3.5-flash-lite`) with a **React + Vite** chat UI, enforcing source citations, multi-turn history rewriting, session resets, and deterministic out-of-scope refusals.

## Problem & How It Works

Generic LLM chatbots and static FAQ pages create real risks in banking support:
- **Hallucinated rates & terms:** Models can invent interest rates, fees, or tenures that conflict with policy PDFs.
- **Lost context in follow-ups:** Multi-turn questions (e.g., senior-citizen tenures or foreclosure windows) break without conversation-aware rewriting.
- **Silent out-of-scope guesses:** Unsupported questions (such as a 30-year home loan when no policy exists) must be refused instead of paired with fake citations.
- **Slow, non-repeatable indexing:** Re-parsing and re-embedding policy PDFs on every restart wastes time and compute.

How the pipeline handles this:
1. **Section-Aware Ingestion & Metadata:** Extracts text and table/numeric figures from `sample_1.pdf`–`sample_6.pdf`, chunks by section with `source`, `page`, and `category` metadata, and indexes idempotently into ChromaDB (`vector_store.py`) via hash checks.
2. **Thresholded Retrieval:** Queries ChromaDB with conditional category filtering and a distance gate (`MAX_DISTANCE_THRESHOLD=1.00`) to drop weak matches before generation.
3. **Session-Aware Rewriting & Generation:** `POST /api/chat` rewrites follow-ups using stored `conversation_id` history and synthesizes grounded answers with `gemini-3.5-flash-lite`.
4. **Deterministic Refusal Guard & Reset:** Checks outputs against `REFUSAL_MARKERS`, forces `grounded: false` with zero source cards on refusals, and exposes `POST /api/chat/reset/{conversation_id}` to clear session state.
5. **Scrollable Support UI:** Renders citation pills, refusal notices, loading/error states, and a bounded `chatBox` with `useRef` auto-scroll.

## Why This Stack

- **FastAPI (`127.0.0.1:8000`):** Pydantic schemas, clean endpoints (`/api/chat`, `/api/chat/reset/{conversation_id}`), CORS control, and OpenAPI docs for strict contract compliance.
- **ChromaDB (`vector_store/`):** Local disk persistence with zero external database cost, metadata filtering, hash-based idempotent updates, and `MAX_DISTANCE_THRESHOLD=1.00` gating.
- **`gemini-3.5-flash-lite`:** Low latency and cost across both query rewriting and grounded synthesis during interactive demos and 20–30 question evaluation runs.
- **Deterministic Guardrails (`REFUSAL_MARKERS` + zero-source rule):** Keeps compliance outside prompt wording alone so ungrounded queries never ship misleading source pills.
- **React + Vite (`127.0.0.1:5173`):** Fast HMR on Intel macOS, simple `src/services/api.js` wiring, and full control over scrollable `chatBox` layout and resets.

*Trade-offs:* Local ChromaDB and in-memory sessions fit single-node demos and evals; high-concurrency production deployments would move sessions to Redis/Postgres and re-benchmark retrieval thresholds after any embedding or OCR changes.

## Architecture

![FinBase RAG Architecture](./architecture.png)

- **Backend API (`127.0.0.1:8000`):** FastAPI service with `/api/chat` and `/api/chat/reset/{conversation_id}`, CORS enabled for `http://127.0.0.1:5173`, request validation, multi-turn query rewriting, a deterministic refusal guard (`REFUSAL_MARKERS`), and zero-source attribution when ungrounded.
- **Ingestion & Retrieval:** Section-aware PDF chunking across `sample_1.pdf`–`sample_6.pdf` preserving table structure and numeric figures, tagged with `source`, `page`, and `category` metadata, and indexed idempotently into ChromaDB (`vector_store.py`) with `MAX_DISTANCE_THRESHOLD=1.00` and conditional category filtering.
- **Frontend UI (`127.0.0.1:5173`):** React + Vite client featuring a bounded, auto-scrolling `chatBox`, suggested prompt chips, citation pills (`document · p.X · section`), refusal banners, loading/error states, and `Reset Chat`.

## Repository Structure

```text
finance cutomer support/
├── .gitignore
├── README.md
├── architecture.png
├── backend/
│   ├── .env.example
│   ├── requirements.txt
│   ├── app/
│   │   ├── config.py
│   │   ├── main.py
│   │   ├── evaluation/
│   │   ├── routes/
│   │   ├── schemas/
│   │   └── services/
│   ├── data/
│   │   └── sample_1.pdf ... sample_6.pdf
│   └── scripts/
│       └── generate_sample_pdfs.py
└── frontend/
    ├── index.html
    ├── package.json
    ├── package-lock.json
    ├── vite.config.js
    └── src/
        ├── main.jsx
        ├── App.jsx
        └── services/
            └── api.js
