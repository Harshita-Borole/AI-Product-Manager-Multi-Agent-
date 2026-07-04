# AI Product Manager

A multi-agent system that takes a raw product idea and autonomously produces a PRD,
prioritized feature list, user stories, sprint plan, risk analysis, and roadmap --
gated behind a human-in-the-loop approval step with a feedback-driven, **selective**
revision loop (only the agents affected by the feedback re-run, not the whole pipeline).

Built with LangGraph (orchestration), LangChain + Google Gemini (LLM), Tavily (live
market research), LangSmith (tracing), Flask + SSE (backend/streaming), and
React + Tailwind + React Flow (frontend, with a live graph visualization that lights up
each agent node as it runs).

See [ARCHITECTURE.md](./ARCHITECTURE.md) for the state schema, fan-out/fan-in design,
HITL interrupt mechanism, and conditional revision router -- the four things worth being
able to explain in detail.

## Project layout

```
backend/    Flask app, LangGraph graph, Pydantic schemas, SQLite persistence
frontend/   React + Tailwind + React Flow UI
```

## Setup

### 1. Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux
pip install -r requirements.txt
cp .env.example .env          # already created for you -- just fill in the values below
```

Fill in `backend/.env`:

| Variable | Required | Notes |
|---|---|---|
| `GOOGLE_API_KEY` | yes | Gemini API key from Google AI Studio |
| `GEMINI_MODEL` | yes | e.g. `gemini-2.0-flash` (cheap/fast, good for iterating) or `gemini-1.5-pro` (higher quality, more expensive) -- see the trade-off note below |
| `TAVILY_API_KEY` | yes | Used by the Market Research Agent for live web search |
| `LANGCHAIN_API_KEY` | optional | LangSmith tracing key. Tracing is force-disabled if this is empty, so it's safe to leave blank |
| `LANGCHAIN_PROJECT` | optional | LangSmith project name, defaults to `ai-product-manager` |
| `NO_DB` | optional | `true` runs with in-memory state only (no SQLite persistence/checkpointing) -- useful for a quick local demo |
| `SQLITE_PATH` | optional | defaults to `./data/app.db` |
| `FLASK_PORT` | optional | defaults to `5000` |

**Gemini model trade-off:** `gemini-2.0-flash` is significantly cheaper and faster and is
plenty capable for the structured-extraction-style work every agent here does (requirement
extraction, scoring, classification) -- it's the better default while iterating on the
graph itself. `gemini-1.5-pro` is worth switching to for a final polished demo run if you
want noticeably richer PRD prose and market research synthesis. Nothing in the code
assumes one or the other; it's purely `GEMINI_MODEL` in `.env`.

Run the backend:

```bash
python run.py             # persists to SQLite, survives a restart mid-approval
python run.py --no-db     # in-memory only
```

Health check: `GET http://localhost:5000/api/health`

Run the mocked-LLM graph tests (no API keys needed -- verifies the fan-out/fan-in, HITL
interrupt, and revision router shape in isolation):

```bash
pytest tests/test_graph_mock.py -v
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Opens on `http://localhost:5173` and proxies `/api/*` to `http://127.0.0.1:5000` (see
`vite.config.js` -- override with `BACKEND_URL` if your Flask port differs).

## Using it

1. Open the frontend, enter a raw product idea, submit.
2. Watch the React Flow diagram light up node-by-node in real time (SSE) as each agent
   runs, including the two parallel fan-out pairs firing together.
3. When the graph reaches **Human Approval**, review the generated PRD tabs (PRD /
   Features / Stories / Sprints / Risks / Roadmap) and either:
   - **Approve** -- the run completes.
   - **Reject with feedback** -- the Feedback Analyzer classifies which stage your
     feedback affects and the graph re-runs *only* that stage and everything downstream
     of it. If it can't confidently classify your feedback, it asks you to pick a stage
     directly instead of guessing.
4. Check **History** for every past run, its status, and its full PRD/artifacts, backed
   by SQLite (or in-memory in `--no-db` mode).

## REST API

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/runs` | `{idea}` -> starts a new run, returns `{run_id}` |
| GET | `/api/runs` | list run history |
| GET | `/api/runs/<id>` | run status + latest state snapshot |
| GET | `/api/runs/<id>/stream` | SSE feed of `node_started`/`node_completed`/`interrupt`/`done` events |
| POST | `/api/runs/<id>/resume` | resumes a paused run; body shape depends on which interrupt is pending (`{"decision": "approved"\|"rejected", "feedback": "..."}` for the approval gate, `{"category": "requirements"\|"features"\|"roadmap"}` for the clarify gate) |
| GET | `/api/runs/<id>/prd` | the final PRD markdown for a run |

## Tests

```bash
cd backend
pytest tests/ -v
```
