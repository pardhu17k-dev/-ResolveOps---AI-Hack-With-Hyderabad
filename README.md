# ResolveOps AI

> **Detect · Diagnose · Resolve** — An AI-assisted incident intelligence, anomaly detection, failure simulation, and human-in-the-loop remediation console for operations teams.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Render-46E3B7?style=for-the-badge&logo=render&logoColor=white)](https://resolveops-judges.onrender.com/)
[![GitHub Repo](https://img.shields.io/badge/GitHub-ResolveOps%20AI-181717?style=for-the-badge&logo=github)](https://github.com/pardhu17k-dev/-ResolveOps---AI-Hack-With-Hyderabad)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](Backend%20inti/requirements.txt)
[![Next.js 16](https://img.shields.io/badge/Next.js-16.5-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)](AI%20Integration/package.json)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.168-009688?style=for-the-badge&logo=fastapi&logoColor=white)](Backend%20inti/backend/main.py)
[![PostgreSQL pgvector](https://img.shields.io/badge/PostgreSQL-pgvector-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](DevOps%20%26%20Reliability/compose.yaml)

**ResolveOps AI** unifies service health monitoring, statistical early-warning signals (**Incident Radar**), evidence-first log analysis, deterministic + optional LLM root-cause diagnosis (**Ollama** / **OpenAI-compatible**), vector-backed **Incident Memory**, a live **HTTP Failure Lab**, and gated remediation with automated postmortem generation—all synchronized in real time over WebSockets.

- **Live Working Demo:** [https://resolveops-judges.onrender.com/](https://resolveops-judges.onrender.com/)
- **Source Repository:** [https://github.com/pardhu17k-dev/-ResolveOps---AI-Hack-With-Hyderabad](https://github.com/pardhu17k-dev/-ResolveOps---AI-Hack-With-Hyderabad)
- **Architecture & Metric Notes:** [ARCHITECTURE.md](Backend%20inti/ARCHITECTURE.md)
- **Quick Guide:** [ResolveOps AI Quick Guide.docx](ResolveOps%20AI%20Quick%20Guide.docx)

![ResolveOps AI Operations Dashboard](AI%20Integration/test-results/layout1440.png)

---

## Table of Contents

- [Live Demo & Guided Walkthrough](#live-demo--guided-walkthrough)
- [Core Capabilities](#core-capabilities)
  - [1. Operations Dashboard & Incident Lifecycle](#1-operations-dashboard--incident-lifecycle)
  - [2. Real-Time HTTP Failure Lab](#2-real-time-http-failure-lab)
  - [3. Evidence-First Log Analyzer](#3-evidence-first-log-analyzer)
  - [4. Six Built-In Failure Scenarios](#4-six-built-in-failure-scenarios)
  - [5. AI Diagnostics & Incident Memory](#5-ai-diagnostics--incident-memory)
  - [6. Incident Radar & Service Monitoring](#6-incident-radar--service-monitoring)
  - [7. Analytics & Knowledge Base](#7-analytics--knowledge-base)
- [System Architecture](#system-architecture)
- [Security & Sandbox Isolation](#security--sandbox-isolation)
- [Tech Stack](#tech-stack)
- [API Reference](#api-reference)
- [Database Schema Overview](#database-schema-overview)
- [Getting Started](#getting-started)
  - [Option 1: Docker Compose (Full Stack + pgvector)](#option-1-docker-compose-full-stack--pgvector)
  - [Option 2: Run Locally Without Docker](#option-2-run-locally-without-docker)
  - [Option 3: Single-Container Judge / Render Deployment](#option-3-single-container-judge--render-deployment)
- [Configuration & Environment Variables](#configuration--environment-variables)
- [Verification & Testing](#verification--testing)
- [Repository Layout](#repository-layout)
- [Hackathon Submission & Experiment Tooling](#hackathon-submission--experiment-tooling)
- [Team & Contributions](#team--contributions)
- [Operating Limits & Production Considerations](#operating-limits--production-considerations)

---

## Live Demo & Guided Walkthrough

Visit **[https://resolveops-judges.onrender.com/](https://resolveops-judges.onrender.com/)** to evaluate the live application with zero login or local setup.

> [!NOTE]
> The live deployment runs on Render's Free tier (`Dockerfile.judge`). The first request after inactivity may take up to a minute due to cold start. Every visitor automatically receives an isolated, ephemeral SQLite sandbox (`judge_space` cookie, 1-hour idle TTL, up to 64 concurrent sandboxes) so sessions never interfere with one another. Administrative configuration and external monitoring endpoints are disabled in the public build.

### Self-Guided Evaluation (Recommended)

1. Open the dashboard and click **Start guided demo** (`#Walkthrough`).
2. **Baseline:** Click **Measure baseline** to probe the private sandbox HTTP responder and confirm a healthy `HTTP 200` response below the latency threshold (`800 ms` default).
3. **Fault Injection:** Inject either a **1.2 s delay** or an **HTTP 503** error. ResolveOps measures the degraded response, opens an incident automatically, and generates a controlled diagnosis.
4. **Verified Recovery:** Click **Approve HTTP recovery** and confirm. The backend restores healthy responses and runs **two consecutive verification probes** (`Recovery 1` and `Recovery 2`). Both must pass before the incident resolves and generates a postmortem.
5. **Incident Memory & Feedback:** Rate the recommendation (`Helpful`, `Partial`, or `Incorrect`), then click **Save rating and repeat the fault**. Observe how the second investigation retrieves and ranks the first resolution in **Incident Memory**.
6. **Log Analysis:** Finish by running the **Log Analyzer** on a sanitized log excerpt (or the built-in sample) to inspect matched signatures, threshold signals, and historical fixes.

### Three-Minute Full Console Tour

1. From **Dashboard** or **Services**, select **Simulate incident** → **Database connection pool exhaustion** (or any of the 6 scenarios).
2. Open the newly created incident and inspect **Event Timeline** and **AI Investigation** (metrics snapshot, classification, hypotheses, and historical sources).
3. Check **Similar Incidents** to follow a prior `INC-XXXX` resolution, then switch to **Remediation** to review risk, prerequisites, verification, and rollback steps.
4. Rate the step and click **Approve sandbox recovery** to verify two healthy baseline checks and generate a **Postmortem**.
5. Explore **Services → Incident Radar** for early-warning anomaly signals, **Analytics** for MTTD/MTTR/reliability charts and CSV export, and **Knowledge Base** for semantic search across playbooks and postmortems.

---

## Core Capabilities

### 1. Operations Dashboard & Incident Lifecycle
- **KPI Summary Cards:** Open Incidents, Resolved Today, System Health percentage, and comparisons against the previous day.
- **Interactive Charts:** System Health ring breakdown (`Operational`, `Degraded`, `Outage`) and 7-day / 30-day / 90-day Resolution Trends built with Recharts.
- **Full Incident Workflow:** Supports statuses (`Open`, `Investigating`, `Identified`, `In Progress`, `Monitoring`, `Resolved`), severities (`P1`–`P4`), engineer assignment, sanitized log attachment, reopening resolved cases, and engineer-verified manual resolution (`cause` + `fix` required).
- **Real-Time Live Sync:** Mutations and background investigations push `refresh` signals over WebSocket (`/api/v1/live`), keeping the UI synchronized automatically.

### 2. Real-Time HTTP Failure Lab
- Implemented in [`lab.py`](DevOps%20%26%20Reliability/backend/lab.py) and [`failure-lab.tsx`](AI%20Integration/app/failure-lab.tsx).
- Spawns a private loopback HTTP server (`127.0.0.1`, OS-assigned ephemeral port, secret `/health/<32-hex-token>` route) per sandbox session—callers cannot supply arbitrary external URLs.
- Enforces an **atomic verify-before-close gate**: approving HTTP recovery switches the responder back to healthy and executes two consecutive `GET` probes. If either fails or exceeds the latency threshold, the fault is restored and the incident stays open.

### 3. Evidence-First Log Analyzer
- Implemented in [`log_analysis.py`](Front-End/backend/log_analysis.py) and [`judge-tools.tsx`](AI%20Integration/app/judge-tools.tsx).
- Available standalone from **Dashboard** and **Incidents** (`#Logs`). Uploaded text is never executed or forwarded to external LLM providers.
- Automatically redacts `Bearer` tokens, email addresses, passwords, API keys, secrets, and URL credentials before processing.
- Classifies logs across **9 deterministic operational rules** and extracts line-numbered evidence plus utilization threshold warnings (`>= 90%` CPU/memory, `100%` active connection pool usage):
  - Database connection pool exhaustion
  - Memory pressure (`OutOfMemory` / `OOMKill` / heap limit)
  - CPU saturation (throttling / overload)
  - Deployment failure (`CrashLoopBackOff` / `ImagePullBackOff` / failed rollout)
  - Service outage (`500`/`502`/`503`, `ECONNREFUSED`, no healthy upstream)
  - API latency spike (`504`, `ETIMEDOUT`, deadline exceeded, slow query)
  - Disk capacity exhausted (`ENOSPC`, disk quota exceeded)
  - DNS resolution failure (`ENOTFOUND`, `EAI_AGAIN`, `NXDOMAIN`)
  - Rate limiting (`429`, too many requests)
- Saving a log excerpt as an incident is optional and deduplicates by SHA-256 content digest (`logs-<digest>`) per service.

### 4. Six Built-In Failure Scenarios

In demo mode (`DEMO=1`), triggering `/api/v1/simulate/{n}` injects a progressive 4-step metric ramp (`0.62x`, `0.74x`, `0.88x`, `1.4x` of configured threshold) into seeded services:

| Index | Scenario | Seeded Service | Monitored Metric | Incident Radar + Threshold Behavior |
|---|---|---|---|---|
| `0` | Database connection pool exhaustion | `PostgreSQL` | Latency (`ms`) | Flags monotonic rise above 60% of `800 ms` limit, opens `P2` incident |
| `1` | API latency spike | `API Gateway` | Latency (`ms`) | Flags rising latency above `800 ms`, recommends replica traffic routing |
| `2` | Memory leak | `Order Worker` | Memory (`%`) | Ramps above `90%` threshold, recommends replica recycling & heap profile |
| `3` | CPU utilization spike | `Search Cluster` | CPU (`%`) | Ramps above `90%` threshold, recommends scaling out workers |
| `4` | Service outage | `Payments API` | Errors (`%`) + Offline | Marks service `Outage` and opens `P1` incident when `scale > 1` |
| `5` | Deployment failure | `Release Pipeline` | Errors (`%`) | Ramps error rate above `5%` threshold, recommends release rollback |

*Triggering an unresolved scenario a second time reuses the active incident and respects alert cooldown.*

### 5. AI Diagnostics & Incident Memory
- Implemented in [`intelligence.py`](Front-End/backend/intelligence.py) and [`services.py`](Backend%20inti/backend/services.py).
- **Hybrid Diagnosis Engine:**
  - **Rule-Based Diagnostics (Default):** Zero-dependency deterministic classification returning structured hypotheses, confidence, affected components, missing data checks, and actionable remediation steps with risk, prerequisites, verification, and rollback.
  - **Optional LLM Adapters:** Supports local **Ollama** (`/api/chat`) and **OpenAI-compatible** (`/chat/completions`) endpoints with strict Pydantic schema validation (`Diagnosis` / `Report`), prompt-injection guardrails treating incident/log data as untrusted input, 2 retry attempts, 15-second timeouts, and automatic fallback to rule-based diagnostics on error.
- **256-Dimensional Vector Incident Memory:**
  - Builds a normalized 256-D embedding combining **6 diagnostic concept indicators** (weight `4.0`) and **250 MD5-hashed term buckets** (`\w{3,}`).
  - Uses `pgvector` cosine distance ordering on PostgreSQL or local cosine similarity on SQLite.
  - **Feedback-Weighted Reranking:** Ranks resolved historical incidents using cosine similarity plus same-service boost (`+0.12`), recurring signature boost (`+0.50`), and human feedback adjustment (`Helpful: +0.12`, `Partial: +0.01`, `Incorrect: -0.80`).
  - If the top-ranked historical match has `rank > 0.55` and was not marked `Incorrect`, its verified fix is surfaced at the top of the remediation recommendations.

### 6. Incident Radar & Service Monitoring
- **12 Pre-Seeded Services:** `PostgreSQL`, `API Gateway`, `Order Worker`, `Search Cluster`, `Payments API`, `Release Pipeline`, `Auth Service`, `Redis Cache`, `Email Worker`, `Object Storage`, `Checkout`, and `Load Balancer`—seeded with 90 days of historical incident data and 100 baseline metric samples each.
- **Incident Radar:** Evaluates incoming metrics against the preceding 8 samples and surfaces 24-hour early-warning signals whenever a metric shows **3 consecutive strictly rising readings** OR exceeds **mean + 3 × population std dev**, subject to a **60% threshold floor**. Also flags **3 identical recurring log entries** on an incident.
- **External HTTP Probe Worker ([`worker.py`](DevOps%20%26%20Reliability/backend/worker.py)):** Polls administrator-registered service endpoints on the configured interval (`60s` default) using `GET` without redirects and strict `MONITOR_HOSTS` allowlist validation.

### 7. Analytics & Knowledge Base
- **Analytics (`#Analytics`):** Computes **MTTD**, **MTTR**, **Total Incidents**, **Recurrence %**, **Sandbox Acceptance %**, **Action Success %**, **Resolution Rate %**, incident frequency bar charts, severity donut charts, and per-service reliability across 7d/30d/90d windows. Includes **CSV export** (`ResolveOps.csv`) with spreadsheet formula-injection sanitization.
- **Knowledge Base (`#Knowledge Base`):** Supports creating, editing, reviewing, and archiving `Playbook`, `Guide`, and `Procedure` articles, plus keyword and semantic vector search across both articles and resolved incident postmortems.

---

## System Architecture

```mermaid
flowchart LR
    UI["Next.js 16 + React 19 UI\n(Tailwind CSS, Recharts, Radix Dialog)"]
    WS["WebSocket /api/v1/live\n(Real-time refresh signals)"]
    API["FastAPI Backend\n(Auth, RBAC, CSRF, Rate Limits)"]
    Sandbox["Sandbox Isolation Middleware\n(Per-session SQLite + Private Loopback Lab)"]
    Worker["Async Probe Worker\n(MONITOR_HOSTS HTTP checks + Radar)"]
    Intel["Intelligence Engine\n(Rules + 256-D Vector Memory + Ollama/OpenAI)"]
    DB[("PostgreSQL 16 + pgvector\nor SQLite")]

    UI -- "POST/GET /api/v1/*" --> API
    UI <-- "WS refresh/ping" --> WS
    API --> Sandbox
    Sandbox --> Intel
    Sandbox --> DB
    API --> Intel
    API --> DB
    Worker -- "Periodic probes & alerts" --> DB
    Worker -- "Trigger diagnosis" --> Intel
    Worker -- "Publish updates" --> WS
```

- **Frontend:** Next.js 16 (App Router, `output: "export"` for judge builds or proxied server mode for Compose/local) with hash-based navigation (`#Dashboard`, `#Incidents`, `#Services`, `#Analytics`, `#Knowledge Base`, `#Settings`, `#Walkthrough`, `#Logs`), local Inter variable font, Lucide icons, and Recharts visualizations.
- **Backend:** Single-worker FastAPI service owning the asyncio write lock, in-memory rate-limit counters, background monitoring loop, and WebSocket client registry.

---

## Security & Sandbox Isolation

- **Authentication & Sessions:** Passwords hashed with **Argon2** (`argon2-cffi`). Sessions issue short-lived **Access (15 min)** and **Refresh (7 day)** HS256 JWTs stored in `HttpOnly`, `SameSite=Strict` cookies (`Secure` when `ORIGIN` is HTTPS) with single-session nonce rotation (signing in invalidates prior sessions for that account).
- **Role-Based Access Control (RBAC):**
  - `Administrator (1)`: Full access including user management, AI/threshold settings, HTTP endpoint registration, and demo reset.
  - `Engineer (2)`: Create/update incidents, run AI investigations, analyze logs, approve sandbox recoveries, rate recommendations, and author Knowledge Base articles.
  - `Viewer (3)`: Read-only access across dashboards, incidents, analytics, and Knowledge Base (plus own profile updates).
- **CSRF & Origin Enforcement:** All state-changing requests require `X-Resolve: 1`, matching `Origin` header, and JSON payloads; WebSocket handshakes validate `Origin`.
- **Rate Limiting:** Per-client IP sliding 60-second window (`12` requests/min on `/login`, `120` requests/min on other mutations).
- **SSRF Prevention:** Registered monitoring URLs must use `http`/`https`, match a hostname in `MONITOR_HOSTS`, and contain no credentials, query strings, fragments, or backslashes; probes disable redirects and proxy env inheritance (`trust_env=False`).
- **Secret Redaction:** `clean()` in `backend/intelligence.py` and `inspect()` in `backend/log_analysis.py` redact `Authorization`, `Cookie`, `Password`, `Secret`, `API Key`, `Token`, `Bearer` tokens, email addresses, and embedded URL credentials before persistence or LLM submission.
- **Audit Logging:** Every authenticated mutation path is recorded in `audit_logs` alongside case-level `incident_events`.

---

## Tech Stack

| Layer | Technologies |
|---|---|
| **Frontend** | Next.js `16.5.3`, React `19.3.1`, TypeScript `5.9.3`, Tailwind CSS `3.4.19`, Recharts `3.11.3`, Lucide React `1.94.0`, Radix UI Dialog `1.3.5`, `@fontsource-variable/inter` |
| **Backend** | Python `3.12`, FastAPI `0.168.1`, Uvicorn `0.58.0`, Pydantic v2, HTTPX `0.29.0` |
| **Database & ORM** | SQLAlchemy Core `2.1.10`, Alembic `1.20.1`, PostgreSQL `16` (`pgvector/pgvector:pg16`, `psycopg 3.3.10`, `pgvector 0.5.1`), SQLite (native dev & ephemeral sandboxes) |
| **Auth & Security** | PyJWT `2.15.1` (HS256), Argon2 (`argon2-cffi 25.1.0`), Origin/CSRF middleware, `HttpOnly`/`SameSite=Strict` cookies |
| **AI & Incident Memory** | Rule-based classifier, 256-D hashed/concept vector embeddings + cosine similarity (`pgvector` / local), optional Ollama & OpenAI-compatible JSON-schema adapters |
| **Testing & Quality** | Pytest `9.2.0`, Ruff `0.17.7`, Vitest `5.1.2`, Playwright `1.66.0`, ESLint `9.39.5`, TypeScript `tsc --noEmit` |
| **Deployment** | Docker, Docker Compose, Render (`Dockerfile.judge` + `render.yaml`) |

---

## API Reference

All endpoints below are served under `/api/v1` (interactive Swagger docs at `/docs` and OpenAPI spec at `/openapi.json` when running FastAPI directly). Non-GET requests require `X-Resolve: 1` and matching `Origin`.

| Method | Endpoint | Auth / Role | Purpose |
|---|---|---|---|
| `GET` | `/healthz` | Public (Judge build) | Health check endpoint (`{"ready": true}`) |
| `POST` | `/api/v1/sandbox` | Public (`DEMO=1`) | Create/enter an isolated SQLite engineer sandbox |
| `POST` | `/api/v1/login` | Public (blocked in Judge) | Authenticate and set `access` + `refresh` cookies |
| `POST` | `/api/v1/refresh` | Refresh cookie | Rotate `access` and `refresh` tokens |
| `POST` | `/api/v1/logout` | Authenticated | Invalidate current session nonce and clear cookies |
| `GET` | `/api/v1/state` | Authenticated | Fetch user, team, services, 1,000 latest metrics/service, incidents, alerts, settings, lab state |
| `GET` | `/api/v1/incidents/{id}` | Authenticated | Fetch incident detail, timeline, AI analysis, recommendations, similar incidents, postmortems, feedback |
| `POST` | `/api/v1/incidents` | Admin / Engineer | Create a new incident (deduplicates active same-service titles) |
| `POST` | `/api/v1/incidents/{id}` | Admin / Engineer | Update incident fields, attach logs, reopen, or resolve with verified cause & fix |
| `POST` | `/api/v1/investigate/{id}` | Admin / Engineer | Queue background AI/rule investigation & notify WebSocket clients |
| `POST` | `/api/v1/recommendations/{rid}` | Admin / Engineer | Submit feedback (`Helpful`, `Partial`, `Incorrect`, `Failed`) or `Approve sandbox` recovery |
| `POST` | `/api/v1/simulate/{n}` | Admin / Engineer (`DEMO=1`) | Inject scenario `0`–`5` into seeded services and queue investigation |
| `POST` | `/api/v1/lab` | Sandbox (`DEMO=1`) | Run Failure Lab probe (`check`, `delay`, `error`) against private loopback responder |
| `POST` | `/api/v1/analyze-logs` | Admin / Engineer | Parse log excerpt, classify signatures, flag thresholds, optionally save as incident |
| `GET` | `/api/v1/knowledge` | Authenticated | Search articles and postmortems (`?q=...&semantic=true`) |
| `POST` | `/api/v1/articles` | Admin / Engineer | Create Knowledge Base article (`Playbook`, `Guide`, `Procedure`) |
| `POST` | `/api/v1/articles/{id}` | Admin / Engineer | Update or change review status (`Draft`, `Reviewed`, `Archived`) |
| `POST` | `/api/v1/profile` | Authenticated | Update display name, theme (`Light`/`Dark`), notifications, or password |
| `POST` | `/api/v1/users` | Administrator | Create users or update user roles |
| `POST` | `/api/v1/settings` | Administrator | Update AI provider/model, metric thresholds, poll interval, and cooldown |
| `POST` | `/api/v1/services` | Administrator | Register a credential-free HTTP(S) service on `MONITOR_HOSTS` |
| `POST` | `/api/v1/reset` | Administrator (`DEMO=1`) | Reset simulated incidents/metrics while keeping manually created cases |
| `WS` | `/api/v1/live` | Authenticated + Origin | Real-time `refresh` notifications and 20-second `ping` keepalive |

---

## Database Schema Overview

Defined in [`backend/db.py`](Backend%20inti/backend/db.py) via SQLAlchemy Core and initialized by [Alembic (`migrations/versions/001.py`)](Backend%20inti/migrations/versions/001.py) (with [`schema.sql`](Backend%20inti/schema.sql) provided as a PostgreSQL reference):

- **Identity & RBAC:** `roles`, `users`, `user_roles`, `audit_logs`
- **Monitoring & Telemetry:** `services`, `service_metrics`, `health_checks`, `risk_alerts`
- **Incident Management:** `incidents`, `incident_events`, `incident_logs`, `incident_assignments`, `notifications`
- **AI & Incident Memory:** `ai_analyses`, `root_cause_hypotheses`, `remediation_recommendations`, `remediation_actions`, `recommendation_feedback`, `incident_embeddings` (`Vector(256)` on PostgreSQL / `JSON` on SQLite)
- **Knowledge & Config:** `knowledge_articles`, `postmortems`, `application_settings`

---

## Getting Started

> [!IMPORTANT]
> Because this GitHub repository organizes team deliverables into four folders (`AI Integration/`, `Backend inti/`, `DevOps & Reliability/`, and `Front-End/`), merge those folders into a single working directory first (copying `app/`, `backend/`, `migrations/`, `tests/`, `e2e/`, `submission/`, and root config files together) before running the build/startup commands below.

### Option 1: Docker Compose (Full Stack + pgvector)

Starts PostgreSQL 16 with `pgvector` (`db`), FastAPI + Alembic migrations (`api` on port `8000`), and Next.js (`web` on port `3000`):

```bash
cp .env.example .env   # Optional: customize settings
docker compose up --build
```

Once the API finishes seeding:
- **Web Console:** [http://localhost:3000](http://localhost:3000) *(use `localhost`, not `127.0.0.1`, so the browser origin matches `ORIGIN`)*
- **Swagger UI:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **OpenAPI JSON:** [http://localhost:8000/openapi.json](http://localhost:8000/openapi.json)

Stop the stack with:

```bash
docker compose down
```

### Option 2: Run Locally Without Docker

**Prerequisites:** Python 3.12 and Node.js 24. Native startup defaults to a local SQLite database (`resolve.db`).

#### Windows (PowerShell)

**Terminal 1 — Backend API:**
```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m alembic upgrade head
.venv\Scripts\python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

**Terminal 2 — Frontend Web:**
```powershell
npm.cmd ci
npm.cmd run build
npm.cmd start -- --hostname 127.0.0.1
```

#### macOS / Linux (bash)

**Terminal 1 — Backend API:**
```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m alembic upgrade head
.venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

**Terminal 2 — Frontend Web:**
```bash
npm ci
npm run build
npm start -- --hostname 127.0.0.1
```

> [!TIP]
> Use `npm run dev` (or `npm.cmd run dev` on Windows) for hot-reloading frontend development. For a local PostgreSQL instance instead of SQLite, run [`init.sql`](Backend%20inti/init.sql) to enable `vector` and create `resolve_app`, then export `DATABASE_URL=postgresql+psycopg://...` before running `alembic upgrade head` and `uvicorn`.

#### Local Demo Accounts (`DEMO=1` only)

In demo mode, visiting [http://localhost:3000](http://localhost:3000) opens an isolated engineer sandbox automatically. For direct API testing or account-based sign-in locally:

| Role | Email | Initial Password |
|---|---|---|
| Administrator | `admin@resolve.local` | `ResolveDemo!42` |
| Engineer | `engineer@resolve.local` | `ResolveDemo!42` |
| Viewer | `viewer@resolve.local` | `ResolveDemo!42` |

> [!WARNING]
> Only use these default credentials on a private development machine. For any production or non-demo deployment, set `DEMO=0`, a strong `ADMIN_PASSWORD`, and a persistent random `JWT_SECRET` before first boot.

### Option 3: Single-Container Judge / Render Deployment

[`render.yaml`](DevOps%20%26%20Reliability/render.yaml) and [`Dockerfile.judge`](DevOps%20%26%20Reliability/Dockerfile.judge) build a single-origin container (`NEXT_PUBLIC_JUDGE=1` static Next.js export served directly by `backend.judges:app` on `${PORT:-7860}` with health check `/healthz`):

1. Connect the repository to Render as a **Docker Web Service** (Free plan works).
2. Set Dockerfile Path to `./Dockerfile.judge` and Health Check Path to `/healthz`.
3. Keep concurrency to **1 worker** (no database service or secrets required—uses ephemeral per-session SQLite sandboxes).

---

## Configuration & Environment Variables

See [`.env.example`](DevOps%20%26%20Reliability/.env.example) for defaults.

| Variable | Default | Description |
|---|---|---|
| `DEMO` | `1` | `1` enables sandbox access, seeded 90-day demo data, and failure simulations; `0` enforces strict login and disables demo endpoints |
| `ADMIN_PASSWORD` | `ResolveDemo!42` | Initial seed password (required without default when `DEMO=0`) |
| `JWT_SECRET` | *(random at boot)* | HS256 signing secret; set a persistent random value in production so sessions survive restarts |
| `DATABASE_URL` | `sqlite:///resolve.db` | SQLAlchemy connection string (e.g., `postgresql+psycopg://resolve_app:...@db/resolve`) |
| `POSTGRES_PASSWORD` | `localDemoOnly` | PostgreSQL superuser password used by `compose.yaml` |
| `APP_DB_PASSWORD` | `demoAppOnly` | PostgreSQL application role (`resolve_app`) password used by `compose.yaml` and `init.sql` |
| `ORIGIN` | `http://localhost:3000` | Allowed browser origin for CSRF & WebSocket checks; `https://` enables `Secure` cookies |
| `API_URL` | `http://127.0.0.1:8000` | Upstream FastAPI URL used by Next.js `/api/v1/*` rewrites (`http://api:8000` in `Dockerfile.web`) |
| `MONITOR_HOSTS` | *(empty)* | Comma-separated allowlist of trusted DNS hostnames (no ports/spaces/wildcards) for admin-registered HTTP health checks |
| `AI_PROVIDER` | `Rules` | Initial diagnosis engine: `Rules`, `Ollama`, or `OpenAI` (can be changed later in Settings) |
| `AI_MODEL` | `llama3.2` | Model identifier passed to Ollama or OpenAI-compatible endpoints |
| `OLLAMA_URL` | `http://localhost:11434` | Ollama base URL (`http://host.docker.internal:11434` in `compose.yaml`) |
| `OPENAI_BASE_URL` | *(empty)* | Base URL including version prefix (e.g. `https://api.openai.com/v1`, without `/chat/completions`) |
| `OPENAI_API_KEY` | *(empty)* | Bearer token for OpenAI-compatible endpoints |

---

## Verification & Testing

From the assembled project root with the Python `.venv` and Node dependencies installed:

### Backend Tests & Linting
```powershell
# Run API, AI fallback, policy, and HTTP Failure Lab tests (uses isolated temp SQLite)
.venv\Scripts\python -m pytest -q

# Run targeted static checks
.venv\Scripts\ruff check backend --select E9,F63,F7,F82
```

### Frontend Tests, Typechecking & Build
```powershell
npm.cmd test          # Vitest metric unit tests (app/metrics.test.ts)
npm.cmd run lint      # ESLint checks across app/
npm.cmd run check     # TypeScript strict check (tsc --noEmit)
npm.cmd run build     # Production Next.js build
```

### End-to-End Browser Tests (Playwright)
Requires the app running on `http://localhost:3000` (or `JUDGE_URL` set for judge/live verification) and Microsoft Edge (or set `PW_CHANNEL`):

```powershell
node_modules\.bin\playwright.cmd test
```

Playwright covers three E2E suites:
- [`demo.spec.ts`](DevOps%20%26%20Reliability/e2e/demo.spec.ts): Responsive layout checks (`390px`, `768px`, `1440px`), simulated DB pool failure, AI investigation, similarity matching, sandbox recovery, postmortem, navigation, and live WebSocket updates.
- [`lab.spec.ts`](DevOps%20%26%20Reliability/e2e/lab.spec.ts): Multi-browser sandbox isolation, Failure Lab baseline & HTTP 503 injection, dismissal vs. approval confirmation, two-check recovery verification, and lab unlock.
- [`judge.spec.ts`](DevOps%20%26%20Reliability/e2e/judge.spec.ts): Independent dual-judge isolation against `JUDGE_URL`, simulated memory leak workflow, reload persistence, and live WebSocket traffic.

---

## Repository Layout

This repository is organized across four module directories alongside root documentation:

```text
.
├── AI Integration/              # Frontend console & responsive UI artifacts
│   ├── app/                     # Next.js 16 + React 19 UI (page.tsx, failure-lab.tsx, judge-tools.tsx, metrics.ts, ui/dialog.tsx)
│   ├── test-results/            # Responsive Playwright screenshots (390px, 768px, 1440px)
│   └── package.json             # Next.js, Tailwind, Recharts, Lucide, Vitest & ESLint config
├── Backend inti/                # Core FastAPI server, SQLAlchemy schema & migrations
│   ├── backend/                 # main.py, db.py, auth.py, services.py, sandbox.py
│   ├── migrations/              # Alembic configuration & initial schema migration (001.py)
│   ├── ARCHITECTURE.md          # Detailed data flow, metric definitions & operating limits
│   ├── init.sql / schema.sql    # PostgreSQL + pgvector role setup & DDL reference
│   └── requirements.txt         # Python dependencies
├── DevOps & Reliability/        # Monitoring worker, Failure Lab, containers & test suites
│   ├── backend/                 # worker.py, lab.py, judges.py
│   ├── tests/                   # Pytest API & Failure Lab test suite (test_api.py)
│   ├── e2e/                     # Playwright E2E specs (demo.spec.ts, lab.spec.ts, judge.spec.ts)
│   ├── app/metrics.test.ts      # Vitest metric helper unit tests
│   ├── submission/report.py     # ReportLab 2-page PDF case study generator
│   ├── compose.yaml             # Docker Compose stack (pgvector PostgreSQL 16, API, Web)
│   ├── Dockerfile.* / render.yaml # Production & Render judge container definitions
│   └── .env.example             # Environment variable template
├── Front-End/                   # AI diagnostics, log analyzer & Colab evaluation scripts
│   ├── backend/                 # intelligence.py (256-D embeddings, Ollama/OpenAI), log_analysis.py
│   └── submission/              # challenge.py, replay.py, build.py, results.json
├── AUTHORS.md                   # Contributor GitHub handles
├── ResolveOps AI Quick Guide.docx # Hackathon quick-start guide
└── README.md                    # This documentation
```

---

## Hackathon Submission & Experiment Tooling

The `submission/` scripts provide reproducible, offline evaluation tools built for hackathon judging:
- **[`challenge.py`](Front-End/submission/challenge.py):** An interpretable nearest-neighbor experiment across 21 synthetic observations and 6 scaled features (`Latency`, `CPU`, `Memory`, `Errors`, `Pool use`, `Recent rollout`) with single-feature sensitivity counterfactuals.
- **[`replay.py`](Front-End/submission/replay.py):** Exercises the actual FastAPI backend in-process via `TestClient` on an isolated temporary SQLite DB with no network port exposed.
- **[`build.py`](Front-End/submission/build.py) & [`report.py`](DevOps%20%26%20Reliability/submission/report.py):** Packages a self-contained Google Colab notebook, source archive, and 2-page PDF case study.

---

## Team & Contributions

Built for **AI Hack With Hyderabad** by:

| Team Member | Role & Focus Area |
|---|---|
| **G. Noah Saunathan Reddy** | **Backend Development** — FastAPI architecture, SQLAlchemy Core schema, RBAC & JWT session security, Alembic migrations, WebSocket live updates, and sandbox isolation |
| **K. Pardha Saradhi** | **AI and Incident Memory** — Rule-based diagnostic engine, Ollama/OpenAI structured JSON adapters, 256-D vector embeddings (`pgvector` / cosine similarity), feedback-weighted reranking, and postmortem generation |
| **M. Pruthvi Raj** | **Frontend Development** — Next.js 16 + React 19 operations console, responsive UI, Recharts analytics dashboards, Knowledge Base, guided demo walkthrough, and Failure Lab interface |
| **A. Sai Neeraj Preetam** | **Testing and Monitoring** — Service health monitoring worker, Incident Radar anomaly detection, HTTP Failure Lab, evidence-first log analyzer, Pytest API suite, Vitest, and Playwright E2E verification |

See also [AUTHORS.md](AUTHORS.md) for contributor GitHub profiles.

---

## Operating Limits & Production Considerations

This project is scoped for a single operations team and demo-scale datasets (client-side filtering over the `/api/v1/state` snapshot, single-worker asyncio write lock, and best-effort regex secret redaction). Before running on production workloads, review the recommendations in [ARCHITECTURE.md](Backend%20inti/ARCHITECTURE.md)—including moving pagination/aggregations into SQL, enforcing retention policies, adding durable task queues and shared rate limits, enabling TLS with `ORIGIN=https://...`, and restricting `MONITOR_HOSTS` with network egress controls.

---

<p align="center">
  <strong>ResolveOps AI</strong> · <a href="https://resolveops-judges.onrender.com/">Live Demo</a> · <a href="https://github.com/pardhu17k-dev/-ResolveOps---AI-Hack-With-Hyderabad">GitHub Repository</a>
</p>
