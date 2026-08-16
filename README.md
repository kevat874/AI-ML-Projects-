# Athenaeum — AI-Powered Multi-Agent Research Assistant

A production-shaped research platform: upload PDFs, ask questions, get
cited answers, compare papers, generate reports — backed by a LangGraph
multi-agent pipeline over a hybrid (vector + keyword) retrieval index.

> **Resume line:**
> *Developed a production-ready multi-agent research platform using RAG and
> LLMs with document processing, vector search, and automated report
> generation.*

---

## What it does

- **Search the web** — a `SearchAgent` node queries the live web when a
  question needs current information.
- **Read PDFs** — upload triggers background extraction (`pdfplumber`),
  chunking, embedding (`sentence-transformers`), and indexing.
- **Summarize papers** — a dedicated `SummarizerAgent` produces structured
  summaries (findings, methodology, limitations).
- **Generate reports** — a `ReportAgent` writes a full markdown report with
  a sources section, saved and browsable in the Reports tab.
- **Answer questions** — a `QAAgent` answers using retrieved chunks + recent
  conversation history, with inline `[n]` citations.
- **Compare documents** — a `ComparisonAgent` builds a markdown comparison
  table across multiple papers.
- **Cite sources automatically** — every generation agent shares one
  citation-formatting utility, so every answer traces back to the exact
  chunk (with page number) or web result it came from.

## Architecture

```
research-assistant/
├── backend/                  FastAPI application
│   └── app/
│       ├── agents/           LangGraph multi-agent graph
│       │   ├── graph.py          orchestration: planner -> retrieval/web -> generation
│       │   ├── planner_agent.py  intent classification / routing
│       │   ├── retrieval_agent.py
│       │   ├── web_search_agent.py
│       │   ├── qa_agent.py
│       │   ├── summarizer_agent.py
│       │   ├── comparison_agent.py
│       │   ├── report_agent.py
│       │   └── chitchat_agent.py
│       ├── services/
│       │   ├── embeddings.py     sentence-transformers wrapper
│       │   ├── vector_store.py   ChromaDB + BM25 hybrid search
│       │   ├── pdf_processor.py  extraction + chunking
│       │   ├── web_search.py     DuckDuckGo search wrapper
│       │   └── llm.py            OpenAI / Gemini provider switch
│       ├── evaluation/       retrieval + answer-quality metrics, runnable eval harness
│       ├── routers/          auth, documents, chat, reports, admin
│       ├── models.py         SQLAlchemy models (Postgres)
│       └── main.py           FastAPI app entrypoint
├── frontend/                 React + Tailwind SPA
│   └── src/
│       ├── pages/            Workspace (chat), Documents, Reports, Admin, Login
│       ├── components/       Shell, ChatMessage (citations + agent trace), DocumentPanel
│       └── lib/               api client, auth context
├── docker-compose.yml        postgres + backend + frontend, one command
└── .github/workflows/ci.yml  test backend, build frontend, build both images
```

### Multi-agent flow

Every chat turn runs through a LangGraph `StateGraph`:

1. **Planner** classifies the message: `qa`, `summarize`, `compare`,
   `report`, or `chitchat`.
2. Research intents fan out to **Retrieval** (hybrid vector + BM25 search
   over the user's documents) and, if the query implies it needs current
   information, **Web Search**.
3. The router dispatches to the matching generation agent, which all share
   the same numbered-citation context builder — so citations look and work
   identically whether the answer came from the QA, summarizer, comparison,
   or report agent.
4. The turn (question + answer + citations + agent trace) is persisted to
   Postgres, giving every conversation durable memory across turns.

### Hybrid search

`vector_store.py` fuses two retrieval signals instead of relying on vectors
alone:

- **Dense**: cosine similarity over `sentence-transformers` embeddings in
  ChromaDB — good at paraphrase and semantic matches.
- **Sparse**: BM25 keyword scoring — good at exact terms, acronyms, model
  names, numbers that embeddings blur together.

Scores are combined with a weighted sum (`HYBRID_ALPHA`, default 0.6 toward
vector) and re-ranked, so the system doesn't miss either kind of query.

### Evaluation

`app/evaluation/metrics.py` implements precision@k / recall@k against a
labeled test set (`sample_eval_set.json`), plus embedding-based answer
*relevancy* (does the answer address the question) and *faithfulness*
(is the answer actually grounded in its cited chunks). Run:

```bash
cd backend && python -m app.evaluation.run_eval
```

Results are stored in `evaluation_runs` and shown on the Admin dashboard.

---

## Running it

### Option A — Docker Compose (recommended)

```bash
cp backend/.env.example backend/.env
# edit backend/.env: set OPENAI_API_KEY (or GEMINI_API_KEY + LLM_PROVIDER=gemini)

docker compose up --build
```

- Frontend: http://localhost:5173
- Backend docs (Swagger): http://localhost:8000/docs

The first account you register becomes the admin account.

### Option B — Local dev

**Backend**

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # edit as needed; point DATABASE_URL at a local Postgres
uvicorn app.main:app --reload
```

**Frontend**

```bash
cd frontend
npm install
npm run dev
```

You'll need a running Postgres instance (`docker run -p 5432:5432 -e POSTGRES_PASSWORD=postgres postgres:16-alpine` works fine for local dev). Tables are created automatically on backend startup.

---

## Notable design choices (things worth mentioning in an interview)

- **Provider-agnostic LLM layer** (`services/llm.py`): switching between
  OpenAI and Gemini is a single env var, not a code change — every agent
  goes through `get_chat_model()`.
- **Shared citation contract** (`agents/context_utils.py`): every generation
  agent builds its numbered source list the same way, so the frontend has
  one citation renderer for QA answers, summaries, comparisons, and reports.
- **Background PDF processing**: uploads return immediately; extraction,
  chunking, and embedding happen in a FastAPI background task, with the
  frontend polling document status.
- **Role-based access**: JWT auth, with the first registered user promoted
  to admin; admin-only routes are enforced server-side via a dependency,
  not just hidden in the UI.
- **CI**: backend tests run against a real Postgres service container (not
  SQLite) so the Postgres-specific UUID columns are actually exercised;
  frontend build and both Docker images are verified on every push.

## What's stubbed vs. production-real

This is a portfolio-scale build, so a few things are intentionally simple
and called out rather than hidden:

- **Web search** uses DuckDuckGo (no API key needed) — swap in
  Tavily/Bing/SerpAPI in `services/web_search.py` for production rate limits.
  A Tavily connector is already available if you want to wire it in.
- **DB migrations**: tables are created via `Base.metadata.create_all()` on
  startup for simplicity. A real deployment should use Alembic migrations.
- **AWS deployment**: `docker-compose.yml` runs the full stack locally;
  the same images are what you'd push to ECR and run on ECS/Fargate or EC2
  behind an ALB, with RDS Postgres replacing the `db` container.
