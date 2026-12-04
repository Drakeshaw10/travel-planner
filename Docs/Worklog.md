# Worklog

A running record of every piece of work done on the Moody Trip Planner, newest entry last. Each entry says what changed, why, how it was verified, and what is left open, in enough detail that someone new can pick up where it stopped.

Companion docs: [Architecture.md](Architecture.md), [HLD.md](HLD.md), [LLD.md](LLD.md).

## How to add an entry

- One entry per working session or phase step, headed `## YYYY-MM-DD: <short title>`.
- Use these sub-headings, and write "None" rather than dropping one:
  - **Goal**: what the session set out to do.
  - **Changes**: every file added, changed or deleted, with what changed inside it.
  - **Decisions**: choices made and why, especially where they differ from the design docs.
  - **Verification**: the commands run and their real results, failures included.
  - **Issues found**: bugs, doc gaps or risks found, each with a status (open, fixed, wontfix).
  - **Next steps**: what the next session should do first.
- Update the **Current status** and **Open issues** sections below whenever an entry changes them.
- Never put secret values in this file; name the key only.

## Current status

_Last updated: 2026-12-04_

| Item | State |
| --- | --- |
| Phase | Phase 4 (destination shortlist): **Phase 4 done** (Steps 1–7, 2026-10-22): shortlist with reasons, prices and Pick, checked with the real model, Neon and a browser. Phases 0–3 done |
| Branches | Work happens on `dev`; `main` deploys to Streamlit Cloud on push. `main` = `dev` = `2d0b1a7` (merged and pushed 2026-12-04; first deploy of Phases 1–4) |
| Last commit | `77e69fb` "Loader --secret option for other Neon branches; worklog status and frontend plan" on `dev` (2026-12-04), pushed with all of Phase 4 |
| Uncommitted | This file |
| Python | 3.12.15 in `.venv` (managed by uv); `requires-python >= 3.12` |
| Dev packages | pytest 9.1.1, httpx, truststore (`[dependency-groups] dev`) |
| Key packages | langgraph 1.2.14, langgraph-checkpoint 4.2.0, langgraph-checkpoint-postgres 3.1.2, langchain-core 1.6.6, langchain-openai 1.6.7, streamlit 1.65.0, psycopg 3.3.6, psycopg-pool 3.3.3 |
| Tests | 240 pass + 5 skipped with `uv run pytest -q` (offline). The skipped ones need `RUN_INTEGRATION=1` (real Neon + model); all pass with it (2026-10-22) |
| LLM | Gemini through its OpenAI-compatible endpoint. **Paid API key since 2026-10-21**; dev still uses `gemini-3.5-flash-lite` only |
| Database | Neon, pooled endpoint. Branches: **`production`** (renamed from `main`; the deployed app's) and **`dev`** (recreated 2026-12-04 after Neon auto-deleted the old one). Both have `destinations` (40) and `origins` (20) as of 2026-12-04; checkpoint tables are created on each app's first run. Local keys: `DATABASE_URL` = `dev`, `DATABASE_URL_MAIN` = `production` (different endpoints, checked) |
| Secrets present locally | `LLM_API_KEY`, `LLM_MODEL`, `LLM_BASE_URL`, `SERPAPI_KEY`, `OPENTRIPMAP_KEY`, `GEOAPIFY_KEY`, `DATABASE_URL`, `DATABASE_URL_MAIN` in `.streamlit/secrets.toml` (gitignored) |

### Phase map

The design docs name phases but don't list them all. This table is what can be read from them; rows marked "not defined" need filling in when the plan is decided.

| Phase | Scope (from the docs) | Status |
| --- | --- | --- |
| 0 | Project skeleton: uv project, Streamlit hello page | Done, committed `cd39644` |
| 1 | `planner/llm.py` on the HF router with the LLD limits; `app.py` streaming chat sending the last 20 messages; error message and retype on failure; secrets `HF_TOKEN`, `LLM_BASE_URL`, `LLM_MODEL` | Done and committed 2026-10-07 |
| 2 | LangGraph engine (`graph/state.py`, `graph/build.py`, `nodes/chat.py`, `nodes/orchestrator.py`), `planner/db.py` checkpointer on Neon, trip id in URL, Retry button, AppTest | Done, committed and pushed on `dev` 2026-10-07. Walkthrough: [Phase2-Guide.md](Phase2-Guide.md) |
| 3 | Profiler and constraints agents, `planner/models.py` (`Preferences`, `TripInputs`); named Phase 3 by the user. Written by Claude at the user's request (Step 1 onward) | Done, committed `81ddea4` (plus `45c8aed`, `6be68ab`) |
| 4 | Destination shortlist: reference data, Neon tables, scoring, pricing, scorer/feasibility/shortlist/pick nodes (plan: 2026-10-09 entry) | Done 2026-10-22, all 7 steps committed (`98395b9` … `4fb7800`); merged to `main` and deployed 2026-12-04 |
| 5 | Planning (logistics, experience, budget, writer); not yet written up in the docs. Chosen on 2026-12-04 to come before the frontend move | Next |
| 6 | Live tools: SerpApi flights and hotels, OpenTripMap and Geoapify places | Not started |
| Frontend move | Replace Streamlit with a FastAPI API (Claude) plus a React + Vite + TypeScript frontend (the user). Decided 2026-12-04, after Phase 5; hosting not chosen yet | Planned |

### Open issues

| # | Issue | Status |
| --- | --- | --- |
| 1 | `pytest` is not a project dependency, so a bare `pytest` runs the global Python 3.11 install and the AppTest times out | Fixed 2026-10-07 |
| 2 | Doc cross-links use lowercase names (`hld.md`, `lld.md`, `architecture.md`) but the files are `HLD.md`, `LLD.md`, `Architecture.md`; links break on GitHub | Fixed 2026-10-08 (all links checked) |
| 3 | `architecture.png` is linked from Architecture.md and HLD.md but does not exist | Fixed 2026-10-07: the user added `Docs/architecture.png` (name matches both links) |
| 4 | LLD.md says Phases 0 to 2 match it and marks Phase 2 files as existing; only Phase 1 code exists | Mostly resolved by Phase 2 (all files marked "(Phase 2)" now exist). Remaining gaps: the layout roots at `travel-planner/` and lists a `ui/` package that doesn't exist yet (rendering is still in `app.py`); there is no `ui/debug.py` sidebar inspector |
| 5 | `planner/llm.py` lacks `timeout=60`, `max_retries=2`, `stream_usage=True` from the LLD limits table | Fixed 2026-10-07; writing the token counts to `usage` waits for the Phase 2 database |
| 10 | Gemini free tier allows only 20 requests/day per project per model (`gemini-3.5-flash`); about 10 user turns/day at 2 calls per turn. Too little for a public demo (2026-10-08) | Resolved 2026-10-21: the user moved to a paid Gemini key |
| 9 | Gemini API key printed into the chat by a careless `grep` (2026-10-08) | Fixed 2026-10-21: the user replaced the key (now a paid key) |
| 8 | Norton 360 quarantined `llama-server.exe` and `scripts/start_llm.ps1` (2026-10-08). The local dev model can't run until the user restores and excludes the exe; the launcher is to be rewritten as `start_llm.cmd` without reading secrets | No longer applies: the local model was dropped and its files deleted 2026-10-08 |
| 7 | Hugging Face Inference Providers credits are used up: every model call returns `402 You have no remaining credits` (first seen 2026-10-08). Blocks the live app, the integration test and live checks | Resolved 2026-10-08 by switching to Gemini (`gemini-3.5-flash`); HF lines removed from dev secrets |
| 11 | Generated destination data: moods too broad, heritage undercounted, some best months and settings odd (see the 2026-10-21 entries) | Problems 1–4 fixed 2026-10-21 (second entry). Still open: odd settings (Alappuzha beach and forest, Puducherry forest, Rishikesh not hills), a few stations (Manali, McLeod Ganj, Gokarna, Alibaug), 2016-era railway data |
| 12 | Local `DATABASE_URL` is rejected by Neon: `password authentication failed for user 'neondb_owner'` (2026-10-21). Blocks Step 2's load and every integration test | Fixed 2026-10-22: the user pasted the new connection string |
| 13 | `planner/db.py` sets `prepare_threshold: 0` with the comment "0 turns them off"; in psycopg 3, `0` prepares every query and `None` disables preparation. It works today because Neon's PgBouncer supports prepared statements | Open, low priority |
| 6 | `uv` cannot reach PyPI without `--system-certs` (TLS `UnknownIssuer`), and `git push` fails with "unable to get local issuer certificate" unless run as `git -c http.sslBackend=schannel push`. Permanent git fix: `git config --global http.sslBackend schannel` | Open (environment) |

---

## 2026-10-06: Phase 0, project skeleton

_Reconstructed on 2026-10-07 from commit `cd39644`; not recorded at the time._

**Goal**
Set up a uv-managed Python project that deploys to Streamlit Community Cloud.

**Changes** (commit `cd39644`, author Drakeshaw10)
- `.gitignore`: ignores `.venv/`, `__pycache__/`, `.pytest_cache/`, `.streamlit/secrets.toml`.
- `pyproject.toml`: project `travelplanner` 0.1.0, `requires-python >= 3.12`; dependencies `langchain-openai>=1.6.7`, `langgraph>=1.2.14`, `langgraph-checkpoint-postgres>=3.1.2`, `psycopg[binary,pool]>=3.3.6`, `streamlit>=1.65.0`.
- `uv.lock`: lock file for the above (2231 lines).
- `requirements.txt`: 241-line pinned export, for Streamlit Community Cloud.
- `app.py`: 4 lines; title "Moody Trip Planner" and the text "Setup works".

**Decisions**
- uv for dependency management, with `requirements.txt` exported alongside for Streamlit Cloud.

**Verification**
Not recorded.

**Issues found**
None recorded.

**Next steps**
Phase 1: connect the LLM and build a streaming chat page.

---

## Before 2026-10-07: Phase 1, streaming chat page

_Reconstructed on 2026-10-07 from the uncommitted working tree; not recorded at the time._

**Goal**
A working chat page that streams replies from GPT-OSS-120B through the Hugging Face router, before any LangGraph or database work.

**Changes** (all uncommitted)
- `planner/__init__.py`: new, empty package marker.
- `planner/llm.py`: new. `get_llm()` wrapped in `@st.cache_resource` so one `ChatOpenAI` is built per server process. Reads `LLM_BASE_URL`, `HF_TOKEN`, `LLM_MODEL` from `st.secrets`; `temperature=0.7`, `streaming=True`.
- `app.py`: replaced the hello page with a chat page.
  - `SYSTEM_PROMPT`: a warm travel companion for people in India who ask one short question at a time about mood and preferences and do not suggest destinations yet.
  - `GREETING`: "Hi! Let's find you a trip without you having to pick a place first. To start: right now, would you rather hear waves or birdsong?"
  - Page config: title "Moody Trip Planner", icon 🧭, caption "Not sure where to go? Let's figure it out together."
  - History lives in `st.session_state.messages` (LangChain `AIMessage` / `HumanMessage`), seeded with the greeting.
  - Sidebar "New trip" button resets history and reruns.
  - On input: appends the `HumanMessage`, streams the reply with `st.write_stream` over `get_llm().stream([SystemMessage, *history])`, appends the `AIMessage`.
  - On any model error: removes the unanswered user message, shows "The model call failed: <error>", and stops, so the user can retype.
  - Calls `get_llm()` through the module (`from planner.llm import get_llm` at import) so the test can monkeypatch it.
- `tests/test_app.py`: new. `test_chat_round_trip` patches `planner.llm.get_llm` with `FakeListChatModel(responses=["Waves it is!"])`, runs `app.py` in `AppTest`, checks the greeting starts with "Hi!", sends "Waves, definitely", and checks there is no exception, the last bubble is "Waves it is!", and history holds 3 messages.
- `conftest.py`: new, empty. An empty root `conftest.py` makes pytest put the project root on `sys.path`, so `import planner` works from `tests/`.
- `Docs/Architecture.md`, `Docs/HLD.md`, `Docs/LLD.md`: design docs added (see the next entry for a summary).

**Decisions**
- State is held in `st.session_state` for now. This is a deliberate Phase 1 shortcut; Phase 2 moves it to the LangGraph checkpointer on Neon, per HLD "nothing is held in Streamlit memory".

**Verification**
See the 2026-10-07 entry: the test passes in the project venv.

**Issues found**
- `llm.py` does not yet set the LLD limits (`timeout=60`, `max_retries=2`, `stream_usage=True`). Logged as open issue 5.

**Next steps**
Commit Phase 1, then start Phase 2.

---

## 2026-10-07: Design doc review, test check, worklog started

**Goal**
Read the design docs to understand the system, check the current code against them, and start this worklog.

**Changes**
- `Docs/Worklog.md`: new (this file). Holds the entry rules, current status, phase map, open issues, and entries for Phase 0, Phase 1 and this session.
- No code changed.

**What the docs specify** (summary for quick reference)
- **System**: one Streamlit app on Community Cloud. Neon Postgres is the only state store (checkpoints, `destinations`, `origins`, `api_cache`, `usage`), with `dev` and `main` branches. Outside services: Hugging Face router (GPT-OSS-120B, OpenAI-compatible), SerpApi (flights, hotels), OpenTripMap and Geoapify (attractions), Open-Meteo (weather). Train and bus fares and entry fees come from CSVs in `planner/data/`.
- **Agent graph**: 13 LangGraph nodes: `greet`, `wait_for_user`, `profiler`, `constraints`, `chat`, `scorer`, `feasibility`, `shortlist`, `pick`, `logistics`, `experience`, `budget`, `writer`. `wait_for_user` and `pick` pause with `interrupt()`; the UI resumes with `Command(resume=...)` and the trip id as `thread_id`. `logistics` and `experience` run in parallel and join `budget` through two plain edges, not a list edge, so the budget retry loop does not stall.
- **Phases of a trip**: `discovery` (profiler, up to 6 turns or until `Preferences.is_complete()`), `constraints` (origin, dates, nights, travellers, budget, modes), `selection` (score, filter by cost floor, shortlist of 5, pick), `planning` (logistics, experience, budget loop of up to 3 rounds, then `ok` or `best_effort`), `done` (writer, then questions about the plan).
- **Scoring**: `0.35 S + 0.25 M + 0.20 I + 0.10 T + 0.10 C − 0.20 A`, plain Python in `scoring.py`, no LLM.
- **Cost floor**: `transport_min + nights × rooms × hotel_budget + (nights + 1) × travellers × daily_spend`, tables only, no API calls. `rooms = ceil(adults / 2)`; distance is straight-line × 1.3.
- **Prices**: every price is a `PricedItem` with `source`, `fetched_at`, `is_estimate`; totals are added in Python, never by the LLM.
- **Cache and quota**: `cached_fetch()` is the only code that knows the 72 h rule (6 h for weather) and the SerpApi limits (250 a month, 3 per trip). Stale data is never shown; tools fall back to estimates.
- **State**: plain JSON dicts in `TravelState`, rebuilt into Pydantic models with `model_validate()` on read, so a model change never breaks a saved trip.
- **Testing**: unit tests for scoring, pricing, budget and routing; tool tests against saved JSON fixtures; graph runs with `InMemorySaver` and `GenericFakeChatModel`; UI with `AppTest`; one manual end-to-end trip on Neon `dev` before each deploy.

**Decisions**
- Worklog lives at `Docs/Worklog.md`, next to the design docs and named in the same style.
- Phase 0 and Phase 1 entries were reconstructed from git and the working tree, and are labelled as such.
- Did not add `pytest` to the project or fix the doc links in this session; both are listed as open issues for the user to approve.

**Verification**
- `uv run pytest -q` → **1 failed**: `RuntimeError: AppTest script run timed out after 3(s)`. The traceback shows `...\Python311\Lib\site-packages\streamlit\...`, so this ran the global Python 3.11 pytest, not the project venv.
- `uv run which pytest` → `C:/Users/Aarush/AppData/Local/Programs/Python/Python311/Scripts/pytest`; `uv run python -c "import pytest"` → `ModuleNotFoundError`. Confirms pytest is not installed in `.venv`.
- `uv run --with pytest python -m pytest -q` → failed to download: `invalid peer certificate: UnknownIssuer` reaching pypi.org.
- `uv run --system-certs --with pytest python -m pytest -q` → **1 passed in 10.62 s** on Python 3.12.15.
- `git check-ignore -v .streamlit/secrets.toml` → matched by `.gitignore:4`; secrets are not tracked. Only key names were read, not values.

**Issues found**
1. pytest missing from the project (open issue 1). Fix: `uv add --dev pytest --system-certs`, then always run `uv run pytest`. Status: open.
2. Lowercase doc links (open issue 2). `Architecture.md` links `hld.md` and `lld.md`; `HLD.md` links `architecture.md` and `lld.md`; `LLD.md` links `hld.md` and `architecture.md`. Windows ignores case, GitHub does not. Fix: match the real file names. Status: open.
3. `architecture.png` missing (open issue 3). Fix: export the Mermaid system view to `Docs/architecture.png`, or remove the links. Status: open.
4. LLD status line is ahead of the code (open issue 4). LLD says "Phases 0 to 2 already match it" and its module layout marks `db.py`, `graph/state.py`, `graph/build.py`, `nodes/chat.py`, `nodes/orchestrator.py` as existing; none exist yet. The layout also roots at `travel-planner/` and lists a `ui/` package, while the repo is `travelPlanner/` with no `ui/` yet. Status: open; fix as Phase 2 lands.
5. `llm.py` missing LLD limits (open issue 5). Status: open; natural to fix in Phase 2 alongside token logging to `usage`.
6. uv needs `--system-certs` on this machine (open issue 6), probably antivirus or proxy TLS inspection. Setting `UV_SYSTEM_CERTS=true` in the user environment avoids passing the flag each time. Status: open, environment only.

Design notes to keep in mind when building (not bugs yet):
- `route()` sends `selection` and `planning` phases to `chat`. That is fine as long as the user can only type while the graph waits at `wait_for_user`, but a message typed while `pick` is waiting resumes `pick`, not `wait_for_user`. The UI should hide the chat input, or treat text as "none of these", while the shortlist is showing.
- `budget` calls `daily_spend_items(trip, state["selected"])` with a destination id; the function will need to look up the destination row itself.
- `pyproject.toml` has no HTTP client (`httpx` or `requests`) or explicit `pydantic` yet; the tools layer in Phase 6 will need one.

**Next steps**
1. Approve and apply the fixes for open issues 1 to 3.
2. Commit Phase 1 (`app.py`, `planner/`, `tests/`, `conftest.py`, `Docs/`).
3. Start Phase 2: `planner/graph/state.py`, `nodes/chat.py` (`greet`, `wait_for_user`, `chat`), `nodes/orchestrator.py`, `graph/build.py`, `planner/db.py` with `PostgresSaver` on the Neon `dev` branch, trip id in `?trip=`, Retry button, and AppTest coverage.

---

## 2026-10-07: Phase 1 completed

**Goal**
Finish Phase 1 before starting Phase 2: bring `planner/llm.py` and `app.py` in line with the LLD.md limits, make the test suite run in the project's own environment, cover the error path, and check the app against the real model.

**Changes**
- `pyproject.toml`: new `[dependency-groups]` table with `dev = ["pytest>=9.1.1"]`, added by `uv add --system-certs --dev pytest`. Runtime dependencies unchanged.
- `uv.lock`: +60 lines for pytest 9.1.1 and its dependencies (iniconfig, pluggy, pygments, and others).
- `requirements.txt`: unchanged. pytest is a dev-only dependency, and Streamlit Cloud doesn't need it.
- `planner/llm.py`:
  - New constant `MAX_HISTORY = 20`, the "last 20 messages sent" limit from LLD.md.
  - `ChatOpenAI` now also sets `timeout=60`, `max_retries=2` and `stream_usage=True`. Existing settings are unchanged: `base_url`, `api_key`, `model` from `st.secrets`, `temperature=0.7`, `streaming=True`.
- `app.py`:
  - Imports `MAX_HISTORY` along with `get_llm`.
  - The model now gets `[SystemMessage(SYSTEM_PROMPT), *messages[-MAX_HISTORY:]]` instead of the whole history. The full history still stays in `st.session_state.messages` and is all shown on screen.
- `tests/test_app.py`, rewritten from 1 test to 4:
  - Shared `APP = "../app.py"` and `TIMEOUT = 30`, passed to `AppTest.from_file(..., default_timeout=TIMEOUT)`. The first script run imports LangChain, which can take longer than AppTest's 3 s default (the failure seen earlier).
  - `RecordingModel`: a `FakeListChatModel` that saves the messages from each `_stream` call. `FailingModel`: a `FakeListChatModel` whose `_stream` raises `TimeoutError`.
  - `test_chat_round_trip`: unchanged behaviour, now with the longer timeout.
  - `test_model_error_drops_message_and_allows_retry`: if the model fails, there is no exception, the error box shows "The model call failed", and only the greeting is left in history. Retyping the same message with a working model then gives 3 messages.
  - `test_only_recent_history_is_sent`: after 12 user turns (25 messages before the last call), the model gets the system message plus exactly 20 messages, and the last one is the newest user message.
  - `test_llm_client_settings`: patches `st.secrets` with dummy values, clears the `cache_resource` cache, and checks model name, base URL, `request_timeout == 60`, `max_retries == 2`, `streaming` and `stream_usage` are on, and that a second call returns the same cached object. It clears the cache again at the end so other tests are unaffected.

**Decisions**
- Kept `stream_usage=True` now, although nothing records the counts yet. The live check below shows the HF router accepts it and sends counts on the last chunk. Writing them to the `usage` table needs `DATABASE_URL` and the tables, which are Phase 2.
- Trimmed history only in what goes to the model, not in what is stored or shown. Phase 2 moves history into the LangGraph state anyway.
- Left the doc link fixes and `architecture.png` (open issues 2 and 3) and the LLD.md status line (open issue 4) for later, as asked: Phase 1 code first.
- Committed on 2026-10-07 at the user's request, on the `dev` branch (commit `21a074d`, "Phase 1: streaming chat page"). `main` and `origin/main` stay at `bf58edf`, so the deployed app is unchanged until `dev` is merged and pushed. (A first version of this note wrongly said `main`.) This worklog was updated in the same commit, so its own hash can't appear here; run `git log --oneline` to see it.

**Verification**
- `uv run pytest -q` → **4 passed in 5.55 s**. `uv run pytest` now uses pytest from `.venv` (Python 3.12.15), not the global 3.11 copy.
- Live call: `get_llm().stream([HumanMessage("Reply with exactly: ready")])` with the real secrets → reply `'ready'`, first token after 1.26 s, usage on the last chunk `{'input_tokens': 72, 'output_tokens': 34, 'total_tokens': 106, ..., 'output_token_details': {'reasoning': 23}}`. So the router accepts `stream_usage`, and GPT-OSS-120B uses reasoning tokens that count toward output.
- Server boot: `uv run streamlit run app.py --server.headless true --server.port 8599` → `/_stcore/health` returned `ok` after 2 s, no errors or tracebacks in the log. The server was stopped afterwards.
- Not checked: a chat typed by hand in a browser. The AppTest runs and the live call cover the same code path, but the user may want one manual look at `uv run streamlit run app.py`.

**Issues found**
- Reasoning tokens: GPT-OSS-120B spent 23 of 34 output tokens on reasoning for a one-word reply. Worth watching for cost and first-token delay once replies get longer. Status: note only.
- Open issue 1 fixed; open issue 5 fixed except for logging, which waits for Phase 2.

**Next steps**
1. ~~Commit Phase 1~~ Done.
2. Fix open issues 2 to 4 (doc links, missing PNG, LLD.md status line).
3. Start Phase 2 (see the previous entry's next steps).

---

## 2026-10-07: Branch fix recorded, dev pushed

**Goal**
Correct the worklog's branch record, then commit and push `dev`.

**Changes**
- `Docs/Worklog.md`: the Phase 1 entry now says the commit is on `dev`, not `main`, and a Branches row was added to the status table. Committed on `dev` as `94b3e22` "Worklog: record that Phase 1 was committed on dev".
- After the push, this file was updated again: this entry, the Branches row (now pushed) and open issue 6 (git TLS). These edits are **not committed** yet and go in with the next commit on `dev`.

**Decisions**
- Pushed `dev` only. `main` was not merged or pushed, so the deployed app is unchanged.
- To get past the certificate error, used `-c http.sslBackend=schannel` for this one push, so git checks certificates against the Windows store. Did not turn off SSL verification, and did not change global git config.

**Verification**
- `git push origin dev` → `fatal: unable to access 'https://github.com/Drakeshaw10/travel-planner/': SSL certificate problem: unable to get local issuer certificate`.
- `git -c http.sslBackend=schannel push origin dev` → `bf58edf..94b3e22  dev -> dev`. `git status -sb` → `## dev...origin/dev`, in sync.
- Branches afterwards: `dev` = `origin/dev` = `94b3e22`; `main` = `origin/main` = `bf58edf`.

**Issues found**
- git has the same TLS certificate problem as uv (open issue 6, updated). Status: open, environment only.

**Next steps**
1. Optionally run `git config --global http.sslBackend schannel` so plain `git push` works.
2. Fix open issues 2 to 4 (doc links, missing PNG, LLD.md status line), or start Phase 2.

---

## 2026-10-07: Phase 2, durable chat loop on LangGraph and Neon

**Goal**
Replace Phase 1's in-memory chat with the LangGraph engine from LLD.md, with state checkpointed to Neon after every step. Wanted: a trip id in the URL that reopens the conversation, a Retry button that resumes a failed run from its checkpoint, and tests at every layer. The user asked for code they can learn from, so every file explains *why* it is written that way, and there is a walkthrough doc.

**Changes**
- `planner/graph/__init__.py`, `planner/graph/nodes/__init__.py`: new package markers, each with a one-line docstring.
- `planner/graph/state.py` (new): `TravelState` exactly as in LLD.md. `messages` uses the `add_messages` reducer; every other key is `NotRequired`, and the keys for later phases are declared now. Type alias `Phase`. The docstring explains why state is plain JSON and not Pydantic objects.
- `planner/graph/nodes/orchestrator.py` (new): `route(state)` as in LLD.md: `discovery` → `profiler`, `constraints` → `constraints`, anything else → `chat`, and no phase counts as `discovery`. Uses `match`. The other routers from LLD.md (`after_constraints`, `after_feasibility`, `after_budget`) are not added until their nodes exist.
- `planner/graph/nodes/chat.py` (new):
  - `GREETING` and `SYSTEM_PROMPT` moved here from `app.py`, text unchanged.
  - `greet`: returns the greeting and `phase="discovery"`; no LLM call.
  - `wait_for_user`: `interrupt("waiting_for_user")`; checks that the resume value is a non-empty `str` (raises `ValueError` otherwise); strips it; appends a `HumanMessage`; increments `user_turns`. The docstring explains how `interrupt` re-runs the node.
  - `make_chat(llm)`: a factory returning the `chat` node, which calls `llm.invoke([SystemMessage, *messages[-MAX_HISTORY:]])` and returns the reply.
- `planner/graph/build.py` (new):
  - `STREAMING_NODES = {"chat", "writer"}`.
  - `ROUTE_MAP` maps `route()`'s `profiler` and `constraints` answers to `chat` until those nodes exist.
  - `build_graph(llm, checkpointer)`: nodes `greet`, `wait_for_user`, `chat`; edges START → greet → wait_for_user, conditional `route` with `ROUTE_MAP`, chat → wait_for_user; `compile(checkpointer=...)`.
- `planner/db.py` (new):
  - `get_pool()` (`@st.cache_resource`): `ConnectionPool(DATABASE_URL, min_size=1, max_size=5, kwargs={autocommit: True, row_factory: dict_row, prepare_threshold: 0}, check=ConnectionPool.check_connection, max_lifetime=1800, open=True)`.
  - `get_checkpointer()` (`@st.cache_resource`): `PostgresSaver(pool)` plus `setup()`.
  - Comments tie each setting to the problem it solves; `prepare_threshold=0` is there because the URL is Neon's PgBouncer pooled endpoint.
- `app.py` (rewritten):
  - History is no longer kept in `st.session_state`.
  - `get_graph()` (`@st.cache_resource`) builds the graph from `get_llm()` and `get_checkpointer()`.
  - `current_trip_id()` reads `?trip=`, accepts only a valid UUID, and otherwise makes a new `uuid4` and writes it to the URL. `config = {"configurable": {"thread_id": trip_id}}`.
  - A new trip runs `graph.invoke({"messages": []})` to reach the first interrupt. History is drawn from `graph.get_state(config).values["messages"]`.
  - If `snapshot.interrupts` is set: show the chat input; on submit, `run_turn(Command(resume=prompt))`.
  - If `snapshot.next` is set with no interrupt (a failed run): show the error and a Retry button, which runs `run_turn(None)` and then reruns.
  - `stream_reply()` passes on only `AIMessageChunk` string tokens from `STREAMING_NODES`.
  - On failure, `run_turn()` logs with `logger.exception`, stores a friendly message in `st.session_state.last_error`, and reruns.
  - If the database can't be reached on load: friendly `st.error` and `st.stop()`; the raw exception is logged, not shown.
  - Sidebar: "New trip" writes a new UUID to the URL and reruns; a caption says to bookmark the page.
- `tests/fakes.py` (new): `FlakyModel` (fails its first `fail_times` calls in both `_call` and `_stream`, then answers) and `RecordingModel` (moved from `test_app.py`, now also records `_call`).
- `tests/test_orchestrator.py` (new): 6 parametrized `route` cases.
- `tests/test_graph.py` (new), 9 tests using `build_graph` + `InMemorySaver`:
  - new trip greets and waits;
  - resuming adds the stripped user message, the reply and `user_turns=1`;
  - an empty resume raises;
  - message streaming comes only from `chat` (and `wait_for_user`, which the UI filters out);
  - a failed node leaves `next=("chat",)` with no interrupt and the user message kept, and `invoke(None)` recovers;
  - state survives a new graph instance on the same saver;
  - threads are isolated;
  - the model gets the system message plus 20 messages;
  - `ROUTE_MAP` only points at existing nodes.
- `tests/test_app.py` (rewritten), 8 AppTests:
  - An autouse fixture clears `st.cache_resource` and swaps `get_checkpointer` for an `InMemorySaver`.
  - Tests: new trip gets a UUID in the URL and the greeting; chat round trip; reopening the link in a new session restores history; an invalid trip id is replaced; a model error shows Retry, hides the chat input and recovers on click; New trip switches the id and resets the chat; database down shows the friendly message without internals; LLM client settings.
- `tests/test_integration.py` (new): skipped unless `RUN_INTEGRATION=1`. Uses the real `get_checkpointer()` and `get_llm()`: starts a trip, sends one message, reads it back through a fresh graph, then `delete_thread()` in a `finally` block and checks the trip is gone.
- `Docs/Phase2-Guide.md` (new): learning walkthrough with a sequence diagram of one message, a "why" section per file, a table of pool settings, the testing strategy, commands, and what is left for later.
- `Docs/architecture.png`: added by the user (not by Claude); now part of this change set.
- No dependency changes. `requirements.txt` already had everything Phase 2 needs.

**Decisions**
- **`ROUTE_MAP` instead of a cut-down `route()`:** `route()` matches LLD.md now, and later phases change one map entry per agent. A test stops the map from pointing at a missing node.
- **Model injected via `make_chat(llm)`:** the graph package never reads secrets, which keeps LLD.md's rule that only `llm.py`, `db.py` and `cache.py` touch them.
- **`get_graph()` lives in `app.py`, not `build.py`:** caching is a Streamlit concern, and `build.py` stays free of Streamlit, so tests can import it directly.
- **Retry is driven by checkpoint state, not session state:** `snapshot.next` without `snapshot.interrupts` means a failed run. Retry therefore works after a refresh or from another device, not just in the tab that saw the error.
- **Friendly errors, full logs:** Phase 1 showed raw exception text to the user; Phase 2 logs it and shows a short message.
- **No `ui/` package yet:** LLD.md's `ui/chat.py` split was postponed while `app.py` is about 150 lines; the guide says when to split.
- **Tests kept offline by default:** the integration test is opt-in so `uv run pytest` needs no secrets, network or tokens.
- **Phase numbering:** comments say "later phase", not "Phase 3", because the docs don't define Phase 3 (an earlier draft said "Phase 3" and was corrected).

**Verification**
- Before writing code, checked the installed APIs: `StateSnapshot` fields include `interrupts`; `PostgresSaver(conn, pipe=None, serde=None)`; `ConnectionPool` accepts `check`, `max_lifetime`, `open`; `add_conditional_edges(source, path, path_map)`.
- Checked the shape of `DATABASE_URL` without printing it: scheme `postgresql`, Neon host with `-pooler`, query keys `channel_binding` and `sslmode`, database name set.
- First `uv run pytest -q` → 3 failed, 20 passed. Cause: in AppTest, `at.query_params["trip"]` is a plain `str` (checked: `<class 'dict'>`, value `'d52426f6-…'`), so the tests' `[0]` took one character. Fixed the tests; the app was fine.
- `uv run pytest -q` → **23 passed, 1 skipped in 5.3 s**.
- `RUN_INTEGRATION=1 uv run pytest tests/test_integration.py -v` → **1 passed in 29.4 s** against real Neon and the HF model. This was also the first `setup()` run, which created LangGraph's checkpoint tables on the Neon database in `DATABASE_URL`.
- Whole app against real services (`AppTest` on `app.py` with nothing patched):
  - first load 16.3 s (imports, pool open, `setup()`, Neon waking), greeting shown, no exception;
  - one turn ("Birdsong, and I hate crowds") 6.8 s, no errors, reply "Got it! Do you prefer a peaceful hike in nature or a relaxing stay at a quiet lodge?";
  - reopening the same trip id in a new session showed 3 messages;
  - the trip was then deleted with `delete_thread()`.
- Not checked: clicking through in a real browser.
- A first attempt to write this worklog entry failed on shell quoting before changing anything (checked with `git diff --stat`); it was redone from a script file.

**Issues found**
- First-load latency: 16 s on a cold start. Most of it is one-off per process (imports, pool, `setup()`), plus Neon's wake-up. Later page loads in the same process reuse the cached pool and graph. Status: note; recheck on Streamlit Cloud.
- It wasn't checked which Neon branch (`dev` or `main`) the local `DATABASE_URL` uses. HLD.md says to use `dev` locally. Status: open, for the user to confirm in the Neon console.
- Token counts are returned but not yet stored in `usage`. Status: deferred to the phase that adds `cache.py` and the tables from LLD.md.
- Open issue 3 fixed (PNG added); open issue 4 mostly resolved (see the table).

**Next steps**
1. Read `Docs/Phase2-Guide.md` and try the app: `uv run streamlit run app.py`, send a message, copy the URL into a new tab, and check the chat comes back.
2. Confirm the local `DATABASE_URL` points at the Neon `dev` branch.
3. ~~Commit Phase 2 on `dev` and push~~ Done. The commit includes this worklog, so its own hash isn't here; see `git log`. The earlier uncommitted worklog edits (the push entry) went into the same commit.
4. Fix open issue 2 (lowercase doc links).
5. Next phase: `planner/models.py` (`Preferences`, `TripInputs`), then the `profiler` and `constraints` nodes, switching their `ROUTE_MAP` entries and adding `after_constraints`.

---

## 2026-10-07: Phase 3 planned; the user now writes the code

**Goal**
Plan the next phase, which adds the `profiler` and `constraints` agents, and switch to the working style the user asked for.

**Working style from now on**
The user writes all implementation code. Claude splits the work into steps, explains the concepts and reasons, reviews the user's code, runs tests, and keeps this worklog. Phases 0 to 2 were written by Claude; from Phase 3 on, each entry says who wrote what.

**Phase 3 scope** (from LLD.md: "Graph nodes", "Routing rules", "Discovery scoring", "Config, errors, limits")
"Phase 3" is the user's name for this phase; the docs don't number it.

| Step | What the user writes | Done when |
| --- | --- | --- |
| 1 | `planner/models.py`: `Preferences` and `TripInputs`, the fixed tag vocabulary, and a merge rule for new answers | Models validate good input, reject bad input, and merging keeps old values |
| 2 | A spike script: does `with_structured_output(Preferences)` work with GPT-OSS-120B on the HF router, and with which `method`? | A recorded answer in this worklog |
| 3 | `planner/graph/nodes/profiler.py`: `make_profiler(llm)` | Preferences merged; `phase="constraints"` once complete or after 6 turns; a parse failure is retried once, then old values are kept |
| 4 | `planner/graph/nodes/constraints.py`: `make_constraints(llm)` | Trip details merged; `phase="selection"` once `missing()` is empty; relative dates work (today's date goes in the prompt) |
| 5 | `orchestrator.py`: `after_constraints`; `build.py`: new nodes, edges and `ROUTE_MAP` entries | Routing tests pass; the graph runs end to end with fakes |
| 6 | `chat` node uses `phase` and `trip.missing()` to ask the right next question | Asks about preferences in discovery and the missing trip details in constraints |
| 7 | Tests for steps 1 to 6, the integration test, and a manual browser check | `uv run pytest` passes; one real conversation reaches `phase="selection"` |

`scorer` doesn't exist in this phase, so `after_constraints` returning `"scorer"` needs a temporary mapping, in the same way `ROUTE_MAP` handles agents not built yet.

**Changes**
- `Docs/Worklog.md`: this entry. No code changes.

**Verification**
None (planning only).

**Next steps**
The user starts Step 1, `planner/models.py`.

---

## 2026-10-07: Phase 3 Step 1, `planner/models.py` (written by Claude at the user's request)

**Goal**
Add the `Preferences` and `TripInputs` models that the profiler and constraints nodes will fill from chat.

**Who wrote it**
Claude guided first: the plan, then a beginner walkthrough with a toy `Pizza` model. The user had created an empty `planner/models.py`, said "how do I start I have no idea", and then "just write the code". So Claude wrote `planner/models.py` and `tests/test_models.py`, with the reasons explained in comments. Lesson for later steps: start the user from a partial file or an example, not a blank file plus several design questions.

**Changes**
- `planner/models.py` (new):
  - The tag vocabulary is defined once per kind as a `Literal` type: `Setting` (beach, hills, forest, desert, backwaters, heritage, city), `Mood` (calm, adventurous, romantic, social, spiritual), `Interest` (food, trekking, wildlife, temples, history, nightlife, water sports, photography, wellness), `Avoid` (crowds, long drives, heat, cold, rain), `Pace`, `Mode`. Tuples `SETTINGS`, `MOODS`, `INTERESTS`, `AVOIDS`, `MODES` are derived from them with `typing.get_args()`.
  - Base class `Extracted(BaseModel)`:
    - `VOCAB: ClassVar[dict]` maps each tag-list field to its vocabulary.
    - A `field_validator("*", mode="before")` cleans tag lists: lower-case, trim, de-duplicate, turn a single string into a list and `None` into `[]`, and **drop** unknown tags rather than reject them.
    - `merged(new)` returns a copy where every value `new` actually provides (not `None`, not `[]`) replaces the old one; lists are replaced, not added to.
  - `Preferences(Extracted)`: `settings`, `moods`, `interests`, `avoid`, `pace`; `is_complete()` as in LLD.md (`avoid` optional).
  - `TripInputs(Extracted)`: fields and limits as in LLD.md, `missing()` as in LLD.md, plus a `travellers` property.
- `tests/test_models.py` (new), 26 tests:
  - completeness;
  - unknown tags dropped; tags normalised and de-duplicated; a single string and `None` handled;
  - an invalid `pace` rejected;
  - `missing()` order;
  - 7 limit violations;
  - an unknown mode dropped;
  - `travellers`;
  - the JSON round trip keeps `date`;
  - merge: keeps old values, replaces given values, replaces lists, ignores empty lists, keeps an explicit 0, leaves the original unchanged.

**Decisions** (and where they differ from LLD.md)
- **Unknown tags are dropped, not rejected:** with a strict `Literal`, one invented tag would fail the whole LLM answer and lose its good values. The JSON schema still lists the allowed values as `enum`, so the model is guided toward them.
- **`children` is `int | None = None`, not `int = 0` as in LLD.md:** this keeps "not said" separate from "no children". Otherwise `merged()` couldn't keep an explicit 0. `travellers` treats `None` as 0. `missing()` still doesn't include `children`. **This differs from LLD.md.**
- **Lists are replaced on merge, not combined:** this lets a user take something back. In exchange, the profiler and constraints prompts must show the LLM the current values and ask for full updated lists (to remember in Steps 3 and 4).
- **No past-date validator on the model:** "today" makes it hard to test, so the constraints node will check it.
- **Tag spelling follows LLD.md's examples, including "long drives" with a space.** `destinations.csv` must use exactly these words.
- `Candidate` and `PricedItem` from LLD.md are not added yet; they belong to the scorer and tools phases.

**Verification**
- `uv run pytest -q` → **49 passed, 1 skipped in 6.43 s** (26 new, 23 existing).
- `Preferences.model_json_schema()`: `settings.items.enum` lists the 7 settings; `pace` is `anyOf[enum, null]`. `VOCAB` is not in the schema. `TripInputs` schema fields: origin_city, start_date, nights, adults, children, budget_inr, modes.
- A first draft used a private `_vocab` attribute, which Pydantic wraps as a private attribute (it needed `.default` to read). It was changed to `VOCAB: ClassVar` before any test ran.

**Issues found**
- LLD.md's `children: int = 0` now differs from the code. Status: open; update LLD.md along with the other doc fixes (open issues 2 and 4).

**Next steps**
- Step 2: check that `get_llm().with_structured_output(Preferences)` works with GPT-OSS-120B on the HF router, and which `method` to use (`json_schema` or `function_calling`).
- Ask the user whether they want to write Step 2 themselves (from a partial file) or have Claude write it.

---

## 2026-10-07: Phase 3 Step 2, structured output spike (written by Claude at the user's request)

**Goal**
Before building the profiler and constraints nodes, find out whether GPT-OSS-120B on the HF router can fill `Preferences` and `TripInputs` through LangChain's `with_structured_output`, and which `method` to use.

**Who wrote it**
Claude, after the user said "write step 2 as well".

**Changes**
- `scripts/spike_structured_output.py` (new). It reads `.streamlit/secrets.toml` directly with `tomllib`, because the script runs outside Streamlit, and uses `temperature=0`, `timeout=60`, `max_retries=1`. It runs 3 cases (2 `Preferences`, 1 `TripInputs`) with each method: `json_schema`, `function_calling`, `json_mode`. It uses `include_raw=True` so failures are reported instead of raised, checks each result against what the answer should contain, and prints the result, the timing and a summary. The system prompts follow the plan for the real nodes: the fixed vocabulary from `planner.models`, today's date for `TripInputs`, and "leave it null if not said".
- Run with `uv run python -m scripts.spike_structured_output`. The first attempt, `uv run python scripts/spike_structured_output.py`, failed with `ModuleNotFoundError: No module named 'planner'`: running a file directly puts `scripts/` on `sys.path`, not the project root. The docstring now explains this.

**Verification** (one live run, 2026-10-07, 9 model calls)

| Method | Preferences: sea/relax/food/slow/no crowds | Preferences: adventurous/trek/wildlife/packed | TripInputs: Pune, 2+1, 2026-11-20, 4 nights, 60k, train/bus | Correct |
| --- | --- | --- | --- | --- |
| `json_schema` | correct, 0.9 s | correct, 0.5 s | correct, 0.4 s (all 7 fields) | 3/3 |
| `function_calling` | correct, 0.5 s | correct, 0.6 s | correct, 0.5 s (all 7 fields) | 3/3 |
| `json_mode` | correct, 0.7 s | correct, but added unrequested `settings: hills, forest`, 0.6 s | wrong: only `nights`, `adults`, `budget_inr`; lost origin, date, children, modes, 0.5 s | 2/3 |

**Decisions**
- **Use `method="json_schema"`** (LangChain's default for `ChatOpenAI`) in the profiler and constraints nodes. It was correct and fast in every case, and it sends the schema to the API, including the tag `enum`s.
- **`function_calling` is the fallback** if the router or model ever stops accepting `json_schema`; it was equally good here.
- **Don't use `json_mode`:** the schema only appears in the prompt, and it dropped fields and invented tags.
- The script is kept in `scripts/` as a reusable check. It can be rerun after a model or router change.

**Issues found**
- Small sample: 3 cases, one run, temperature 0. The real nodes will run at the client's `temperature=0.7` unless they set their own, and messy multi-turn chats are harder than these one-liners. Status: note; the tests in Steps 3 and 4 and the integration run will show more.
- LLD.md's error table already plans for parse failures ("retry once with the parse error added, then keep old values"). Steps 3 and 4 still need that, even though nothing failed here.

**Next steps**
Step 3: `planner/graph/nodes/profiler.py` with `make_profiler(llm)`. It uses `llm.with_structured_output(Preferences, method="json_schema", include_raw=True)`, a prompt showing the current preferences and the vocabulary, `merged()`, the 6-turn cap, and one retry on a parse error.

---

## 2026-10-08: Phase 3 Step 3, profiler node (written by Claude at the user's request)

**Goal**
Add the profiler node: during discovery, turn the chat into structured `Preferences`, merge them into state, and decide when discovery is over.

**Who wrote it**
Claude, after the user said "Write step 3 now".

**Changes**
- `planner/graph/nodes/profiler.py` (new):
  - Constants `RECENT_MESSAGES = 10` and `MAX_DISCOVERY_TURNS = 6`, both from LLD.md.
  - `SYSTEM_PROMPT` lists the fixed vocabulary, shows the known preferences as JSON, and asks for the *full* updated preferences: keep known tags unless the user changed their mind, add indirect hints ("waves" → beach), and leave unknowns empty.
  - `build_prompt(current)`.
  - `extract(extractor, messages)`: one call; on a parse error, logs a warning and retries once with a `HumanMessage` naming the error; on a second failure, logs and returns `None`. API errors are not caught, so the node fails and the Phase 2 Retry button handles it.
  - `make_profiler(llm)` builds `llm.with_structured_output(Preferences, method="json_schema", include_raw=True)` once. The node validates the current preferences from state, sends the system prompt plus the last 10 messages, merges with `merged()` (or keeps the current values if extraction returned `None`), stores `model_dump(mode="json")`, and sets `phase="constraints"` when `is_complete()` is true or `user_turns >= 6`.
  - The node is **not wired into the graph yet**; that is Step 5.
- `tests/fakes.py`: added `StructuredFake`, a stand-in model whose `with_structured_output()` returns a `RunnableLambda` giving the same `{raw, parsed, parsing_error}` dict as LangChain's `include_raw=True`. Results are queued as model instances (parse succeeds) or strings (parse fails). It records `calls` and `options`.
- `tests/test_profiler.py` (new), 10 tests:
  - uses `json_schema` with `include_raw`;
  - a partial answer is saved and discovery continues;
  - merging with known preferences;
  - complete preferences → `constraints`;
  - the turn cap → `constraints`;
  - a parse error is retried once with the error text;
  - two parse errors keep the old preferences, with no third call;
  - the prompt contains the vocabulary and the current preferences;
  - only system plus 10 messages are sent;
  - an API error propagates (`pytest.raises`).

**Decisions**
- **The profiler doesn't speak to the user.** It only updates state; the `chat` node asks the next question (LLD.md graph: `profiler → chat`). Its LLM call isn't streamed to the UI because `profiler` isn't in `STREAMING_NODES`.
- **Current preferences go in the prompt**, as Step 1 required, because `merged()` replaces lists.
- **The extractor is built once per node**, not on every call.
- **Extraction temperature stays at the client's 0.7.** `with_structured_output` returns a chain, so it can't simply be given `temperature=0`. Step 2 showed `json_schema` works well; revisit if extraction proves unstable. Status: note.

**Verification**
- `uv run pytest -q` → **59 passed, 1 skipped in 16.4 s** (10 new). After changing the last test to `pytest.raises`: `tests/test_profiler.py` → 10 passed in 0.54 s.
- Live check (the real profiler with the real model, two scripted turns, including a change of mind) **could not run**: `openai.APIStatusError: Error code: 402 - {'error': 'You have no remaining credits. Purchase pre-paid credits to continue using Inference Providers. Alternatively, subscribe to PRO to get monthly included credits.'}`. Not retried.

**Issues found**
- **HF credits used up** (open issue 7). This also affects the deployed app on `main`: every chat reply will fail. Users would see "Something went wrong" and a Retry button that can't succeed until credits are added. Status: open, needs the user.
- Follow-up idea: a 402 (and 401) isn't something Retry can fix, so the UI could say "the planner is temporarily unavailable" instead of offering Retry. Status: open, not started.

**Next steps**
1. The user restores HF credits; then rerun the profiler live check and `RUN_INTEGRATION=1 uv run pytest tests/test_integration.py`.
2. Commit Steps 1 to 3 on `dev`.
3. Step 4: the constraints node.

---

## 2026-10-08: Local model option checked (DavidAU LFM2.5-2.6B GGUF)

**Goal**
The user asked whether `DavidAU/LFM2.5-2.6B-Qwen3.8-Turbo-Brilliance-Power-X12-NEO-MAX-GGUF` (file `LFM2.5-2.6B-Q3.8-TBrilliance-NEO-MAX-Q6_K.gguf`, downloaded with `huggingface-cli download ... --local-dir ./`) can replace the HF API (out of credits, open issue 7), and how that would differ.

**Findings**
- **The file is not on this machine.** There is no `.gguf` anywhere on `C:\`, which is the only drive (full recursive search, including hidden files). It's also not in `~/.cache/huggingface` or in the project. The download didn't complete or never ran.
- No local model runner is installed: no `ollama`, `llama-server` or `lms`. `huggingface-cli` and `hf` exist in the global Python 3.11.
- Hardware: Ryzen 7 5800H (8 cores / 16 threads), 15.9 GB RAM (2.5 GB free at the time), RTX 3050 Laptop with 4 GB VRAM, 33.2 GB free on C:.
- Model, from the HF API and model card:
  - base `LiquidAI/LFM2.5-2.6B`, GGUF architecture `lfm2`, licence Apache 2.0, context 131,072, Q6_K about 2 GB;
  - DavidAU's "Turbo-Brilliance" add-on (12 reasoning and 12 instruct modes) is a community modification;
  - the card says it is "a pure reasoning model that always thinks before it answers" and "is not recommended for agentic coding and knowledge-heavy tasks";
  - recommended temperature 0.1 (Liquid AI), ChatML template.

**Assessment given to the user**
- Works for **local development only**, through llama.cpp `llama-server` (OpenAI-compatible). Only `secrets.toml` (`LLM_BASE_URL`, `LLM_MODEL`, a dummy `HF_TOKEN`) would change, because `planner/llm.py` already uses `ChatOpenAI` with `base_url`.
- **Can't serve the deployed app:** Streamlit Community Cloud has no GPU and too little memory, and self-hosting would break the $0 hosting rule.
- Differences from the API:
  - much lower quality (2.6B vs 120B), most noticeable in the chat and writer prose;
  - `<think>` text leaks into replies unless llama-server parses reasoning;
  - with `json_schema` the output is forced to JSON from the first token, so the model can't reason first;
  - it is an unofficial variant (the official LiquidAI GGUF is suggested instead);
  - the Step 2 spike needs rerunning against it.
- Also suggested: the same `gpt-oss-120b` from a provider with a free tier (Groq was named as an example). Only secrets would change, the Step 2 results still hold, and it works when deployed. Its free limits were **not checked**.

**Changes**
- `.gitignore`: added `*.gguf` and `models/` under a comment, so a multi-GB model downloaded into the project can't be committed. Checked with `git check-ignore -v test.gguf` → `.gitignore:6:*.gguf`.

**Next steps**
The user chooses between a local model (Claude guides the llama.cpp install and download, then reruns the spike) and a free-tier hosted API (pick a provider, update secrets). Steps 1 to 3 are still uncommitted.

---

## 2026-10-08: Decision: local model for dev, free-tier hosted model for production

**Decision (by the user)**
- **Development:** a local model served by llama.cpp's `llama-server` on this laptop.
- **Production** (`main`, Streamlit Cloud): a free-tier hosted OpenAI-compatible API, set up when the app goes live. The provider is not chosen yet; `gpt-oss-120b` on Groq was suggested, but its limits are not checked.
- No code change is needed to switch: `planner/llm.py` reads `LLM_BASE_URL`, `LLM_MODEL` and `HF_TOKEN` from secrets. The local `.streamlit/secrets.toml` points at llama-server, and Streamlit Cloud's secrets point at the hosted API.

**Facts gathered for the setup** (2026-10-08)
- GPU: RTX 3050 Laptop, 4096 MiB, driver **546.30, CUDA 12.3**.
- llama.cpp latest release `b11491` (2026-10-08). Its Windows x64 builds: `cpu`, `cuda-12.4`, `cuda-13.4`, `vulkan`, `sycl`, `openvino`, `rocm`. **The CUDA builds need a driver for CUDA ≥ 12.4, and this one supports 12.3, so the Vulkan build (`llama-b11491-bin-win-vulkan-x64.zip`) was chosen.** Updating the NVIDIA driver would make the CUDA build possible later.
- `winget search llama.cpp` found no package (the msstore source also needs its agreements accepted).
- Model: Liquid AI's official `LiquidAI/LFM2.5-2.6B-GGUF` instead of DavidAU's variant. Files include `LFM2.5-2.6B-Q6_K.gguf`, `Q5_K_M`, `Q4_K_M`, `Q8_0`. Architecture `lfm2`, context 131,072. Licence `lfm1.0` (Liquid's LFM Open License, **not Apache 2.0** like the DavidAU repo states); to be read before any commercial use.
- A possible reason the earlier `huggingface-cli download` left no file: this machine's TLS interception (open issue 6) also affects Python downloads. Not confirmed; the guide uses a browser download to avoid it.

**Changes**
None yet. A step-by-step setup guide was given to the user: binaries outside the repo, the model in the ignored `models/` folder, a `scripts/start_llm.ps1` launcher, dev secrets, a health check, and rerunning the Step 2 spike.

**Next steps**
The user follows the setup guide; then the Step 2 spike is rerun against the local model and the results are compared with GPT-OSS.

---

## 2026-10-08: Local model setup run by Claude; Norton quarantined the server and launcher

**Goal**
Do the local-model setup from the previous entry, at the user's request ("you run the download and setup commands").

**Changes**
- **llama.cpp** `b11491` Vulkan build, downloaded with `curl.exe`, which uses the Windows certificate store and so avoids open issue 6.
  - Checked first: SHA-256 `ebcee6f1…5e3729` matches GitHub's published asset digest; uploader `github-actions[bot]`.
  - Unzipped to `C:\Users\Aarush\tools\llama.cpp` (outside the repo). `--version` → `0.6.0-dev (build 11491, commit 9b4ed0ca5)`; `--list-devices` → `Vulkan0: NVIDIA GeForce RTX 3050 Laptop GPU (3977 MiB, 3380 MiB free)`.
- **Model** `LiquidAI/LFM2.5-2.6B-GGUF` / `LFM2.5-2.6B-Q6_K.gguf`, downloaded with `curl.exe` to `models/` (gitignored). Size 2,221,615,104 bytes and SHA-256 `2E74B1A0…9C250D` both match the Hugging Face API's LFS metadata.
- **`scripts/start_llm.ps1`** created, with params for the llama dir, the model path and the port. It checked that the exe and the model exist, and ran `llama-server` with `--alias lfm2.5-2.6b --host 127.0.0.1 --n-gpu-layers 99 --ctx-size 8192 --jinja`.
  - First run failed: `couldn't bind HTTP server socket, hostname: 127.0.0.1, port: 8080`. Port 8080 belongs to **TNSLSNR** (Oracle DB listener, pid 7200), so the port was changed to **8081** (checked free).
  - llama-server warned `no API key is set and CORS allows all origins`, so `--api-key` was added. The script read the key from the `HF_TOKEN` line of `.streamlit/secrets.toml`.
  - Second run: the model loaded in 8.6 s, `n_slots = 4, n_ctx_slot = 8192`, `listening on http://127.0.0.1:8081`. The process then stopped, because it was tied to Claude's background PowerShell session.
- **`.streamlit/secrets.toml`** (gitignored; values never printed): the `HF_TOKEN`, `LLM_BASE_URL` and `LLM_MODEL` lines were commented out, not deleted. New values added: `HF_TOKEN = "local-<random 24-byte token>"` (also the server's API key), `LLM_BASE_URL = "http://127.0.0.1:8081/v1"`, `LLM_MODEL = "lfm2.5-2.6b"`. `git check-ignore` confirmed the file is still ignored.

**What went wrong**
- A third launch, `Start-Process ... -WindowStyle Hidden`, failed because `start_llm.ps1` no longer existed. Checks found **`llama-server.exe` gone** from the tools folder as well (the other 50 files remain). The model, secrets and spike script are intact.
- Windows Defender had no detections (event IDs 1116–1119 in the last 2 hours). Installed antivirus: **Norton 360** and Windows Defender. The user then reported a **Norton quarantine notification**.
- Likely causes (not yet confirmed from Norton's history):
  - `llama-server.exe`: a reputation-based false positive on a newly built, unsigned binary. Its hash had been checked against GitHub's.
  - `start_llm.ps1`: heuristics, because a PowerShell script started with `-ExecutionPolicy Bypass` that reads a secrets file and extracts a token looks like an info-stealer. **This was a design mistake in the launcher.**

**Decisions**
- Claude will not change Norton settings or restore quarantined items. The user checks Norton's quarantine list and decides; the suggestion is to restore `llama-server.exe` and exclude `C:\Users\Aarush\tools\llama.cpp`.
- `start_llm.ps1` will not be restored. Planned replacement: `scripts/start_llm.cmd`, a batch file (no execution-policy bypass) that doesn't read `secrets.toml`. It will use `--api-key-file` with a gitignored `.llm-api-key` holding the same value as the dev `HF_TOKEN`.

**Open issues**
- Open issue 8 (new): Norton quarantined `llama-server.exe` and `start_llm.ps1`; the local model can't run until the user restores and excludes the exe.

**Next steps**
1. The user reports the file and threat names from Norton's quarantine, then restores and excludes `llama-server.exe` if it's a reputation detection.
2. Claude writes `scripts/start_llm.cmd` and `.llm-api-key`, adds the key file to `.gitignore`, starts the server as a separate long-running process, and checks `/health`.
3. Rerun the Step 2 spike against the local model.

---

## 2026-10-08: Local model dropped; switching to the Gemini API free tier

**Decision (by the user)**
The local llama.cpp route is abandoned after the Norton quarantine ("chuck it"). Instead, the user will provide a **Gemini API key (free tier)** for development; it can serve production too.

**Facts checked** (2026-10-08, from the providers' docs)
- **Gemini OpenAI compatibility** (ai.google.dev/gemini-api/docs/openai):
  - base URL `https://generativelanguage.googleapis.com/v1beta/openai/`;
  - structured output, streaming and function calling are all listed as supported;
  - "Support for the OpenAI libraries is still in beta".
  - So `planner/llm.py` (`ChatOpenAI` + `base_url`) should work unchanged. Only secrets change.
- **Gemini models** listed on the pricing page: `gemini-3.8-flash` (newest), `3.7-flash`, `3.6-flash`, `3.5-flash`, `3.5-flash-lite`, `3.1-flash-lite`. A free tier exists for the Flash models.
- **Gemini free-tier privacy:** "Used to improve our products": **Free tier: Yes**, paid tier: No. Fine for a portfolio demo whose trips hold no personal data (HLD.md, Security), but it should be said in the app or README if real users ever use it.
- **Hugging Face credits** (huggingface.co/docs/inference-providers/pricing): one money balance per account, spent across all models and providers. Free users get **no** monthly credits; PRO gets $2.00/month; Team and Enterprise get $2.00 per seat. **Switching models does not give more quota.**

**State left behind by the local-model attempt**
- `.streamlit/secrets.toml` currently points at the local server (`127.0.0.1:8081`, `lfm2.5-2.6b`, a random local key); the HF lines are commented out. This must be replaced with Gemini values.
- `models/LFM2.5-2.6B-Q6_K.gguf` (2.2 GB, gitignored) and `C:\Users\Aarush\tools\llama.cpp` (50 files; `llama-server.exe` quarantined by Norton) remain on disk. Deleting them waits for the user's OK.
- Open issue 8 (Norton) no longer blocks anything. Open issue 7 (HF credits) is worked around by switching providers.

**Next steps**
1. The user adds the Gemini key to `.streamlit/secrets.toml` themselves (not pasted in chat).
2. Claude checks it without printing it, reruns the Step 2 spike against Gemini, then runs the integration test and the Step 3 profiler live check.
3. Optional cleanup of the local-model files.

---

## 2026-10-08: Gemini set up, `HF_TOKEN` renamed to `LLM_API_KEY`, local model deleted

**Goal**
At the user's request: start using the Gemini key the user added, rename the secret, delete the local-model files, and run the checks the HF credits error had blocked.

**Changes**
- `.streamlit/secrets.toml` (gitignored; values not recorded here):
  - Removed the local-model block (old lines 9–14). It left a duplicate `HF_TOKEN`, so the file failed with `TOMLDecodeError: Cannot overwrite a value (at line 12)`.
  - Renamed the user's `HF_TOKEN` line to `LLM_API_KEY`.
  - `LLM_MODEL` changed from `gemini-3.8-flash` to **`gemini-3.5-flash`** (see the results below). `LLM_BASE_URL` = `https://generativelanguage.googleapis.com/v1beta/openai/`.
  - The file parses; keys: DATABASE_URL, GEOAPIFY_KEY, LLM_API_KEY, LLM_BASE_URL, LLM_MODEL, OPENTRIPMAP_KEY, SERPAPI_KEY.
- `planner/llm.py`: `api_key=st.secrets["LLM_API_KEY"]`; the module docstring now says any OpenAI-compatible provider, chosen only by secrets.
- `tests/test_app.py`: the settings test uses `LLM_API_KEY` and also checks `llm.openai_api_key.get_secret_value() == "test-token"`.
- `scripts/spike_structured_output.py`:
  - reads `LLM_API_KEY`;
  - new command-line options `--model` (override `LLM_MODEL`), `--methods` (subset of methods) and `--pause` (seconds before each call, for free-tier per-minute limits);
  - `run(model_name, methods, pause)` prints the model in use. The argument is called `model_name` so it doesn't clash with the loop variable `model`.
- `Docs/LLD.md`: the secrets table row now reads `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL`, with a note about the rename and Gemini.
- **Deleted** (all created by the local-model attempt; checked first): `models/` (`LFM2.5-2.6B-Q6_K.gguf`, 2.07 GB), `C:\Users\Aarush\tools` (contained only `llama.cpp`, 51 files, 0.09 GB), `%TEMP%\llama-dl-b11491` (the zip), and `%TEMP%\llama-server-dev*.log`. All confirmed gone. `.gitignore` keeps `*.gguf` and `models/` in case a model is ever added again.

**Incident: Gemini API key printed into the chat**
To find references to `HF_TOKEN`, Claude ran `grep -rn "HF_TOKEN" ...`, which also matched `.streamlit/secrets.toml` and printed whole lines, including **the new Gemini key** and the now-useless local key. The Gemini key must be treated as exposed. **The user was asked to make a new key in Google AI Studio, delete the old one, and update `secrets.toml`.** Rule from now on: searches exclude `.streamlit/`, and that file is only read with its values masked.

**Verification**
- `uv run pytest -q` → **59 passed, 1 skipped in 6.38 s**.
- First spike on `gemini-3.8-flash` (all 3 methods): json_schema 1/3 correct (the success took 13.6 s); the other calls returned `503 This model is currently experiencing high demand`, then `429 You exceeded your current quota`. The rate-limits doc publishes no numbers; it says "Rate limits are applied per project, not per API key", that RPD resets at midnight Pacific, and that actual limits are shown in AI Studio.
- One-request probe per model (no retries), after the 429s had cleared, so the limit was per minute:

| Model | Result | Time |
| --- | --- | --- |
| `gemini-3.8-flash` | OK | 49.1 s |
| `gemini-3.5-flash` | OK | 1.9 s |
| `gemini-3.5-flash-lite` | OK | 1.0 s |
| `gemini-3.1-flash-lite` | OK | 7.0 s |

- Spike with `--methods json_schema function_calling --pause 4`:

| Model | json_schema | function_calling | Per call |
| --- | --- | --- | --- |
| `gemini-3.5-flash` | 3/3, exact | 3/3, exact | 2.0–3.7 s |
| `gemini-3.5-flash-lite` | 3/3, but added unrequested mood `romantic` | 2/3 (dropped trekking and wildlife) | 1.0–1.4 s |

- `RUN_INTEGRATION=1 uv run pytest tests/test_integration.py` → **1 passed in 21.3 s** (real Neon + `gemini-3.5-flash`).
- **Profiler live check** (blocked since Step 3), `gemini-3.5-flash`, temperature 0.7:
  - Turn 1, "Birdsong… misty mornings and long walks in the forest" (4.5 s) → settings `forest, hills`, moods `calm`, interests `trekking`, pace `None`; still in discovery.
  - Turn 2, "Calm, slow days, good local food. Actually forget the forest, I'd rather be up in the hills" (3.5 s) → settings **`hills`** (forest removed), moods `calm`, interests `trekking, food`, pace `slow`, and `phase: constraints`. **The replace-on-merge change-of-mind design works with a real model.**

**Decisions**
- Dev model: **`gemini-3.5-flash` with `json_schema`**. It was the most accurate and fast enough. `gemini-3.8-flash` was too overloaded on the free tier.
- Production will use the same provider. **When `dev` is merged into `main`, Streamlit Cloud's secrets must be updated in the same deploy:** rename `HF_TOKEN` to `LLM_API_KEY` and set the Gemini URL and model. Otherwise the deployed app fails with a missing secret.

**Issues found**
- Gemini key exposed in the chat (above). Status: open, needs the user to rotate it.
- Free-tier rate limits: a fast burst of calls hits 429. The app makes 2 LLM calls per discovery turn (profiler + chat), so heavy use could hit the limit. A 429 currently shows "Something went wrong" + Retry, which works once the minute has passed. Status: note; consider a friendlier message for 429.
- Open issue 7 (HF credits) is resolved by the provider switch. Open issue 8 (Norton) no longer applies, since the local model was deleted.

**Next steps**
1. The user rotates the Gemini key.
2. Commit Phase 3 Steps 1 to 3 plus this switch on `dev`.
3. Step 4: the constraints node.

---

## 2026-10-08: Phase 3 Steps 1–3 committed; Step 4, constraints node (written by Claude at the user's request)

**Commit**
Before the push, a secret scan of the staged diff found 0 matches each for `AIza`, `AQ.Ab`, `hf_…`, `local-…` and `postgres://user:pass@`, and `secrets.toml` was not staged. Committed `0d68df0` "Phase 3 steps 1-3: models, structured output spike, profiler; switch to Gemini" on `dev` and pushed (`6e7c904..0d68df0`). `main` is unchanged at `bf58edf`.

**Goal**
The constraints node: during `phase == "constraints"`, extract `TripInputs` from chat, merge them, and move to `selection` when the trip is fully described.

**Changes**
- `planner/graph/nodes/extraction.py` (new): `extract(extractor, messages, label)`, moved out of `profiler.py` so both nodes share the "call, retry once with the parse error, then give up and return `None`" logic. `label` names the node in log messages. API errors still propagate.
- `planner/graph/nodes/profiler.py`: its own `extract()`, `logging` and `HumanMessage` import removed; it now calls `extract(extractor, messages, "profiler")`. Its 10 tests passed unchanged after the move.
- `planner/graph/nodes/constraints.py` (new):
  - `RECENT_MESSAGES = 10`.
  - `SYSTEM_PROMPT` includes today's date and weekday, and explains each field: a "3-day trip" is 2 nights; adults are 12+; `budget_inr` is the group total ("60k" = 60000, "1.5 lakh" = 150000, per-person × travellers); "anything is fine" means all modes. It shows the known trip as JSON and says "never guess".
  - **Date rule:** "If no year is given, pick the year that puts the date closest to today, even if that date has already passed: report what the user said, don't correct it."
  - `build_prompt(current, today)`.
  - `drop_past_date(found, today) -> (TripInputs, problems)` drops a `start_date < today` and returns a problem message such as "The start date 01 October 2026 has already passed (today is 08 October 2026)."
  - `make_constraints(llm, today=date.today)`: the clock is injected and called on every run (the process can stay up past midnight). The node uses `json_schema` + `include_raw`, merges, writes `trip` and **`trip_problems`** (rewritten every run), and sets `phase="selection"` only when `missing()` is empty **and there are no problems**.
  - **Not wired into the graph yet** (Step 5).
- `planner/graph/state.py`: new `trip_problems: NotRequired[list[str]]`, commented as **not in LLD.md**.
- `tests/test_constraints.py` (new), 16 tests with a fixed `TODAY = 2026-10-08`:
  - schema options;
  - a partial answer is saved;
  - merging;
  - complete → `selection`; children not required;
  - a past date is dropped, with the exact problem text;
  - a past date doesn't erase a good known date and **doesn't move on**;
  - today is a valid start date;
  - no problems when everything is fine;
  - problems clear on the next turn;
  - parse retry; two parse errors keep the trip;
  - the prompt has today and the known trip;
  - today is read on every run;
  - only recent messages are sent;
  - an API failure propagates.

**Verification**
- `uv run pytest -q` → **75 passed, 1 skipped in 5.5 s**.
- Live on `gemini-3.5-flash` (today 2026-10-08, Thursday), four turns:
  - "leaving from Bengaluru next Friday, 3 nights" → Bengaluru, **2026-10-16**, 3 nights (5.2 s);
  - "Two of us plus our 8 year old. Around 1.5 lakh total, train or flight" → adults 2, children 1, **150000**, modes train + flight, phase selection (3.8 s);
  - "make it 5 nights, and we can only do 20k per person" → 5 nights, **60000** (20k × 3) (7.8 s);
  - "start on 1st October instead?" → **2027-10-01** with the first prompt. ❌ Bug: the "next time that date comes round" rule moved the trip a year ahead without saying so.
- After the date-rule fix: "1st October" (with a known trip) → dropped, old 2026-10-16 kept; "5th January" → **2027-01-05**; "20th November" → **2026-11-20**.
- After adding `trip_problems`, one live call: `trip_problems: ['The start date 01 October 2026 has already passed (today is 08 October 2026).']`, but `phase: selection`. That led to the "no problems" condition, so the node now stays in `constraints` (covered by a test; not re-run live).

**Decisions**
- **Report the date the user said, then validate in code**, instead of letting the prompt "fix" past dates by moving them to next year.
- **Rejections are recorded in state (`trip_problems`)** so Step 6's chat node can explain them, rather than ignoring the request silently.
- **Open problems block the move to `selection`.**
- "next Friday" said on a Thursday was read as 9 days ahead (2026-10-16). Some people mean tomorrow. Status: note; the chat node could confirm dates in Step 6.

**Issues found**
- `origin_city` is free text. It will need matching against the `origins` table when the scorer and feasibility nodes arrive.

**Next steps**
- Step 5: `after_constraints`, `ROUTE_MAP` entries for `profiler` and `constraints`, the graph edges, and graph tests.
- Step 6: the chat node reads `phase`, `preferences`, `trip.missing()` and `trip_problems`.

---

## 2026-10-08: Step 4 committed; Phase 3 Step 5, profiler and constraints wired into the graph (written by Claude)

**Commit**
`011de6c` "Phase 3 step 4: constraints node and shared extraction helper", on `dev`, pushed.
- The pre-commit secret scan reported `AIza=1 AQ=1 pg=1`, and the command **did not stop the commit**.
- Checked straight after (lines printed with masking): the only match is this worklog's own sentence describing the earlier scan, which names the patterns as text. **No secret was committed.**
- Process fix: the scan now uses real key shapes (e.g. `AIza[0-9A-Za-z_-]{35}`) and must abort the commit on any match.

**Changes**
- `planner/graph/nodes/orchestrator.py`: `after_constraints(state)` returns `"scorer"` when `phase == "selection"`, otherwise `"chat"` (LLD.md).
- `planner/graph/build.py`:
  - `ROUTE_MAP` now points `profiler` and `constraints` at their real nodes.
  - New `AFTER_CONSTRAINTS_MAP = {"scorer": "chat", "chat": "chat"}`; `scorer` is mapped to `chat` until that node exists.
  - `build_graph(llm, checkpointer, *, today=date.today)` adds nodes `profiler` (`make_profiler(llm)`) and `constraints` (`make_constraints(llm, today=today)`), the edge `profiler → chat`, and the conditional edge `constraints → after_constraints`.
  - Docstrings updated (Gemini; why `today` is keyword-only).
- `tests/fakes.py`:
  - New `FakeChat(FakeListChatModel)`, which answers chat from `responses` and `with_structured_output(Schema)` from an `extractions` queue (a model instance = a good parse, a string = a parse error, an empty queue = `Schema()`). It asserts the queued type matches the schema the node asked for.
  - `FlakyModel` and `RecordingModel` now subclass it.
  - `StructuredFake` no longer re-imports `RunnableLambda` locally.
  - Needed because `build_graph` now calls `with_structured_output`, which plain fakes don't support.
- `tests/test_graph.py`, `tests/test_app.py`: `FakeListChatModel` replaced with `FakeChat`.
- `tests/test_orchestrator.py`: 3 `after_constraints` cases.
- `tests/test_graph.py`, 6 new flow tests using `stream_mode="updates"` to list the nodes that ran:
  - a discovery turn runs `wait_for_user → profiler → chat`;
  - complete preferences hand over to `constraints` on the next turn (`wait_for_user → constraints → chat`);
  - a complete trip → `selection`, the graph still pauses;
  - a rejected value keeps the trip in `constraints` with a problem message;
  - the 6-turn cap moves on with incomplete preferences;
  - messages in `selection` go straight to `chat`.
  - The map test now covers both maps.

**Verification**
- `uv run pytest -q` → **84 passed, 1 skipped in 9.7 s** (9 new). All 75 earlier tests passed unchanged after the wiring and fake changes.
- **Live, whole app** (AppTest on `app.py`, real Gemini `gemini-3.5-flash` and Neon):
  - Turn 1, "Birdsong for sure. Misty hills, calm and slow days, and great local food." (16.7 s): no error.
  - Turn 2, "We're 2 adults from Pune, leaving 20th November for 4 nights, 60k total, train only." (10.7 s): the **constraints node succeeded**, but the chat node failed with **`429 RESOURCE_EXHAUSTED … Quota exceeded for metric generate_content_free_tier_requests, limit: 20, model: gemini-3.5-flash`, quotaId `GenerateRequestsPerDayPerProjectPerModel-FreeTier`, retry in 16h30m**.
  - The app showed "Something went wrong while I was replying." with Retry, and no exception.
  - State read back from Neon: `phase: selection`; preferences `hills / calm / food / slow`; trip `Pune, 2026-11-20, 4 nights, 2 adults, 60000, train`; `trip_problems: []`; `next: ('chat',)`, not waiting for the user. So Retry would resume at `chat`, as designed.
  - The trip was then deleted (`delete_thread`, checked).
- Harmless warning seen: a Pydantic `PydanticSerializationUnexpectedValue` for `parsed` in LangChain's `include_raw` output during `stream_mode="messages"`. Status: note.

**Issues found**
- **Gemini free tier: 20 requests per day, per project, per model** for `gemini-3.5-flash`. The quota resets at midnight Pacific. With 2 LLM calls per user turn (profiler or constraints, plus chat), that is about **10 user messages a day for the whole app**. Fine for slow dev work, **not enough for a public demo**. Today's quota was used up by the spikes, the probes, the integration test and the live checks. Status: open, decision needed (see options given to the user).
- A 429 with a daily-quota cause gets the same "Something went wrong" + Retry, but Retry can't succeed for hours. The UI should say the planner is out of quota until tomorrow. Status: open.

**Next steps**
1. The user picks a quota approach.
2. Commit Step 5.
3. Step 6: phase-aware chat node (it uses `phase`, `preferences`, `trip.missing()` and `trip_problems`).

---

## 2026-10-08: Step 5 committed; Phase 3 Step 6, phase-aware chat node (written by Claude)

**Commit**
`d3477f2` "Phase 3 step 5: wire profiler and constraints into the graph", on `dev`, pushed. The blocking secret scan (key-shaped patterns on added lines, plus a `secrets.toml` name check) found **0** matches.

**Goal**
Replace the chat node's fixed Phase 1 prompt with one built from state, so it asks the right next question in each phase and explains rejected values.

**Changes**
- `planner/graph/nodes/chat.py`:
  - `SYSTEM_PROMPT` replaced by:
    - `PERSONA`: short replies, one question, never suggest destinations, hotels or prices, plus today's date;
    - `PREFERENCE_TOPICS`: what to ask for each missing preference, with example tags matching `planner/models.py`;
    - `TRIP_TOPICS`: what to ask for each `TripInputs.missing()` field;
    - `_known(model)`: non-empty fields as JSON.
  - `build_prompt(state, today)`:
    - **discovery**: shows the known preferences and asks about the first missing one, in the order settings → moods → interests → pace (or "anything else").
    - **constraints**: shows the preferences and the known trip. On the first turn of the phase (no trip fields and no problems), recaps the preferences in one sentence. If `trip_problems` is set, states the problem and asks for a correction, **instead of** asking a new question. Otherwise asks for the first missing field.
    - **selection / planning / done**: summarise, say destination matching is next, answer briefly, name no destinations.
  - `make_chat(llm, today=date.today)`: the system message is `build_prompt(state, today())` every turn.
  - New imports: `json`, `Callable`, `date`, `Preferences`, `TripInputs`.
- `planner/graph/build.py`: `make_chat(llm, today=today)`; docstring updated.
- `tests/test_chat.py` (new), 10 tests on the exact prompt text:
  - the date and the no-invention rule;
  - a new trip asks about the setting;
  - discovery asks about the next missing preference;
  - discovery with everything known still has a question;
  - the first constraints turn recaps, then asks for the origin;
  - later turns ask for the next missing field without a recap;
  - a rejected value is explained and no other question is asked;
  - a rejected value on the first turn skips the recap;
  - selection summarises and names no destinations;
  - the node sends exactly `build_prompt(...)` and returns the reply.

**Verification**
- A first edit, done with a Python script inside a bash heredoc, turned `\n` escapes into real line breaks: `SyntaxError: unterminated string literal (detected at line 72)` during test collection. The four strings were fixed with direct edits.
- `uv run pytest -q` → **94 passed, 1 skipped in 8.8 s** (10 new).
- Live: `gemini-3.5-flash`'s daily free quota (20) was already used up, so the check used **`gemini-3.5-flash-lite`**, which has a separate per-model quota. One call per case:
  - discovery, only the setting known → "Misty hills and birdsong sounds wonderfully peaceful! Are you picturing a calm, quiet escape, or are you hoping for a bit of adventure…?" (moves on to mood ✅)
  - first constraints turn → "It sounds like you're dreaming of a peaceful, slow-paced hill retreat… savouring the local flavours. Which city will you be starting your journey from?" (recap + origin ✅)
  - rejected past date → "Ah, since today is already October 8th, 2026, the 1st of October has unfortunately already passed us by! Would you like to pick a new start date for our November trip?" (explains + asks ✅)
  - The third reply was first hidden because `grep` treated output with a non-ASCII character as binary ("Binary file (standard input) matches"); rerun with `grep -a` and `ascii()`.

**Issues found**
- **Once the phase is `selection`, the user can't change trip details.** `route()` sends every later message to `chat`, which only summarises. LLD.md has no path back to `constraints` from `selection`. Status: open; design it with the shortlist phase (e.g. a "change details" button, or letting constraints run on edits).
- In `selection` the chat says matching destinations is "the next step", but no scorer exists yet, so dev users hear that on every message. Status: expected until the scorer phase.

**Next steps**
- Step 7: an end-to-end check of Phase 3 with a real model, in the browser (`uv run streamlit run app.py`), once the quota allows. Update the integration test to cover a discovery → constraints → selection run.
- Decide the Gemini quota approach (open issue 10).

---

## 2026-10-08: "Change trip details" option; dev model switched to gemini-3.5-flash-lite (written by Claude)

**Goal**
At the user's request: (1) fix the Step 6 gap where nothing can be changed once the trip reaches `selection`, by adding a "Change trip details" option; (2) use `gemini-3.5-flash-lite` for dev.

**Changes**
- `.streamlit/secrets.toml` (gitignored): `LLM_MODEL = "gemini-3.5-flash-lite"`. Only that line changed; the key set is unchanged.
- `planner/graph/state.py`: new `trip_edit_turn: NotRequired[int]`, commented as **not in LLD.md**. It holds the user turn on which the button was clicked.
- `planner/graph/nodes/chat.py`:
  - Constants `CHANGE_DETAILS = {"action": "change_details"}` (the resume value) and `CHANGE_DETAILS_TEXT = "I'd like to change my trip details."`.
  - `wait_for_user`: if the resume value equals `CHANGE_DETAILS`, it returns that text as a `HumanMessage`, increments `user_turns`, sets `phase="constraints"` and `trip_edit_turn=<this turn>`. Any other non-string resume value still raises `ValueError` (allowlist).
  - `is_edit_turn(state)`: `trip_edit_turn == user_turns`.
  - `build_prompt`, constraints phase: on the edit turn, list the current details in plain words, ask what to change, and say "if everything is fine they can just say so". The first-turn recap is skipped on an edit turn.
- `planner/graph/nodes/constraints.py`: moves to `selection` only if nothing is missing, there are no problems **and it's not the edit turn**. The next message decides (a change, or "it's fine").
- `app.py`:
  - `EDITABLE_PHASES = {"selection", "planning", "done"}`.
  - While paused for the user in those phases, it shows **"✏️ Change trip details"**. A click shows the user bubble, runs `run_turn(Command(resume=CHANGE_DETAILS))`, then `st.rerun()`.
  - The chat input is in the `elif`, so it isn't drawn in the run that handles a click.
  - **Bug fix:** `st.rerun()` after each typed turn. The controls were chosen from the state loaded at the start of the run, so the button didn't appear until the user's next action after their details became complete. Found by the new app test.
- Tests (8 new):
  - `test_chat.py`: the edit-turn prompt; the next turn is normal; `wait_for_user` turns the action into an edit request; unknown actions are rejected (`monkeypatch` on `interrupt`).
  - `test_constraints.py`: the edit turn doesn't move on even when complete; the next turn moves on with the change.
  - `test_graph.py`: `selection` → `CHANGE_DETAILS` runs `wait_for_user → constraints → chat`, stays in `constraints`; "make it 6 nights" → `selection` with nights 6 and other fields kept.
  - `test_app.py`: no button in discovery or constraints; the button appears in `selection`; a click shows the request bubble, hides the button and leaves the chat input.

**Decisions**
- **The click goes through `wait_for_user` as a resume value**, not `graph.update_state()` from the UI. It is checkpointed and visible in history like any user turn, and the graph stays the only thing that changes trip state.
- **"Which turn" (`trip_edit_turn`) instead of an on/off flag:** nothing needs resetting later, because the turn number simply stops matching.
- **Trip details only.** Changing preferences (the profiler) is not included. It could follow the same pattern if wanted. Status: open idea.
- **Later phases must refresh results** (shortlist, prices) when the trip changes after an edit. With no scorer yet, nothing is stale. Status: note for the scorer phase.

**Verification**
- `uv run pytest -q` → **102 passed, 1 skipped in 9.0 s** (8 new). The first run had 1 failure, the app test that exposed the missing-redraw bug above.
- **Live, the whole app on `gemini-3.5-flash-lite` + Neon** (AppTest, 6 s pauses):
  1. "Birdsong, misty hills, calm slow days and great local food." → preferences complete; "…Which city will you be starting your journey from?"; no button.
  2. "2 adults from Pune, leaving 20th November for 4 nights, 60k total, train only." → summary with ₹60,000; **button shown**.
  3. Click → "Here is what we currently have: traveling from Pune for 4 nights starting November 20th, with 2 adults, a ₹60,000 budget, and traveling by train. What would you like to change, or if everything is fine, just let me know?"; button hidden.
  4. "Make it 6 nights please." → "…updated your trip to 6 nights…"; button shown again.
  - Final state from Neon: `phase: selection`, trip `Pune, 2026-11-20, nights 6, adults 2, 60000, train`. No exceptions or errors. The trip was deleted afterwards.

**Issues**
- The Step 6 issue "once in `selection`, the user can't change trip details" is **fixed** for trip details.

**Next steps**
Commit on `dev`. Then Step 7: extend the integration test to discovery → constraints → selection, and a manual browser check.

---

## 2026-10-08: Step 6 committed; Phase 3 Step 7, end-to-end checks and docs sync (written by Claude)

**Commit**
`f6aa3e2` "Phase 3 step 6: phase-aware chat, and "Change trip details"", on `dev`, pushed. Blocking secret scan: 0 matches.

**Changes**
- `tests/test_integration.py`:
  - The docstring now covers both tests, the LLM call budget (about 9 calls) and the rule "check facts, never reply text".
  - New `PAUSE_SECONDS` (env `INTEGRATION_PAUSE`, default 6) between turns, for per-minute limits.
  - New test `test_phase3_conversation_reaches_selection_and_can_change_details`, on real Neon + the configured model, through `build_graph`:
    - greeting;
    - a preferences message → hills / calm / food / slow, `phase == constraints`;
    - a trip message with an explicit date (today + 45 days, with the year) → Pune, that date, 4 nights, 2 adults, 60000, `["train"]`, `phase == selection`, no problems;
    - `CHANGE_DETAILS` → `constraints`;
    - "Make it 6 nights please." → `selection`, nights 6, budget kept;
    - 5 non-empty AI replies.
    - The trip is deleted in `finally`, and the deletion is checked.
- `Docs/LLD.md`:
  - Companion links fixed (`HLD.md`, `Architecture.md`). The status line now says Phases 0 to 3 match.
  - Module layout: `llm.py` is now "any OpenAI-compatible API (Gemini)"; `models.py`, `profiler.py` and `constraints.py` are marked Phase 3; new `extraction.py` line.
  - `TripInputs.children: int | None = Field(None, …)` with the reason; `TravelState` gains `trip_problems` and `trip_edit_turn`.
  - Node table rows for `wait_for_user`, `constraints` and `chat` updated (change-details action, past-date handling and blocking, per-turn `build_prompt()`).
- `Docs/HLD.md`, `Docs/Architecture.md`: links changed to the real file names (`Architecture.md`, `LLD.md`, `HLD.md`). **Open issue 2 fixed.** Every `](x.md|png)` link in `Docs/` was checked against an existing file: all ok.

**Verification**
- `uv run pytest -q` → **102 passed, 2 skipped** (both integration tests skip by default).
- `RUN_INTEGRATION=1 uv run pytest tests/test_integration.py -v` → **2 passed in 90.1 s** on `gemini-3.5-flash-lite` + Neon. The 5 warnings are the known Pydantic `parsed` serializer warnings.
- App started for the user's browser check: `uv run streamlit run app.py --server.port 8501 --server.headless true` (background); `/_stcore/health` → ok.

**Manual browser checklist (for the user)**
1. Open http://localhost:8501. The greeting appears and the URL gets `?trip=<uuid>`.
2. Describe the trip you want (setting, mood, interests, pace). Replies stream in and ask one thing at a time.
3. Give trip details over one or more messages. A past date (e.g. "1st October") should be explained and asked again.
4. Once complete: a summary, and the "✏️ Change trip details" button appears.
5. Click it: the current details are listed. Change something: the button comes back.
6. Copy the URL into a new tab: the conversation reloads.
7. "New trip" in the sidebar starts a fresh conversation.

**Next steps**
1. The user does the browser checklist; Phase 3 is marked done after that.
2. Commit Step 7.
3. Open decisions: the production LLM quota (open issue 10), rotating the exposed Gemini key (open issue 9), a friendlier message when the daily quota is used up.

---

## 2026-10-09: Step 7 committed; friendly LLM quota and error messages (written by Claude)

**Context**
The user hit the free-tier limit on `gemini-3.5-flash-lite`. The day before, testing had used about 20 calls on it (spike, chat checks, the live change-details run, 2 integration tests). The user set a rule: **during dev, all LLM calls go to `gemini-3.5-flash-lite` only.** Claude saved it as a memory, confirmed `LLM_MODEL = "gemini-3.5-flash-lite"` in dev secrets (only that value printed), and changed the spike docstring example that named `gemini-3.5-flash`. No API calls were made in this session.

**Commit**
`81ddea4` "Phase 3 step 7: end-to-end integration test and docs sync", on `dev`, pushed. Blocking secret scan: 0 matches.

**Goal**
Replace the generic "Something went wrong" + Retry with messages that say what happened and when Retry can work. A daily quota showed the same error as a blip, but Retry can't succeed for hours.

**Changes**
- `planner/llm_errors.py` (new):
  - `user_message(exc, now=None) -> str` walks `__cause__`/`__context__` to find an `openai.APIStatusError`. (LangChain re-raises as `OpenAIRateLimitError(… ) from e`, a subclass of `openai.RateLimitError`; checked in the installed `langchain_openai`.)
  - **429 with `PerDay` in the text** (Gemini's quotaId `GenerateRequestsPerDayPerProjectPerModel-FreeTier`) → `DAILY_QUOTA`: "The planner has used up today's free AI allowance. It should be back around HH:MM AM/PM IST (in about X h Y min). Your trip is saved: come back then and press Retry." The wait comes from `'retryDelay': 'NNNs'`, falling back to "Please retry in 16h30m50s", then to "It resets once a day.".
  - Other 429 → `PER_MINUTE` (wait a minute, then Retry). 401/402/403 → `UNAVAILABLE` (key or credits; retrying won't help). Anything else → `GENERIC`, the old text.
  - IST is a fixed `timezone(+5:30)`. That avoids needing a time-zone database, which Windows Python lacks without the `tzdata` package.
- `app.py`: in `run_turn`, `st.session_state.last_error = user_message(exc)` replaces the fixed text. The full exception is still logged with `logger.exception`.
- `tests/test_llm_errors.py` (new), 9 tests using real `openai` error objects (`httpx.Response`) and the exact Gemini error text from 2026-10-08 (no secrets):
  - the daily quota gives the exact IST time and the wait (NOW = 07:00 UTC + 59450 s → "05:00 AM IST (in about 16 h 30 min)");
  - the fallback to the "retry in" text;
  - no delay at all → "resets once a day";
  - LangChain's wrapped error;
  - an error deeper in the chain;
  - a per-minute limit;
  - 402/401/403 → unavailable;
  - timeouts and 503 stay generic;
  - no `googleapis` or `quotaId` in the message.
- `tests/test_app.py`: `test_daily_quota_error_shows_the_friendly_message`. A `FakeChat` subclass raises a daily-quota `openai.RateLimitError`; the app shows the allowance message with "IST", no provider internals, and keeps the Retry button.

**Verification**
`uv run pytest -q` → **112 passed, 2 skipped in 7.0 s** (10 new). Not checked live (on purpose: it would cost quota).

**Notes**
- The message lives in `st.session_state`, so after a page refresh the stopped run shows the older generic "My last reply didn't finish." with Retry. Acceptable for now.
- Open issue 10 (the production quota) is unchanged: this only explains the limit, it doesn't raise it.

**Next steps**
Commit this. The user does the Phase 3 browser check once the quota resets (12:30 PM IST). Decide who builds the destination data for the shortlist phase.

---

## 2026-10-09: Quota messages committed; removed the "Running get_graph()" popup (written by Claude)

**Commit**
`45c8aed` "Friendly messages for LLM quota and provider errors", on `dev`, pushed. Blocking secret scan: 0 matches.

**Problem (reported by the user)**
"after loading it graph_something pops up". Cause: `@st.cache_resource` defaults to `show_spinner=True`, so the first call of each cached function shows Streamlit's spinner text. Found in the installed Streamlit, `streamlit/runtime/caching/cache_utils.py:715`: ``spinner_message = f"Running `{name}()`."``. On a cold start users saw "Running `get_graph()`." (and the same for `get_pool()`, `get_checkpointer()`, `get_llm()`), exposing internal function names.

**Changes**
- `app.py` (`get_graph`), `planner/db.py` (`get_pool`, `get_checkpointer`), `planner/llm.py` (`get_llm`): `@st.cache_resource(show_spinner=False)` with a short comment saying why.
- `tests/test_no_cache_spinner.py` (new): parses `app.py` and every `planner/**/*.py` with `ast` (nothing is run). It fails if any `st.cache_resource` or `st.cache_data` lacks `show_spinner=False`, and expects at least the 4 known functions.

**Verification**
- `uv run pytest -q` → **113 passed, 2 skipped in 7.4 s**.
- Checked the test catches the bug: with the code fix stashed (`git stash`), `tests/test_no_cache_spinner.py` → **1 failed**; after `git stash pop`, it passes.
- Not checked in a browser (the AppTest API doesn't expose spinners). The user will see it on their next load.

**Trade-off**
A cold start (about 16 s: imports, connection pool, Neon waking) now shows the page title with no "working" hint. If that feels unresponsive, the option is a friendly spinner, e.g. `show_spinner="Waking up the trip planner…"`, not a function name. Status: note.

---

## 2026-10-09: Phase 4 planned, the destination shortlist

**Decisions (by the user)**
- Finish the planner's features first; **UI restyling waits** until after (the "trip ticket" direction was proposed and recorded, not started).
- Start the next phase now. With no answer on who builds the destination data, Claude drafts it, **clearly marked as estimates**, for the user to review.

**Phase 4 scope** (LLD.md "Discovery scoring", "Feasibility and cost floor", "Database schema"; HLD.md flow 2 "Picking a destination")

| Step | What | LLM calls |
| --- | --- | --- |
| 1 | Reference data in `planner/data/`: `destinations.csv`, `origins.csv`, `train_fares.csv`, `bus_fares.csv`, `flight_bands.csv`, a README on sources, plus Pydantic row models and validation tests | 0 |
| 2 | Neon tables (`destinations`, `origins`) from LLD.md and `scripts/load_destinations.py` (CSV → Neon upsert) | 0 |
| 3 | `planner/scoring.py`: `score_destination()`, `rank()` | 0 |
| 4 | `planner/pricing.py`: `distance_km()`, fare estimates, `cost_floor()`, `daily_spend_items()` | 0 |
| 5 | `scorer` and `feasibility` nodes, matching origin cities, the "nothing fits the budget" path back to constraints | 0 |
| 6 | `shortlist` node (one LLM call for every reason), `pick` node (interrupt), shortlist cards in the UI; "Change trip details" refreshes the shortlist | 1 per shortlist |
| 7 | Tests, integration run, browser check | a few |

Dev model rule: any LLM call uses `gemini-3.5-flash-lite` only.

---

## 2026-10-09: Phase 4 Step 1, reference data (drafted by Claude; needs the user's review)

**Goal**
The hand-edited tables that scoring and cost estimates run on, validated row by row.

**Changes**
- `planner/data/destinations.csv` (new), **39 destinations** across 20 states and union territories, with the columns from LLD.md's `destinations` table **plus `road_access`** (not in LLD.md; `false` only for Havelock, so no bus fare is offered to an island). Lists are `|`-separated. Every tag is from the profiler's vocabulary. All `updated_on` dates are 2026-10-09.
  - By setting: hills 17, heritage 12, forest 9, beach 8, city 5, desert 3, **backwaters 1**.
  - No practical station: havelock, manali, kasol, leh.
  - Budget hotels ₹800–3,000 per room per night; daily spend ₹900–1,800 per person.
- `planner/data/origins.csv` (new), 20 cities with airport and station codes **plus `aliases`** (not in LLD.md), e.g. `bangalore|blr`, `bombay|navi mumbai|thane`, `new delhi|gurgaon|gurugram|noida|ncr`.
- `planner/data/train_fares.csv` (sleeper ₹0.50/km min ₹150; 3A ₹1.30/km min ₹450; 2A ₹1.90/km min ₹650), `bus_fares.csv` (ordinary ₹1.20/km min ₹100; AC sleeper ₹2.20/km min ₹400), `flight_bands.csv` (one-way per person: ≤500 km ₹3,500; ≤1,000 ₹4,500; ≤1,500 ₹5,500; ≤2,000 ₹6,500; ≤3,000 ₹8,000; above that ₹9,500). All rough estimates.
- `planner/data/README.md` (new): status (**first draft from general knowledge, unreviewed; every price is an estimate**), format rules, column meanings and units, the two added columns, and the basis of each fare table.
- `planner/models.py`:
  - `_split_list()` turns `"a|b"` into a list.
  - **Strict** `Destination`: an id slug pattern; lat 6–37 and lon 68–98 (catches swapped coordinates); vocabulary `Literal` lists with at least one setting, mood and interest; `best_months` distinct 1–12; `crowd_level` 1–5; IATA `^[A-Z]{3}$`; station `^[A-Z]{2,5}$` or blank → `None`; positive prices; a `model_validator` requiring budget < mid < upscale.
  - `Origin`, with aliases lower-cased.
  - `model_validator` added to the pydantic import.
- `planner/reference.py` (new):
  - `destinations()`, `origins()`, `train_fares()`, `bus_fares()`, `flight_bands()` (sorted), each `functools.cache`d (no Streamlit dependency, so scripts and tests can use it).
  - Bad rows raise `ValueError("<file> line <n>: …")`.
  - `find_origin(name)`: case- and space-insensitive **exact** match on city or alias, else `None`. No fuzzy matching, because a wrong origin makes every price wrong.
- `tests/test_reference_data.py` (new), 27 tests:
  - every row valid (≥30 destinations); unique ids;
  - **every setting, mood and interest in the vocabulary is offered by at least one destination**;
  - no-road places have no station;
  - origins unique, including aliases;
  - `find_origin` matches names and aliases, and returns `None` for unknowns;
  - fare table order and coverage;
  - a good row parses; 9 kinds of bad row are rejected.

**Verification**
`uv run pytest -q` → **140 passed, 2 skipped in 6.9 s** (27 new; all passed on the first run). No LLM calls.

**Decisions**
- **Strict validation for hand-written data** (reject) versus lenient validation for LLM output (drop unknown tags): a typo should be fixed, not hidden.
- **The CSVs are the source of truth**, as LLD.md says. The fare tables are read from the files. Destinations and origins also go to Neon in Step 2.
- The airport is the *practical* one with regular flights, which isn't always the closest (e.g. Puducherry → MAA, Shimla → IXC, Gangtok → IXB).

**For the user to review**
- Prices, best months and crowd levels for destinations you know.
- Station and airport codes. These were written from memory; the tests check their format, not that they're right.
- Only 1 backwaters destination; Kumarakom or Poovar could be added.

**Next steps**
Step 2: the Neon tables and loader. **Step 2 writes to the Neon database in `DATABASE_URL`, and it's still unconfirmed whether that is the `dev` branch (open since Phase 2).**

---

## 2026-10-09: Neon branch confirmed; research on sourcing destination data from free APIs and MCP

**Confirmed by the user**
The local `DATABASE_URL` points at the Neon **`dev`** branch. This closes the question open since Phase 2; Step 2 (tables + loader) can write there.

**The user's request**
Instead of hand-reviewing a hand-typed `destinations.csv`, import the data from a free API (the user's view of best practice), and explore an MCP server as an alternative.

**Research findings** (fetched 2026-10-09)

| Need (column) | Free source | Terms found |
| --- | --- | --- |
| Candidate places, names, states, coordinates | Wikidata SPARQL | Structured data **CC0**; the service is "now (2026-05) much less responsive", so queries must be small |
| Settings and interests (beaches, forests, temples, food, nightlife…) | Places near each destination, counted by category: **Geoapify Places** (key already in secrets) or **OpenTripMap** (key already in secrets) | Geoapify free: **3,000 credits/day, 5 req/s, commercial use allowed**. OpenTripMap free: **5,000 req/day, 10 req/s, non-commercial only**, data ODbL |
| Best months, plus heat/cold/rain in `tags_avoid` | **Open-Meteo** (Historical ERA5 / Climate API): daily temperature and rain → monthly averages | Free, **no key**; non-commercial |
| Nearest airport (`airport_iata`) | **OurAirports** `airports.csv` (filter India + IATA + scheduled service) | **Public domain**, updated nightly |
| Nearest station (`station_code`) | **datameet/railways** `stations.json` (code + coordinates) | **CC0**, but gathered around **2016**, so newer stations (e.g. Yog Nagari Rishikesh) are missing |
| Crowd level | Wikipedia page views as a popularity proxy (Wikimedia pageviews API) | Free, keyless |
| Hotel price bands | **No reliable free hotel-price API.** TripAdvisor's new API: first 1,000 calls free, then paid, attribution required; Booking.com: partners only. **SerpApi `google_hotels`** (key already in secrets, 250 searches/month) can price ~40 destinations once | SerpApi quota is shared with the later live-price phase |
| Moods, daily spend | **No API.** Subjective, so derived by rules from other columns or kept hand-set | — |

- MCP servers found for OpenStreetMap: `ni-c/osm-mcp` (geocoding, distances, POI search, built for travel planning), `GRABOSM/osm-mcp` (30 tools), NERVsystems OSM MCP (Go; POIs and routing). None for Wikidata was found in this search.
- Assessment given to the user:
  - MCP gives *an LLM agent* tools. That helps Claude explore or check data during development, but the results aren't reproducible and the LLM is in the loop.
  - At *runtime* it conflicts with LLD.md's design (a curated, scored, repeatable table; no invented places) and would cost latency and quota.
  - **Recommended:** a deterministic build script (`scripts/build_destinations.py`) that calls the APIs directly. It starts from a short hand-picked **seed list**, caches the raw responses, applies a reviewed **overrides** file for practical choices (e.g. Puducherry → MAA), derives the subjective columns by documented rules, and writes `destinations.csv`, still validated by the Step 1 models and tests. Optionally, an OSM MCP server in Claude Code as a dev-time helper only.

**Changes**
`Docs/Worklog.md` only. Step 1 is still uncommitted; its models, `reference.py` and tests stay useful whatever the data source.

**Next steps**
The user chooses how to source the data (see the options given), then Step 1 is reworked to match and Step 2 (Neon `dev`) proceeds.

---

## 2026-10-12: Phase 4 Step 1 reworked, destination build script (written by Claude; not yet run)

**Decision (by the user)**
"Go with the build script as recommended". Hotel bands come from a SerpApi run later. **The user asked to be told before any API is used**, so the script was written and tested fully offline, and its first real run waits for approval.

**Changes**
- `pyproject.toml`, `uv.lock`: dev dependencies `httpx>=0.28.1` (HTTP client) and `truststore>=0.10.4` (makes Python use the Windows certificate store, the same TLS issue as open issue 6).
- `planner/geo.py` (new): `straight_km()` (haversine), `route_km()` (× `ROUTE_FACTOR` 1.3, from LLD.md). Shared with the pricing step later.
- `scripts/destinations/http.py` (new): `CachedHttp`.
  - Every response is saved under `planner/data/sources/cache/`, keyed by a sha256 of the URL and its parameters **without the API key** (so a rotated key still hits the cache, and keys never touch disk).
  - `offline=True` raises `OfflineMiss` instead of fetching.
  - Requests are spaced by `min_interval` (0.3 s), or by a larger `pace` for a source that needs it.
  - HTTP errors raise and are **not** cached.
  - It sends a User-Agent with the repo URL (Wikimedia asks for this). It counts `requests_made`.
- `scripts/destinations/sources.py` (new), one function per source, plus dataclasses `WikiPlace`, `Airport`, `Station`:
  - `wiki_place` (Wikipedia REST summary → canonical title and coordinates);
  - `pageviews_last_12_months` (Wikimedia, user views);
  - `daily_weather` (Open-Meteo archive, `CLIMATE_YEARS = (2020, 2024)`, 3 daily variables, `OPEN_METEO_PACE = 4.0` s, which keeps within its 600/min and 10,000/day weighted limits);
  - `place_counts` (Geoapify Places, 9 groups in `PLACE_GROUPS`, each a category list, radius and limit; at most 29 credits per place);
  - `airports` (OurAirports, India + IATA + scheduled service);
  - `stations` (datameet stations + schedules → number of distinct trains per station).
  - The module docstring records each source's terms.
- `scripts/destinations/rules.py` (new), pure functions with named thresholds:
  - `monthly_climate()`: averages temperatures by month; sums rain within each month-year, then averages.
  - `best_months()`: high 15–34 °C and rain under 150 mm; fallback to the 3 least-bad months.
  - `avoid_tags()`: crowds if crowd ≥ 4; long drives if the road from the airport is ≥ 120 km; heat if the hottest month's high is ≥ 37 °C; cold if the coldest month's low is ≤ 3 °C; rain if the wettest month has ≥ 600 mm.
  - `nearest_airport()`; `best_station()`: the **busiest** station with ≥ 5 trains within 60 km, not the nearest halt.
  - `crowd_levels()`: page-view quintiles 1–5.
  - `settings()`: beach ≥ 2 beaches; hills if elevation ≥ 1,000 m, or ≥ 500 m with ≥ 5 peaks; forest if ≥ 10 forests or ≥ 2 parks; desert if yearly rain < 400 mm; heritage ≥ 5 sites; city if restaurants and places of worship both hit 100; **backwaters only via override**.
  - `interests()`, `moods()` (never empty; falls back to calm).
- `scripts/destinations/build.py` (new):
  - The `Fetcher` protocol (real or fake); `Override` (`column`, `column+`, `column-`); `Evidence`.
  - `read_overrides()` rejects unknown ids or columns and missing reasons.
  - `build()`: locate → apply lat/lon overrides → fetch → rules, with **staged overrides** (location first; then settings, crowd and airport, so later rules see them; an airport override re-measures the drive from that airport; then everything else) → validate every row with the strict `Destination` model. All invalid rows are reported in one error.
  - `write_csv()`, `changes()` (diff against the previous CSV), `report()` (writes `build_report.md`).
- `scripts/build_destinations.py` (new): the CLI. `LiveFetcher`; `truststore.inject_into_ssl()`; reads `GEOAPIFY_KEY` from secrets (never printed). Options `--offline`, `--dry-run`, `--only <id>` (one place, prints the report, writes nothing). It prints the number of network requests made.
- `planner/data/sources/seeds.csv` (new): **40** places with their Wikipedia articles (the 39 from the draft **plus Kumarakom**, for a second backwaters option). Titles used: district articles for North/South Goa and Wayanad; Madikeri for Coorg; Mysore, Pondicherry, Mamallapuram, Swaraj Island (Havelock), Alibag.
- `planner/data/sources/price_estimates.csv` (new): the hand estimates from the draft CSV plus Kumarakom (2,000 / 5,500 / 15,000 / 1,400), with a `basis` column.
- `planner/data/sources/overrides.csv` (new), 3 rows: havelock `road_access=false` (island); alappuzha and kumarakom `settings+ backwaters` (no map category for backwaters).
- `.gitignore`: `planner/data/sources/cache/`.
- `planner/data/README.md`: `destinations.csv` is now **generated, don't edit by hand**; a table of the `sources/` inputs; how to change a row (fix a rule, or add an override); OSM attribution.
- `tests/test_databuild.py` (new), 23 tests, all offline:
  - http: fetch once and hide the key; the cache ignores which key was used; offline never calls the network; errors aren't cached;
  - climate: the monthly averaging maths; best months excludes hot and monsoon months; the fallback; avoid tags;
  - getting there: nearest airport and road distance; the busiest station over the nearest halt; none in range;
  - crowd quintiles; the settings, interests and moods rules;
  - the whole build on a `FakeFetcher`: valid rows with evidence; an early override feeds later rules; late overrides replace, add and remove; an airport override re-measures distance; all invalid rows in one error; missing prices and bad overrides fail early; the CSV round-trips and the change report works;
  - the real input files are consistent.

**Verification**
`uv run pytest -q` → **163 passed, 2 skipped**. No network calls were made.

**Status of `destinations.csv`**
Still the hand draft until the first real build run replaces it.

**Approval needed before the first run**
See the API list given to the user. Plan: `--only gokarna --dry-run` first (≈ 14 requests), then the full build.

---

## 2026-10-12: First real build run (Gokarna only), and three rule fixes

**Approved by the user**
"go ahead with the single place test run".

**Run 1**: `uv run python -m scripts.build_destinations --only gokarna --dry-run` → **15 network requests**, nothing written.
- Result: settings beach (21 beaches); moods calm, adventurous, romantic; interests food (85 restaurants), temples (41 places of worship), **wildlife**, water sports, photography; best months 1–4, 11, 12 (October has ≥150 mm of rain); avoid long drives (GOI is about 138 km by road) and rain (3,248 mm a year); crowd level 1 (meaningless with a single place); **station KAWR (Karwar)**.
- Three rules were wrong:
  1. **Station:** an offline look at the cached datameet data showed every Konkan-line station within 60 km with 43–45 trains (GOK 44 at 6.6 km … KAWR 45 at 33.6 km). The schedules list every station a train *passes*, so "busiest" was decided by noise. An earlier message said Karwar was 55 km away; it is 33.6 km.
  2. **Wildlife:** one protected area within 40 km made Gokarna "wildlife". Too loose.
  3. **Spiritual:** 41 places of worship was under the threshold of 60, yet Wikipedia's opening line calls Gokarna "a historical temple town". Counting buildings is also misleading the other way (Goa's churches).

**Changes**
- `rules.best_station()`: of the stations within 60 km with ≥ 5 trains, keep those with at least `NEARLY_BUSIEST` = 80% of the top count, and take **the nearest** of them. The docstring has the Gokarna example.
- `sources.PLACE_GROUPS["parks"]` radius 40 km → **20 km**. That changes the cache key, so it re-fetches once per place.
- `sources.WikiPlace.extract` (new field): the article's opening paragraph.
- `rules.is_spiritual()`: `SPIRITUAL_WORDS` (`pilgrim*`, holy, holiest, sacred, temple town, spiritual, `monaster*`, as whole words) found in Wikipedia's description or extract, **or** ≥ 100 places of worship (`WORSHIP_FOR_SPIRITUAL` raised from 60). `moods()` takes `wiki_text`.
- `build.py`: `Evidence.wiki_text`; the report adds "Spiritual: Wikipedia says "…"" when the text matched.
- Tests: `test_best_station_takes_the_nearest_of_the_busy_ones` (the GOK and KAWR case), `test_spiritual_from_wikipedia_text_or_very_dense_temples`. The mood test now uses worship=100.
- A Python-in-heredoc edit turned `\b` into real backspace bytes (0x08) in the regex again, the same trap as Step 6. Fixed with a script file that replaces `chr(8)`, and checked that no source file contains 0x08 (only `.pyc` binaries do). **Lesson: write regexes and escapes with the Edit tool or a script file, never inside heredoc Python strings.**

**Verification**
- `uv run pytest -q` → **165 passed, 2 skipped**.
- **Run 2** (same command) → **1 network request** (the new park radius); everything else from the cache. Gokarna now: **station GOK (Gokarna Road, 44 trains)**; parks 0, so no wildlife; **spiritual (Wikipedia says "temple town")**; interests food, temples, water sports, photography. Every other value is unchanged.

**Next step**
The full build: about 465 more requests (39 places × ~12, plus nothing for the already-cached airport and station files), within the limits listed in the previous entry.

---

## 2026-10-21: Phase 4 Step 1, full destination build run (by Claude); Gemini key now paid

**Goal**
Run the full build approved by the user ("continue with the full build") and replace the hand-drafted `destinations.csv` with generated rows. The user also reported that **the Gemini API key was replaced with a paid key**, and that dev still uses `gemini-3.5-flash-lite` only. This session made no LLM calls.

**Changes**
- `planner/data/destinations.csv`: **regenerated** by `uv run python -m scripts.build_destinations`, 40 rows (the 39 drafted places plus Kumarakom). The hand draft was saved outside the repo before overwriting (it was never committed); its prices live on in `sources/price_estimates.csv`.
- `planner/data/sources/build_report.md` (new, generated): the evidence and result for every row.
- `scripts/destinations/sources.py`: new `stopping_trains(schedule)`. It counts a train at a station only when `arrival != departure`. `stations()` uses it.
  - Pass-through rows have equal times; Rangapani had 121 such rows and 2 real stops.
  - A terminus has `"None"` on one side, so it still counts (Shimla, Puducherry, Kathgodam).
- `scripts/destinations/rules.py`: `best_station()` is now **the nearest station within 60 km with at least `MIN_TRAINS` = 10 stopping trains**. It was 5, and `NEARLY_BUSIEST` is removed.
  - The old "nearly the busiest" rule sent travellers to far junctions: Varkala → Kollam, Lonavala → Pune, Alappuzha → Kayamkulam, Agra → Tundla, Darjeeling → Rangapani.
  - Before choosing, the old rule, "nearest with ≥10", "≥20" and "≥30" were compared offline on all 40 places. "Nearest with ≥10" gave the most sensible picks.
- `tests/test_databuild.py`: `sources` is imported. `test_best_station_prefers_busy_over_nearest` is renamed `test_best_station_skips_a_halt_with_too_few_trains`. The Gokarna test is replaced by `test_best_station_takes_the_town_station_over_a_busier_junction` (Varkala vs Kollam), and `test_stopping_trains_ignores_trains_that_pass_through` is new.
- `planner/data/sources/overrides.csv`: **18 new rows**, each with a reason.
  - kasol lat/lon 32.010, 77.315: its Wikipedia article has no coordinates.
  - rann-of-kutch lat/lon moved to **Dhordo** (23.758, 69.511, from the Geoapify geocoder), plus `settings+ desert`. Wikipedia's point is in the middle of the salt marsh, where every map count was 0. ERA5 2020–2024 rain there is 512 mm, above the 400 mm desert rule.
  - jim-corbett and kaziranga `settings+ forest`: OSM draws each park as one protected area.
  - khajuraho `settings+ heritage`, `interests+ history`.
  - amritsar `settings+ city|heritage`, `interests+ history`: OSM is sparse there.
  - Stations: darjeeling NJP, varanasi BSB, khajuraho KURJ, mahabaleshwar STR.
  - kaziranga airport JRH: the nearest, Itanagar, is across the Brahmaputra.
  - Crowd levels: north-goa 5, south-goa 4, coorg 3. Their page views come from district or town articles, not "Goa" or "Coorg".
  - kumarakom `settings- beach`: it's on a lake.

**Verification**
- Dry run 1 stopped: `kasol: Wikipedia has no coordinates`. A check of all 40 seeds (22 requests, Wikipedia) found that only Kasol lacked them.
- Dry run 2 stopped on 5 invalid rows, all `settings` empty (plus `interests` for the Rann): jim-corbett, rann-of-kutch, khajuraho, amritsar, kaziranga. The cause was map data, not code; they are fixed by the overrides above.
- Dhordo lookups: Wikipedia (1 request, no coordinates), then the Geoapify geocoder (1 request).
- Dry run 3 passed and made 10 network requests (the Rann's new location). The later runs made **0**, everything coming from the cache. The two failed runs didn't print their request counts; the whole session stayed within the ~465 estimated for the build.
- The first real write failed with `PermissionError` on `destinations.csv`. Something briefly held the file (it was not read-only or locked when checked); a retry wrote 40 rows.
- `uv run pytest -q` → **166 passed, 2 skipped** (both before and after the CSV was written).

**Issues found** (open issue 11; all open, for the user's review)
1. **Thresholds equal to the query limit.** The `worship` and `food` groups are capped at 100 results. `WORSHIP_FOR_SPIRITUAL` = 100 and `CITY_*` = 100 therefore fire for every town where the query fills up. Goa, Varkala, Alappuzha, Kumarakom, Puducherry, Jaipur, Agra and Mysuru come out "spiritual", and Varkala, Alappuzha and McLeod Ganj come out "city". Fix: raise the limits (more Geoapify credits), or drop the count path and rely on the Wikipedia wording.
2. **Moods are too broad.** "Adventurous" is on 37 of 40 rows and "calm" on 30 (any park → wildlife, 3 peaks → trekking), and "romantic" is on every hill or beach place, so moods hardly separate destinations for the scorer.
3. **Heritage is undercounted.** Mysuru, Varanasi and Jaisalmer get no `heritage` setting: Geoapify's `heritage` category relies on OSM heritage tags. Fix: add `building.historic`, `tourism.sights.ruines` and `tourism.sights.memorial` (needs about 40 Geoapify requests), or add overrides.
4. **Best months.** Winter is excluded in the high hills because highs fall below 15 °C (Darjeeling only 3–4, Gangtok only 11–12). Mysuru gets 6 and 9, Hampi 6, 8 and 9, and Puducherry 7–9.
5. **Odd settings.** Alappuzha beach|forest|city; Puducherry forest; Rishikesh not hills (360 m, no peaks within 20 km).
6. **Stations to check.**
   - Manali BJPL (57 km, narrow gauge): probably better as none.
   - McLeod Ganj NGRT (narrow gauge): the draft had Pathankot.
   - Gokarna KT, Kumta: Gokarna Road has fewer than 10 stopping trains in the 2016 data.
   - Alibaug ROHA: the draft had Pen.
7. The datameet railway data dates from about 2016 (known from the research entry), so newer trains and stations (e.g. Yog Nagari Rishikesh) are missing.

**Decisions**
- Rows that were simply wrong were fixed with overrides (the build's own error message says to). Systemic problems (issues 1–4) are recorded and not patched one row at a time: they need rule changes, and two need more API calls.
- The station rule was changed in code, because the fault was in how trains were counted, not in any one row.

**Next steps**
1. The user reviews `planner/data/sources/build_report.md`, and decides on issues 1–4 (any more Geoapify calls need approval first).
2. Commit Phase 4 Step 1 on `dev`.
3. Step 2: the Neon tables and `scripts/load_destinations.py` (writes to the Neon `dev` branch).

---

## 2026-10-21: Destination data problems 1–4 fixed (by Claude)

**Goal**
The user: "Lets fix problems 1-4 first then move on". The four problems are from the previous entry: thresholds equal to the query limit, moods too broad, heritage undercounted, and best months.

**Changes**
- `scripts/destinations/sources.py`
  - `PLACE_GROUPS["food"]`: limit 100 → **500** (Geoapify's maximum), so restaurant counts can tell a city from a busy town.
  - `PLACE_GROUPS["heritage"]`: adds `building.historic` and `tourism.sights.ruines`. Geoapify's `heritage` category needs an OSM `heritage=*` tag, which few Indian sites have: Mysuru had 1.
  - New `NAMED_ONLY = {"heritage"}`: `place_counts()` counts only named features in that group. `building.historic` returned many unnamed houses (Kumarakom: 11 of its 19).
- `scripts/destinations/rules.py`
  - **City:** `CITY_RESTAURANTS` 100 → **150**. `CITY_WORSHIP` is removed: a full page of 100 places of worship said nothing. The comment records the spread (Jaipur 185, Varkala 125).
  - **Heritage:** `HERITAGE_FOR_HERITAGE` 5 → **4** named sites. `HERITAGE_FOR_HISTORY` is removed: the `history` interest now follows the `heritage` setting, so a heritage override also brings the interest.
  - **Spiritual:** `is_spiritual(wiki_text)` uses Wikipedia's wording only. `WORSHIP_FOR_SPIRITUAL` is removed; at the limit of 100 it made Goa, Jaipur and Agra spiritual. `ashram\w*` is added to `SPIRITUAL_WORDS`.
  - **Moods:** `moods(counts, settings, crowd, wiki_text, elevation_m)`; the interests argument is gone.
    - *Calm*: crowd ≤ 3, no `city` setting, and fewer than 10 bars. Before, any nature place counted as calm.
    - *Adventurous*: a desert, or ≥ `PEAKS_FOR_ADVENTURE` = 10 peaks, or elevation ≥ `HIGH_ALTITUDE_M` = 2,500 m, or `ADVENTURE_WORDS` in Wikipedia's text (national park, tiger reserve, trek, raft, paraglid, safari, scuba). Before, one park within 20 km, 3 peaks or any beach was enough.
    - Romantic, social and the "never empty" fallback are unchanged.
  - **Nightlife:** `BARS_FOR_NIGHTLIFE` 8 → **10**. Resort bars alone reach 7–9 (Kumarakom, Varkala); real nightlife starts around 13.
  - **Best months:** `PLEASANT_TMAX` low end 15 → **12 °C**, so a crisp hill winter counts. Darjeeling gains November, Kasol, McLeod Ganj and Nainital gain winter months, and Leh gains May.
- `scripts/destinations/build.py`: the `moods()` call passes `ev.elevation_m`.
- `planner/data/sources/overrides.csv`
  - Removed the khajuraho and amritsar `interests+ history` rows (now redundant).
  - Added 11 rows, each with a reason:
    - varanasi `settings+ heritage` (only 3 named sites in OSM);
    - kumarakom and varkala `settings- heritage` (their named matches are mosques, family homes, a childcare centre and a shop);
    - mcleodganj `settings- city` (its count includes Dharamshala's restaurants);
    - amritsar, mcleodganj and leh `moods+ spiritual` (Golden Temple, the Dalai Lama, the monasteries);
    - rishikesh `moods+ adventurous` (rafting); havelock `moods+ adventurous` (diving);
    - gangtok `best_months` 3|4|5|10|11|12 (the ERA5 cell gives 270–580 mm for Mar–May and Oct);
    - udaipur `moods+ romantic` ("City of Lakes").
- `tests/test_databuild.py`
  - Settings, interests and moods tests rewritten for the new rules, including "a beach alone isn't an adventure" and "resort bars don't make a place social".
  - `test_spiritual_from_wikipedia_text_or_very_dense_temples` → `test_spiritual_from_wikipedia_text_only`.
  - New `test_best_months_include_a_crisp_hill_winter` and `test_place_counts_count_only_named_heritage` (a fake HTTP object).
- `planner/data/destinations.csv` and `sources/build_report.md`: regenerated.

**Verification**
- `--only mysuru` with the new queries → 2 network requests; heritage 1 → 9 (4 named), food 100 → 158.
- Full dry run → **78 network requests** (Geoapify: 39 places × the 2 changed groups). Under the 3,000 daily credits.
- Named and unnamed heritage counts and restaurant spreads were checked offline from the cache, to choose the thresholds. The final dry run and the real build made **0** requests.
- `uv run pytest -q` → **168 passed, 2 skipped**.
- Tag spread across the 40 rows, before → after:

| Tag | Before | After |
| --- | --- | --- |
| adventurous | 37 | 15 |
| calm | 30 | 22 |
| spiritual | 15 | 8 |
| social | 12 | 9 |
| romantic | 27 | 28 |
| city | 11 | 9 |
| heritage | 13 | 17 |

**Decisions**
- **Romantic was left as it is.** It is still on most hill and beach places, which matches how Indian couples' trips actually go, so the scorer's other signals (settings, interests, crowd) will separate them.
- Darjeeling stays at 3|4|11. ERA5 gives it 171 mm in October and 244 mm in May; that is plausible, so no override.
- Hampi (6, 8, 9), Mysuru (6, 9) and Puducherry (7–9) keep their monsoon-season months. Their rain is genuinely light then, and they pass the stated rule, so the rule's answer stands.

**Issues found**
Open issue 11 is narrowed to what is left:
- odd settings (Alappuzha beach and forest, Puducherry forest, Rishikesh not hills);
- stations to check (Manali BJPL, McLeod Ganj NGRT, Gokarna KT, Alibaug ROHA);
- the 2016-era railway data.

**Next steps**
1. The user skims `planner/data/sources/build_report.md`.
2. Commit Phase 4 Step 1 on `dev`.
3. Step 2: the Neon tables and `scripts/load_destinations.py`.

---

## 2026-10-21: Step 1 committed; Phase 4 Step 2, Neon tables and loader (written by Claude; blocked on the Neon password)

**Goal**
The user: "yes commit and move on to step 2". Commit Step 1, then copy `destinations.csv` and `origins.csv` into Neon tables, as LLD.md "Database schema" describes.

**Changes**
- Commit **`98395b9`** "Phase 4 step 1: destination reference data and build script" on `dev`: 25 files. The staged diff was scanned for key shapes before committing (no matches), and `sources/cache/` stays ignored. **Not pushed.**
- `scripts/load_destinations.py` (new):
  - `SCHEMA` holds LLD.md's `destinations` and `origins` tables, **plus `road_access boolean not null default true` and `aliases text[] not null default '{}'`**, the two columns added in Step 1. It uses `create table if not exists`, so it is safe to re-run, but a later column change needs its own `alter table`.
  - `destination_row()` and `origin_row()` are `model_dump()`; psycopg sends Python lists as arrays.
  - `_upsert_sql()`: `insert … on conflict (key) do update` on every column except the key.
  - `_sync()`: upserts every row, then `delete … where key <> all(%s)` removes rows no longer in the CSV.
  - `load(conn, …)`: creates the tables and syncs both, **without committing**.
  - `main()`: validates the CSVs through `planner.reference` before connecting, and runs everything in **one transaction**. `--dry-run` raises `psycopg.Rollback`. It uses `prepare_threshold=None`, which really disables prepared statements for PgBouncer.
- `tests/test_load_destinations.py` (new):
  - 3 offline tests: the row keys equal the table's columns, parsed from `SCHEMA`, so the model and the table can't drift apart; Havelock's row has lists, ints, `None` and `False`; the exact upsert SQL.
  - 1 Neon test (`RUN_INTEGRATION=1`), inside a transaction that rolls back. It adds a stale row and checks that `load()` deletes it; checks the row counts and Havelock's arrays, NULL station and `false` road access; and checks that a second load deletes nothing.

**Verification**
- `uv run pytest -q tests/test_load_destinations.py` → 3 passed, 1 skipped.
- `RUN_INTEGRATION=1 uv run pytest -q tests/test_load_destinations.py` → **failed to connect**: `password authentication failed for user 'neondb_owner'` on the `-pooler` endpoint. The same `DATABASE_URL` worked in Phase 2, so the Neon password has most likely been reset since. Nothing was written to Neon.

**Issues found**
- Open issue 12: the Neon password in the local `DATABASE_URL` is rejected (open, the user updates it).
- Open issue 13: `planner/db.py`'s `prepare_threshold: 0` comment is wrong (open, low priority).

**Next steps**
1. The user copies the current connection string for the Neon **`dev`** branch (pooled) from the Neon console into `DATABASE_URL` in `.streamlit/secrets.toml`.
2. Re-run `RUN_INTEGRATION=1 uv run pytest tests/test_load_destinations.py`, then `uv run python -m scripts.load_destinations --dry-run`, then the real load.
3. Commit Step 2; then Step 3, `planner/scoring.py`.

---
## 2026-10-22: Phase 4 Step 2 loaded into Neon `dev` and committed (by Claude)

**Goal**
The user pasted the new `DATABASE_URL` into `.streamlit/secrets.toml`. Run the Neon checks, load the tables, and commit Step 2.

**Changes**
- Neon `dev` branch: `destinations` and `origins` tables created and filled (40 and 20 rows).
- Commit on `dev`: `scripts/load_destinations.py`, `tests/test_load_destinations.py`, this file. No code changes since the previous entry.

**Decisions**
- Only the Neon `dev` branch was loaded. The deployed app on Neon `main` doesn't read these tables yet; load `main` (with its own connection string) when Phase 4 is merged.

**Verification**
- `RUN_INTEGRATION=1 uv run pytest tests/test_load_destinations.py -q` → **4 passed** (the Neon test rolls back, so it left nothing behind).
- `uv run python -m scripts.load_destinations --dry-run` → destinations 40 upserted, 0 deleted; origins 20 upserted, 0 deleted; rolled back.
- `uv run python -m scripts.load_destinations` → same counts, **committed**.
- A read-back query: `(40, 20)` rows; `havelock` = `['beach']`, moods calm/romantic/adventurous, station NULL, road_access false; `varanasi` = city/heritage, social/spiritual, `BSB`, true. They match the CSV.
- `uv run pytest -q` → 171 passed, 3 skipped.

**Issues found**
- Open issue 12 fixed (new connection string).

**Next steps**
1. Phase 4 Step 3: `planner/scoring.py` (`score_destination()`, `rank()`), pure functions with offline tests.
2. Push `dev` when the user asks (`git -c http.sslBackend=schannel push`).

---
## 2026-10-22: Phase 4 Step 3, `planner/scoring.py` (written by Claude)

**Goal**
The user: "move on to step 3". Rank destinations against `Preferences` with LLD.md's fixed formula, `0.35 S + 0.25 M + 0.20 I + 0.10 T + 0.10 C - 0.20 A`.

**Changes**
- `planner/models.py`: new `Candidate` model (from LLD.md "State"): `dest_id`, `name`, `score`, `floor_inr`, `typical_inr`, `reason`. The prices and reason default to `0`/`""` because later nodes fill them (feasibility, shortlist).
- `planner/scoring.py` (new), no LLM, network or database:
  - The weights as named constants (`W_SETTING` … `W_AVOID`), and `NEUTRAL = 0.5`.
  - `match()`: share of the wanted tags the place has; 0.5 if the user wanted none.
  - `season_fit()`: 1 in a best month, 0.5 a month either side (wraps December–January), else 0.
  - `crowd_fit()`: `1 - (crowd_level - 1) / 4` if the user avoids crowds, else 0.5.
  - `avoid_hits()`: the user's avoid tags found in `tags_avoid`, **except `heat` and `rain` in a best month** (see Decisions).
  - `terms()` returns each term separately, for tests and debugging; `score_destination()` is the weighted sum.
  - `rank(prefs, month, rows, k=10)` → `Candidate`s, best first, **ties broken by id**.
- `tests/test_scoring.py` (new, 13 tests): each term, the weighted sum worked out by hand, empty preferences, `k` and order, ties whatever the input order, and the real `destinations.csv` (hill and beach requests return hill and beach places).
- `Docs/LLD.md` "Discovery scoring": the A row and the `rank()` code now match the code.

**Decisions**
- **`rank()` takes `Destination` objects, not dicts** as in the LLD sketch. They are validated already (from `planner.reference` or a Neon row through `Destination.model_validate`), so a missing or misspelled column fails loudly instead of scoring 0.
- **`heat` and `rain` don't count as avoid hits in a best month.** `tags_avoid` is built from the worst month of the year (hottest high ≥ 37 °C, wettest month ≥ 600 mm), and a best month is by definition neither (high ≤ 34 °C, rain < 150 mm). Without this, Goa in December would lose 0.20 for its July monsoon. `cold`, `crowds` and `long drives` still count all year (a hill month can be pleasant by day with freezing nights). This differs from LLD.md, which is now updated.
- **Ties broken by id**, so the shortlist doesn't depend on the order a database query returns rows in. Note: scores tie often (many places get 0.95 for a full match in season), so the tie-break is alphabetical for now. If that shows on the shortlist, a better tie-break (for example the quieter place first) is a tuning choice for the user.
- The weights are unchanged from LLD.md.

**Verification**
- `uv run pytest -q tests/test_scoring.py` → 13 passed. One first draft of the real-table test was wrong: it expected 5 beach places for beach + social + nightlife, but only 3 exist (both Goas and Puducherry); places 4–5 are cities that match on mood and interest, which is correct. The test now checks the top 3.
- A scratch script ranked 5 sample profiles on the real table: hills/calm/trekking in May → Gangtok, Kasol, Lonavala, Mahabaleshwar, Nainital; heritage/spiritual/temples in January → Amritsar, Hampi, Mahabaleshwar, Varanasi; forest/adventurous/wildlife in February avoiding crowds → Ranthambore, Jim Corbett, Kaziranga, Munnar; beach/romantic in July avoiding rain → Puducherry first (in season), monsoon beaches after. All sensible.
- `uv run pytest -q` → **184 passed, 3 skipped**.

**Issues found**
- Frequent ties at the top (see Decisions). Open, for tuning once the shortlist is visible.

**Next steps**
1. Commit Step 3 when the user agrees.
2. Step 4: `planner/pricing.py` (`distance_km()`, fare estimates, `cost_floor()`, `daily_spend_items()`).

---
## 2026-10-22: Step 3 committed; Phase 4 Step 4, `planner/pricing.py` (written by Claude)

**Goal**
The user: "yes commit and move on to step 4". Commit Step 3, then estimate trip costs from the reference tables with no API calls (LLD.md "Feasibility and cost floor").

**Changes**
- Commit **`58509e4`** "Phase 4 step 3: destination scoring and ranking" on `dev` (staged diff scanned for keys: none). Not pushed.
- `planner/models.py`: new `PricedItem` (LLD.md "State"): `kind`, `label`, `day`, `amount_inr`, `source`, `fetched_at`, `is_estimate`, `url`.
- `planner/pricing.py` (new):
  - `distance_km(origin, dest)`: straight line; ground fares multiply by `ROUTE_FACTOR` (1.3).
  - `modes_available()`: flight only if ≥ 200 km and the airports differ; train only if the destination has a `station_code`; bus only with `road_access` and ≤ 1,000 road km.
  - `round_trip_estimate(mode, km, travellers, band)`: flights from `flight_bands.csv`; trains and buses at per-km fare × route km, never below the minimum fare; × 2 ways × travellers.
  - `Estimate` (mode, transport, stay, spend, `total`) and `estimate(trip, origin, dest, band)`: the cheapest allowed mode, rooms = `ceil(adults / 2)`, stay = nights × rooms × hotel band, spend = (nights + 1) × travellers × daily spend. **Returns `None` if no allowed mode reaches the place.**
  - `cost_floor()` = the budget-band total, or `None`.
  - `daily_spend_items()`: a food and a local-transport `PricedItem` for each of the nights + 1 days, all `source="estimate"`.
- `tests/test_pricing.py` (new, 12 tests): hand-worked fares, minimum fares, inclusive flight bands, `modes_available()` cases (Havelock flight only, Kochi→Alappuzha no flight, Mumbai→Lonavala no flight, Delhi→Varkala no bus), the floor formula by hand with 3 adults + 1 child, cheapest-mode choice, typical > floor, unreachable = `None`, missing fields raise, unknown children = 0, the daily items add up, and **all 800 origin × destination pairs are reachable** with every mode allowed.
- `Docs/LLD.md` "Feasibility and cost floor": code sketch updated and a table of the extra rules below.

**Decisions** (all also in LLD.md)
- **Mode limits** (200 km flight minimum, same-airport rule, no-station and no-road rules, 1,000 km bus maximum). Without them the floor could be a flight to Lonavala from Mumbai or a bus to the Andamans.
- **Unreachable returns `None`, not a price.** Feasibility will drop it rather than show a made-up fare.
- **The band sets the travel class**: budget = sleeper / ordinary bus, mid = 3A / AC sleeper, upscale = 2A / AC sleeper; flights economy in every band. LLD.md changed only the hotel for `typical_inr`; this makes "typical" a believable trip. The user may prefer LLD.md's version.
- **Children pay full fare**: a slightly high floor is safer than a low one.
- **Daily spend split 60/40** into food and local transport. The split is an assumption, used only to show two lines.
- Functions take `Origin` and `Destination` objects, as in Step 3.

**Verification**
- `uv run pytest -q tests/test_pricing.py` → 12 passed.
- A scratch script priced 7 real trips, 2 adults, 3 nights, all modes (floor / typical): Mumbai→North Goa ₹17,569 / ₹26,780 (train); Delhi→Manali ₹15,950 / ₹25,131 (train); Bengaluru→Coorg ₹17,709 / ₹27,800 (bus); Kolkata→Darjeeling ₹15,392 / ₹24,959 (train); Delhi→Havelock ₹55,400 / ₹67,400 (flight); Mumbai→Leh ₹42,500 / ₹50,000 (flight); Chennai→Puducherry ₹14,700 / ₹23,200. These look believable.
- `uv run pytest -q` → **196 passed, 3 skipped**.

**Issues found**
- The last leg from the station or airport to the destination isn't priced (not in the reference data). Floors are a little low for remote places such as Manali, whose station BJPL is itself questionable (open issue 11). Open, low priority.

**Next steps**
1. Commit Step 4 when the user agrees.
2. Step 5: `scorer` and `feasibility` nodes, matching the origin city, and the "nothing fits the budget" path back to constraints.

---
## 2026-10-22: Step 4 committed; Phase 4 Step 5, scorer and feasibility nodes (written by Claude)

**Goal**
The user: "yes commit and move on to step 5". Commit Step 4, then wire scoring and pricing into the graph: the `scorer` and `feasibility` nodes, matching the origin city, and the "nothing fits the budget" path back to constraints.

**Changes**
- Commit **`f19a908`** "Phase 4 step 4: trip cost estimates from the reference tables" on `dev` (staged diff scanned for keys: none). Not pushed.
- `planner/graph/nodes/scorer.py` (new): `make_scorer(destinations)`; ranks every destination for the trip's start month and keeps `CANDIDATES = 10`.
- `planner/graph/nodes/feasibility.py` (new): `make_feasibility(destinations, origins)`. Prices each candidate in score order and keeps up to `SHORTLIST_SIZE = 5` whose floor fits the budget, each with `floor_inr` and `typical_inr` (mid band). If none fits: `candidates=[]`, `phase="constraints"`, and `shortfall = {budget_inr, cheapest_name, cheapest_floor_inr}` (name and floor `None` when nothing is reachable by the chosen modes). An unknown origin (only possible for an old saved trip) sends the trip back to constraints with a problem. `unknown_origin_problem()` builds the message listing the 20 cities.
- `planner/graph/nodes/constraints.py`: new `check_origin()`: a known alias is stored as the canonical city ("bangalore" → "Bengaluru"); a city not in `origins` is dropped with a `trip_problems` entry. `make_constraints()` takes `origins` (default `reference.origins`). Every run now also returns `shortfall: None`, the same way `trip_problems` is rewritten.
- `planner/graph/nodes/chat.py`: `shortfall_note()`; in the constraints phase, after the edit-turn and problem cases, a shortfall tells the model the budget, the cheapest place and its floor (it may name that one place, since the number comes from our tables), and to suggest a bigger budget, fewer nights or another mode. With nothing reachable, it suggests another way to travel.
- `planner/graph/nodes/orchestrator.py`: `after_feasibility()` → `"shortlist"` if candidates, else `"chat"`.
- `planner/graph/state.py`: `shortfall` key (not in LLD.md before; now added there).
- `planner/graph/build.py`: `scorer` and `feasibility` nodes; `AFTER_CONSTRAINTS_MAP["scorer"] = "scorer"`; edge scorer → feasibility; new `AFTER_FEASIBILITY_MAP` with `"shortlist": "chat"` until Step 6. `build_graph()` takes keyword-only `destinations` and `origins` functions, defaulting to the CSV readers.
- `planner/db.py`: `read_destinations(conn)`, `read_origins(conn)` (validated through the same models; **an empty table raises**), and `load_destinations()` / `load_origins()` cached with `st.cache_data(ttl=3600)`.
- `app.py`: `build_graph(..., destinations=load_destinations, origins=load_origins)`, so the app reads Neon as LLD.md says.
- `planner/reference.py`: `find_origin(name, rows=None)` can search given rows.
- `tests/test_selection_nodes.py` (new, 15 tests): scorer count, order and month; feasibility order, prices, budget cut, the shortfall and its cheapest floor, unreachable, unknown origin; `after_feasibility`; `check_origin` alias and unknown city; both chat shortfall prompts; the route map; a full graph run (budget ₹1,000 → shortfall → "make it 80k" → shortlist); and a Neon test (`RUN_INTEGRATION=1`) that the Neon rows equal the CSV rows.
- `Docs/LLD.md`: state (`shortfall`), node table (constraints, chat, feasibility), and a note on how the reference rows are injected.

**Decisions**
- **Rows are injected as functions** (`destinations`, `origins`) instead of the nodes opening Neon themselves. The app reads Neon; tests read the CSVs, which hold the same rows (the Neon test checks this). Same dependency-injection pattern as the model and the clock.
- **The origin is checked in the constraints node**, through the existing `trip_problems` path, so the user is told at once rather than after scoring. No nearest-city guess: every price starts from the origin.
- **`shortfall` is its own state key**, not a `trip_problems` entry: it isn't something the user said wrong, and chat needs a different instruction (suggest changes, may name one place).
- **An empty Neon table raises** rather than returning no rows, which would look like "nothing fits your budget".
- Until Step 6, a successful shortlist goes to `chat`, whose selection-phase prompt is unchanged (summarise, don't name destinations).

**Verification**
- `RUN_INTEGRATION=1 uv run pytest -q tests/test_selection_nodes.py` → **15 passed** (includes the Neon read; no LLM calls).
- `uv run pytest -q` → **210 passed, 4 skipped**. The Phase 3 graph tests now run through scorer and feasibility and still pass.
- Scratch script: Delhi, hills/calm/trekking, 20 Nov, 4 nights, 2 adults, ₹40,000, train or bus → Gangtok ₹21,936–36,633, Kasol ₹14,560–23,327, Lonavala ₹21,023–35,860, Mahabaleshwar ₹21,229–36,396, Nainital ₹18,611–29,800. Bengaluru, beach/romantic, 18 Dec, 3 nights, ₹50,000, any mode → Alappuzha, Alibaug, Gokarna, Havelock (₹49,400), North Goa.

**Issues found**
- **Ties now show on real shortlists.** All five in each example score 0.95, so the order and the cut to 5 are alphabetical: a Delhi hills trip gets Lonavala and Mahabaleshwar (about 1,200 km away) ahead of closer hill towns. Suggested fix for the user to decide: break ties by the cheaper floor (which mostly means closer). Open.

**Next steps**
1. The user decides the tie-break; then commit Step 5.
2. Before Phase 4 reaches `main`: run `scripts/load_destinations.py` against the Neon **main** branch, or the deployed app will fail with "relation destinations does not exist".
3. Step 6: `shortlist` node (one LLM call for every reason), `pick` node (interrupt), shortlist cards in the UI.

---
## 2026-10-22: Last leg priced from real road distances; 200 km cap (written by Claude)

**Goal**
The user, on the Step 4 gap ("the last leg from the station or airport to the destination isn't priced"): "can we use the google maps api to estimate distance", and on the Step 5 tie question: "some sort of distance cap ... such as 200 km from the base destination". Asked to clarify, the user chose **Geoapify Routing** (key already in secrets) over Google Maps, and a **cap on the last leg** (airport or station to destination), not on the distance from the home city. A 200 km cap from home was checked first: it would leave 10 of the 20 origin cities with no destinations at all (Hyderabad, Kolkata, Ahmedabad, Lucknow, Bhopal, Indore, Nagpur, Patna, Bhubaneswar, Visakhapatnam).

**Changes**
- `scripts/destinations/sources.py`: `road_km(http, key, start, end)` via Geoapify Routing (`mode=drive`). On a 400 ("No suitable edges near location") it moves both ends to the nearest street (Geoapify reverse geocoding, `nearest_street()`) and tries once more; `None` if still unroutable.
- `scripts/destinations/build.py`: the Fetcher gains `road_km()`. `station_code` is now an early column, and a station override is looked up like an airport override, so the distance is measured from the station actually used. New `ROAD_COLUMNS` (`airport_road_km`, `station_road_km`) are measured after the airport and station are settled, then overrides apply. An airport with no road is an error asking for an override. **The "long drives" avoid tag now uses the real road distance** instead of straight-line x 1.3.
- `scripts/build_destinations.py`: `LiveFetcher.road_km()`.
- `planner/models.py` `Destination`: `airport_road_km: int` (>= 0) and `station_road_km: int | None`; a validator requires `station_road_km` exactly when `station_code` is set; blanks become None but 0 stays 0.
- `planner/data/sources/overrides.csv`: Havelock `airport_road_km 70` (ferry from Port Blair); Ranthambore `airport_road_km 149` and `station_road_km 1`; Kaziranga `airport_road_km 86`. Those two park points are in the middle of the reserves, where even the nearest "street" can't be routed, so they were routed separately (3 requests) to the gateway towns where visitors stay (Sawai Madhopur, Kohora).
- `planner/data/destinations.csv` rebuilt with the two new columns. Other changes: **"long drives" added to Kodaikanal (140 km), Jim Corbett (122), Gangtok (131) and Mahabaleshwar (130)**; mountain roads are longer than the old estimate.
- `scripts/load_destinations.py`: the new columns in `create table`, plus `alter table ... add column if not exists` for the table already on Neon.
- `planner/pricing.py`: `LAST_LEG_MAX_KM = 200`; `modes_available()` rules out a flight or train whose arrival point is further than that by road. `last_leg_km()` and `last_leg_estimate()`: the bus fare for the band over the road km, return, per traveller; 10 km or less (`LOCAL_KM`) is free; a bus has no last leg. `Estimate` gains `last_leg`, included in `total`, and the mode is chosen **door to door** (fare + last leg).
- Tests: `test_pricing.py` +4 (last-leg fares, the cap, door-to-door choice, the floor includes it); `test_databuild.py` +7 (distances stored, no station means no distance, station override, unroutable airport needs an override, street snapping, still unroutable gives None, the station/distance pair); fixtures updated in `test_scoring.py`, `test_reference_data.py` and `test_databuild.py` (the fake fetcher routes at straight-line x 1.3).
- **`tests/test_app.py`: the fixture now swaps `planner.db.load_destinations`/`load_origins` for the CSV readers.** Found because an offline AppTest that reaches the selection phase had been reading the real Neon tables since Step 5; it failed once Neon lagged behind the new CSV column.
- Docs: `planner/data/README.md` (the two columns), `Docs/LLD.md` (cost floor rules table).

**Decisions**
- **Geoapify, at build time.** About 80 routes plus a few reverse-geocode lookups, once; the app makes no routing calls. The user chose it over Google Maps, which needs a new billed key.
- **The cap is per mode, not per destination.** A place whose airport is 250 km away can still be reached by train or bus; only that way in is ruled out. If no allowed mode is left, it is unreachable (`None`) as before.
- **The last leg is priced like a bus**, per traveller, by band; a mid-band trip pays the AC fare, roughly a shared taxi. No new fare table.
- **Short hops (10 km or less) cost nothing extra**: `daily_spend_inr` already includes local transport.

**Verification**
- Build: one trial place (2 requests), then the full dry run, which failed loudly on 5 places (Havelock's ferry; Bagdogra's airport point on the runway; Ranthambore and Kaziranga inside the parks). The street-snapping retry fixed Darjeeling and Gangtok; overrides fixed the rest. Final build: **10 network requests**, the rest from the cache.
- Road distances look right: North Goa 36 km from GOI and 14 from Karmali; Gokarna 154 from GOI; Manali 179 from Baijnath (the bad station in issue 11); Darjeeling 73 from IXB and from NJP. **Nothing exceeds 200 km today** (the most is Hampi, 168 from HBX), so the cap removes no destination yet.
- `RUN_INTEGRATION=1 uv run pytest tests/test_load_destinations.py` gave 4 passed; `uv run python -m scripts.load_destinations` upserted 40 + 20 rows and committed on Neon `dev`; the Neon-equals-CSV test passed.
- Sample floors (2 adults, 3 nights): Mumbai to North Goa Rs 17,969 (last leg Rs 400); Delhi to Manali Rs 16,809 (Rs 859); Kolkata to Darjeeling Rs 15,792 (Rs 400); Delhi to Havelock Rs 55,800 (Rs 400).
- `uv run pytest -q`: **221 passed, 4 skipped**.

**Issues found**
- **The cap doesn't break ties.** The Delhi hills shortlist is unchanged (Gangtok, Kasol, Lonavala, Mahabaleshwar, Nainital, all 0.95, alphabetical). Open, back to the user.
- Ferries are priced as road (Havelock's last leg is Rs 400 for two, return; real ferries cost more). Open, low priority.
- Issue 11's bad stations now show up as long last legs (Manali 179 km from Baijnath). Still open.

**Next steps**
1. The user decides the tie-break; then commit Step 5 with this work.
2. Before Phase 4 reaches `main`: load Neon **main** (`scripts/load_destinations.py` with its connection string).
3. Step 6: shortlist and pick nodes.

---
## 2026-10-22: Ties broken by the cheaper floor; Step 5 committed (written by Claude)

**Goal**
The user: "go with the cheaper floor tie-break, then commit".

**Changes**
- `planner/graph/nodes/feasibility.py`: keeps every affordable candidate, sorts by (best score, cheaper floor, id) and then cuts to `SHORTLIST_SIZE`. Before, it kept the first 5 in score order, with ties alphabetical.
- `planner/graph/nodes/scorer.py`: keeps the top 10 **plus any place tied with the 10th**, so a cheaper tied place isn't cut alphabetically before feasibility can price it.
- `tests/test_selection_nodes.py`: the scorer test allows extra tied places; the order test checks (score, floor); new `test_ties_go_to_the_cheaper_floor_not_the_alphabet` (Delhi hills: 7 places tie, Kasol and Nainital now lead) and `test_a_better_score_beats_a_cheaper_floor`.
- `Docs/LLD.md`: the scorer and feasibility rows of the node table.

**Decisions**
- Tie-break by floor, as chosen by the user. The id comes last so equal floors still give a fixed order.

**Verification**
- `uv run pytest -q`: **223 passed, 4 skipped**.
- Delhi, hills/calm/trekking, 4 nights, Rs 40,000, train or bus: was Gangtok, Kasol, Lonavala, Mahabaleshwar, Nainital (alphabetical); now **Kasol 14,560, Nainital 19,011, Lonavala 21,023, Mahabaleshwar 21,629, Gangtok 22,541**. Bengaluru, beach/romantic: now Gokarna, Varkala, Alappuzha, South Goa, North Goa (Havelock, Rs 49,800, dropped out).

**Issues found**
- **A cheaper floor isn't always a closer place.** The floor is mostly hotel and daily spend: two people's return sleeper from Delhi to Lonavala (1,163 km) is only Rs 3,023, so Lonavala (Rs 21,023) still beats Gangtok and stays third, ahead of closer Shimla (0.70, a lower score, so not in the tie). If that matters, a later option is to break ties by transport cost or distance instead. Open, for the user.

**Next steps**
1. Step 6: `shortlist` node (one LLM call for every reason), `pick` node (interrupt), shortlist cards in the UI.
2. Before Phase 4 reaches `main`: load Neon **main**.

---
## 2026-10-22: Phase 4 Step 6, shortlist reasons, Pick and the cards (written by Claude)

**Goal**
The user: "move on to step 6". The `shortlist` node (one LLM call for every reason), picking a place, shortlist cards in the UI, and "Change trip details" refreshing the shortlist.

**Changes**
- `planner/models.py`: `Reason` (`dest_id`, `reason`) and `ShortlistReasons` (`reasons: list[Reason] = []`), the LLM output shape.
- `planner/graph/nodes/shortlist.py` (new): `make_shortlist(llm, destinations)`. One `with_structured_output(ShortlistReasons, method="json_schema", include_raw=True)` call through the shared `extract()` (one retry on a bad answer). The prompt gives the preferences and each place's id, name, state and tags, and says **never mention prices, costs, hotels or dates**. Reasons are matched by `dest_id`: unknown ids are ignored, missing or blank ones get `fallback_reason()` (built from the matching tags), long ones are trimmed to 180 characters at a word. Order, scores and prices are never touched. Also returns `selected: None`, so a new shortlist clears an earlier pick.
- `planner/graph/nodes/chat.py`:
  - `wait_for_user` accepts `{"action": "pick", "dest_id": ...}` (`PICK`): only in the selection phase and only for a place on the current shortlist (else `ValueError`, like any bad resume value). It sets `selected`, `phase="planning"`, and adds "Let's go with X." (`pick_text()`) as the user's message.
  - `build_prompt`: in the selection phase with candidates, the model gets each name and reason, introduces the shortlist (or answers a question about it), may talk about these places only, and doesn't state prices. In the planning phase it names the picked place (`picked_candidate()`) and says the day-by-day plan is the next step, without inventing one.
- `planner/graph/build.py`: the `shortlist` node; `AFTER_FEASIBILITY_MAP["shortlist"] = "shortlist"`; edge shortlist → chat.
- `ui/shortlist.py` (new, with `ui/__init__.py`): `render(candidates)` draws a bordered card per place (name, reason, "About Rs floor – Rs typical for the whole trip (estimate, budget to mid-range)", and a "Pick <name>" button) and returns the clicked one; `format_inr()` uses Indian digit grouping (Rs 1,23,456).
- `app.py`: while paused in the selection phase with candidates, draws the cards above the controls; a Pick click shows the user's message and resumes with the pick action, then reruns. The chat input and "Change trip details" stay available.
- `tests/fakes.py`: `FakeChat` answers a `ShortlistReasons` request from the queue only when one is next, otherwise with an empty one, because constraints and shortlist now both use structured output on the same turn. Profiler and constraints keep the strict "wrong model queued" check.
- `tests/test_shortlist.py` (new, 16 tests) and `tests/test_app.py` (+1, cards and Pick in the real app).
- `Docs/LLD.md`: node table (shortlist; pick handled in `wait_for_user`), a note on the picking design, the edge list. **Also fixed my Step 5 note, which had been inserted in the middle of the node table and broke it.** `Docs/HLD.md` flow 2, step 3.

**Decisions**
- **No separate `pick` node** (LLD.md had one with its own interrupt). The pick is a button action handled in `wait_for_user`, like "Change trip details". One waiting point means the user can type a question or change the trip while the cards are showing; with a pick interrupt, typed text would have had nowhere to go. The reasons call still never repeats, because the shortlist node is not where the graph waits.
- **The model only writes the words.** Places, order and prices come from Python; a reason the model leaves out is written from the tags instead of failing the shortlist.
- **Cards are drawn from the saved state**, not from an interrupt payload, so they survive a page reload and stay while the user chats.
- Until the planning nodes exist, a pick goes to `chat`, which says the plan is the next step.

**Verification**
- `uv run pytest -q tests/test_shortlist.py` gave 16 passed; `tests/test_app.py` gave 11 passed (the new test reaches the shortlist from Delhi, sees at most 5 Pick buttons and estimate captions, picks one, and the cards go while "Change trip details" stays).
- The graph test runs: complete trip, then `constraints, scorer, feasibility, shortlist, chat`; Pick, then `wait_for_user, chat` with `phase=planning`; Change trip details plus "make it 3 nights" gives a fresh shortlist with `selected=None`.
- `uv run pytest -q`: **240 passed, 4 skipped**.
- **No live LLM call was made**: the reasons prompt hasn't been tried on `gemini-3.5-flash-lite` yet. That is Step 7's integration run.

**Issues found**
- None new.

**Next steps**
1. Commit Step 6 when the user agrees.
2. Step 7: integration run with the real model (shortlist reasons on flash-lite; tell the user first), and a browser check of the cards.
3. Before Phase 4 reaches `main`: load Neon **main**.

---
## 2026-10-22: Step 6 committed; Phase 4 Step 7, integration run and browser check (by Claude)

**Goal**
The user: "yes commit and move on to step 7". Commit Step 6, then run the whole shortlist flow against the real model and Neon, and look at the cards in a browser.

**Changes**
- Commit **`ab184ab`** "Phase 4 step 6: shortlist reasons, Pick button and shortlist cards" on `dev` (staged diff scanned for key patterns and for the secret values themselves: none). Not pushed.
- `tests/test_integration.py`: new `test_phase4_shortlist_with_real_model_and_neon_tables` (about 8 LLM calls). It uses the app's Neon readers (`planner.db.load_destinations`/`load_origins`), not the CSVs. A Rs 2,000 budget goes back to constraints with a shortfall; "make the budget 40000" gives 1–5 candidates, each with a non-empty reason of at most 181 characters that mentions no price (no Rs, rupee or INR), and a floor within budget below the typical price; the Pick action gives `phase=planning`. The module docstring's call count was updated (about 20 in total; paid key, flash-lite).
- No app code changed in this step.

**Verification**
- Told the user before the API use: about 20 `gemini-3.5-flash-lite` calls for the integration run, plus about 8 for the browser walk.
- `RUN_INTEGRATION=1 INTEGRATION_PAUSE=2 uv run pytest tests/test_integration.py -v -s`: **3 passed** in 2 min 16 s (the two older tests now also run the shortlist node). Only warnings: LangChain's known Pydantic serializer notice for structured output, which was there before.
- **Browser check.** `streamlit run app.py` on port 8599, driven in headless **Microsoft Edge** with Playwright for Python (`uv run --no-project --with playwright`, `channel="msedge"`, so no browser download). The script is in the session scratchpad (`browser/walk.py`). The first attempt waited on a chat-bubble count, which Streamlit's stale elements made unreliable, and timed out; the second waits for the app to go idle. Result:
  - "Calm misty hills, quiet walks and some trekking, at a slow pace please" was profiled as hills + forest, calm, trekking, avoid crowds and heat, slow.
  - The trip message from Delhi (Rs 40,000, train or bus, 6 Dec 2026) gave five cards: **Wayanad** (0.975; hills and forest, few crowds) Rs 24,547–44,391, **Kasol** Rs 14,560–23,327, **Gangtok** Rs 22,541–38,233, **Lonavala** and **Mahabaleshwar** (0.80). Each card had its name, a one-sentence reason with no prices, "About Rs X – Rs Y for the whole trip (estimate, budget to mid-range)" in Indian grouping, and a Pick button; "Change trip details" and the chat box were below. The chat introduced the shortlist without naming prices.
  - Clicking **Pick Wayanad** posted "Let's go with Wayanad.", the reply named Wayanad and said the day-by-day plan is next, the cards went away, and "Change trip details" stayed. **No console errors.**
  - The trip was read back from Neon (`selected = wayanad`) and then deleted.
- `uv run pytest -q`: 240 passed, 5 skipped.

**Decisions**
- None new.

**Issues found**
- After a pick, the chat ends with a question ("relaxing walks or gentle trekking?") because the persona always asks one; nothing uses the answer until the planning phase exists. Phase 5 should give the planning-phase prompt a real job. Open, low.
- The timed-out first browser attempt left one throwaway trip on Neon `dev` (its id wasn't printed). Harmless; the user can clear old dev checkpoints at any time. Open, low.
- "Misty" was read as forest, so a far place (Wayanad, about 1,900 km) led a Delhi shortlist on score alone. That is the formula working as written, and worth watching when tuning weights. Open, for tuning.

**Next steps**
1. Push `dev` and merge Phase 4 to `main` when the user asks. **Before merging, run `scripts/load_destinations.py` against the Neon `main` branch** (with its connection string), or the deployed app fails when a trip reaches selection.
2. Phase 5 (not defined in the docs yet): planning (logistics, experience, budget, writer).

## 2026-12-04: Status check; decision to move off Streamlit (planning only, no code)

**Goal**
The user asked where the project stands and whether the worklog is kept up to date, then what comes next. They also want to replace Streamlit with a custom frontend of their own.

**Changes**
- This file: Current status (date, Uncommitted row) and Phase map (Phase 5 row, new "Frontend move" row).
- No code changed this session.

**Decisions** (the user's answers, 2026-12-04)
- **Frontend stack:** React + Vite + TypeScript, built as a static single-page app.
- **Order:** finish **Phase 5 first**, in Streamlit, then do the frontend move. So keep Phase 5's Streamlit UI minimal, because it will be thrown away.
- **Hosting:** decide later. Build and run locally first, and choose before anything goes to `main`. Streamlit Community Cloud can't host FastAPI, so the deploy target will change. Options discussed: one Render service with FastAPI serving the built frontend, or Vercel plus Render.
- **Who writes it:** Claude writes the FastAPI API layer, with the reasons explained in comments. The user writes the frontend with guidance, starting from partial files rather than blank ones.
- This replaces the HLD's "UI and hosting: Streamlit on Community Cloud" choice. The HLD and LLD need updating when the move starts.

**Verification**
- `git branch -vv`: `dev` at `4fb7800`, 7 ahead of `origin/dev` (`6be68ab`); `main` = `origin/main` = `bf58edf`.
- Streamlit coupling outside `app.py` and `ui/` is small: `planner/db.py` and `planner/llm.py` use `st.cache_resource`, `st.cache_data` and `st.secrets`. Everything else in `planner/` is plain Python.

**Issues found**
- `scripts/load_destinations.py` had an uncommitted, unlogged change: a `--secret NAME` option to read another connection string from `secrets.toml` (for example `DATABASE_URL_MAIN` for Neon `main`), and exit code 2 when the key is missing. Who wrote it, and whether it has been run against Neon `main`, isn't recorded. Open; ask the user.

**Next steps**
1. Ship Phase 4: commit the `--secret` change, run `uv run python -m scripts.load_destinations --secret DATABASE_URL_MAIN` against Neon `main`, push `dev`, and merge to `main` when the user asks.
2. Phase 5: write up the planning design (logistics, experience, budget, writer nodes and the itinerary state) in the LLD, then build it with minimal Streamlit UI.
3. Possible groundwork during Phase 5 (cheap, and it helps the move): take `st.secrets` and `st.cache_*` out of `planner/db.py` and `planner/llm.py` so the planner package doesn't import Streamlit.
4. Then the frontend move: FastAPI endpoints (create or resume trip, send a message with streamed replies, pick, change details), then the React app, then choose hosting.

## 2026-12-04: Shipping Phase 4, part 1: committed and pushed `dev` (by Claude); blocked on the Neon `main` URL

**Goal**
The user: "yes go ahead with step 1". That means commit the `--secret` change, load the reference tables into Neon `main`, push `dev`, and merge to `main`.

**Changes**
- Commit **`77e69fb`** on `dev` (`git status -sb` checked first; staged diff scanned for key and URL shapes: none). It holds `scripts/load_destinations.py` (`--secret`) and this file.
- **Pushed `dev`**: `origin/dev` went from `6be68ab` to `77e69fb`, which now includes all of Phase 4.

**Verification**
- `uv run pytest -q`: 240 passed, 5 skipped.
- `uv run python -m scripts.load_destinations --secret DATABASE_URL_MAIN` printed "DATABASE_URL_MAIN is not in .streamlit/secrets.toml" and exited 2, as designed. Nothing was written to any database.

**Decisions**
- None new.

**Issues found**
- **Blocked:** `DATABASE_URL_MAIN` isn't in `.streamlit/secrets.toml`, so Neon `main` can't be loaded yet. The user needs to add the Neon `main` branch's pooled connection string under that name. Open.
- **`main` is much further behind than the status table suggested.** `main` = `bf58edf` (Phase 0 plus docs). `dev` is 18 commits ahead, so merging deploys Phases 1–4 for the first time. Before merging, Streamlit Cloud's app settings need `LLM_API_KEY`, `LLM_MODEL`, `LLM_BASE_URL` and `DATABASE_URL` (Neon `main`). The deployed app has never needed the LLM secrets before. The LangGraph checkpoint tables create themselves (`checkpointer.setup()` in `planner/db.py`). Open.

**Next steps**
1. The user adds `DATABASE_URL_MAIN` locally. Then run the loader with `--dry-run`, then for real, against Neon `main`.
2. The user sets the four secrets on Streamlit Cloud and says which model the deployed app should use.
3. Merge `dev` into `main` and push. Then check the deployed app reaches a shortlist.

## 2026-12-04: Neon `dev` recreated and reloaded (by Claude); production still to load

**Goal**
Continue step 1 (load Neon `main`, then merge) once the user added the connection strings.

**Changes**
- No code changed. Database: loaded the new Neon `dev` branch with `uv run python -m scripts.load_destinations` (a `--dry-run` first).

**What happened**
- The user's first pastes put the production link in `DATABASE_URL`, then the same link in both keys. Read-only checks (table lists, URL comparison; no values printed) showed one empty database in both. The cause: **Neon auto-deleted the old `dev` branch** (the user reports branches made within 30 days are auto-deleted), so the test trips were lost. The 40 destinations and 20 origins were safe in the CSVs.
- The user recreated `dev`, put its link in `DATABASE_URL`, renamed Neon `main` to **`production`**, and removed `DATABASE_URL_MAIN` from `secrets.toml`.

**Verification**
- Dry run: 40 + 20 rows upserted, rolled back. Real run: same counts, committed. Read-back: `destinations` 40 (all with `airport_road_km`), `origins` 20.
- `RUN_INTEGRATION=1 uv run pytest tests/test_load_destinations.py tests/test_graph.py -q`: 20 passed.
- I couldn't confirm that `DATABASE_URL` is a different endpoint from production, because the production link is no longer in the file to compare with. It was empty before loading, as both new `dev` and `production` would be. Open until `DATABASE_URL_MAIN` is back.

**Decisions**
- None new. Neon branch names are now `dev` and `production`; `DATABASE_URL_MAIN` stays as the secrets key name.

**Issues found**
- Neon branch auto-deletion can wipe `dev` again. The user should turn off expiry on `dev` if Neon allows it. If it is deleted again, recreate it and rerun the loader. Open.

**Next steps**
1. The user adds the `production` link as `DATABASE_URL_MAIN`. Check that its endpoint differs from `DATABASE_URL`, then load it (`--secret DATABASE_URL_MAIN`, dry run first).
2. Streamlit Cloud secrets, then merge `dev` into `main` (see the earlier 2026-12-04 entry).

## 2026-12-04: Neon `production` loaded (by Claude)

**Goal**
Finish the database part of step 1: load the reference tables into the deployed app's database.

**Changes**
- No code changed. Database: Neon `production` loaded with `uv run python -m scripts.load_destinations --secret DATABASE_URL_MAIN` (a `--dry-run` first).

**Verification**
- Read-only check first: both keys present and pooled, **different endpoints**. `DATABASE_URL` (`dev`) had `destinations` and `origins`, and `DATABASE_URL_MAIN` (`production`) had no tables. This also confirms that the earlier `dev` load went to `dev`.
- Dry run: 40 + 20 upserted, rolled back. Real run: same counts, committed. Read-back on production: destinations 40, origins 20.

**Decisions**
- None new.

**Issues found**
- None new.

**Next steps**
1. The user sets Streamlit Cloud secrets: `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL` and `DATABASE_URL` (the **production** link). They also choose the deployed model.
2. Merge `dev` into `main` and push. Then open the live app, take a trip to a shortlist, and check the checkpoint tables appeared on production.

## 2026-12-04: Phase 4 merged to `main` and deployed (by Claude)

**Goal**
Finish step 1: merge `dev` into `main` once the user had set the Streamlit Cloud secrets.

**Changes**
- `main` fast-forwarded from `bf58edf` to `2d0b1a7` (`git merge --ff-only dev`) and pushed. This is the first deploy of Phases 1–4; before this the live app was the Phase 0 hello page.
- Streamlit Cloud secrets (set by the user): `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL` = `gemini-3.5-flash-lite` (the user's choice, the same as dev), and `DATABASE_URL` = the Neon `production` link.

**Verification**
- `uv run pytest -q` on `dev` before merging: 240 passed, 5 skipped. `main` was an ancestor of `dev`, so no merge commit was needed.
- `requirements.txt` (used by Streamlit Cloud) lists langgraph 1.2.14, langgraph-checkpoint-postgres 3.1.2, psycopg 3.3.6 with binary and pool, and streamlit 1.65.0, which matches `pyproject.toml`.
- **Live app not yet checked.** The app's URL isn't recorded in the docs.

**Decisions**
- Deployed model: `gemini-3.5-flash-lite`.

**Issues found**
- `pyproject.toml` needs Python >= 3.12. Streamlit Cloud's Python version is set in the app's settings, and if it's older the install fails. Check the deploy log. Open until the live check.

**Next steps**
1. Check the live app: a trip through to a shortlist, and checkpoint tables created on Neon `production`. Record the app URL here.
2. Phase 5 design in the LLD.
