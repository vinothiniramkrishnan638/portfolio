# Vinothini R — 3D AI Developer Portfolio

[![Website](https://img.shields.io/badge/Live-Vercel-22d3ee.svg)](https://vinothini-3d-portfolio.vercel.app)
[![License: MIT](https://img.shields.io/badge/License-MIT-8b5cf6.svg)](LICENSE)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React%2018%20%2B%20Three.js-61dafb.svg)](https://react.dev/)
[![MySQL 8](https://img.shields.io/badge/Database-MySQL%208-4479a1.svg)](https://www.mysql.com/)
[![CI](https://img.shields.io/badge/CI-GitHub%20Actions-10b981.svg)](.github/workflows/ci.yml)

Full-stack **3D AI-Powered Developer Portfolio** for **Vinothini R** ([vinothini-3d-portfolio.vercel.app](https://vinothini-3d-portfolio.vercel.app)) — **Full Stack Developer** (`React JS · Python FastAPI · MySQL`), based in Erode, Tamil Nadu.

> Full Stack Developer building multi-module web applications with React JS (Vite), Python FastAPI, MySQL, SQLAlchemy 2.0, and Pydantic v2. Shipped a live three-role delivery platform featuring separate JWT authentication, role-based access control, and cloud deployment on Vercel, Render, and Aiven. Experienced optimizing high-traffic APIs via pagination, MySQL indexing, separate list/detail endpoints, and skeleton loading, and independently turning written specifications into debugged, tested modules.

- **Live Portfolio:** [vinothini-3d-portfolio.vercel.app](https://vinothini-3d-portfolio.vercel.app)
- **Live API Health:** [vinothini-3d-portfolio-api.onrender.com/health](https://vinothini-3d-portfolio-api.onrender.com/health)
- **Source Code:** [github.com/vinothiniramkrishnan638/portfolio](https://github.com/vinothiniramkrishnan638/portfolio)
- **GitHub Profile:** [github.com/vinothiniramkrishnan638](https://github.com/vinothiniramkrishnan638)
- **LinkedIn:** [linkedin.com/in/vinothini-ramakrishnan-111b8b333](https://www.linkedin.com/in/vinothini-ramakrishnan-111b8b333)
- **Email:** [vinothiniramkrishnan638@gmail.com](mailto:vinothiniramkrishnan638@gmail.com)

---

## Features

- **Scroll-Driven 3D Experience** — Interactive Three.js / React Three Fiber scene with glowing geometric centerpiece, orbital rings, drifting starfield particles, smooth scroll camera interpolation, mouse parallax, reduced-motion support, and a graceful WebGL error boundary fallback.
- **Dynamic Portfolio & Contact System** — Hero, About, filterable Projects with detail modal, 18-skill proficiency matrix, Experience timeline, **Education & Certifications** (`#education`), and Contact form persisted in MySQL 8.
- **Portfolio-Grounded AI Assistant** — Floating glass chat drawer (`AIChatWidget`) grounded in live profile, project, skill, experience, education, and certification rows from the database.
- **Interactive AI Tools Lab (`/ai-lab`)** — Three live utility tools with session history:
  - **Code Explainer** (summary, step-by-step breakdown, complexity, improvements)
  - **Resume / JD Matcher** (0–100 score gauge, matching/missing skills, tailored bullets)
  - **Idea / Prompt Enhancer** (structured prompt, system prompt, improvements, variations)
- **Protected Admin Dashboard (`/admin`)** — Single-owner JWT-authenticated CMS to manage Profile, Projects, Skills, Experience, **Education**, **Certifications**, Contact Inbox (**in-app Reply Composer** with DB history, optional SMTP sending, AI reply drafting, Copy & Open in Gmail Web), AI Chat/Tool Logs, plus **one-click "Generate with AI"** project drafting.
- **Zero-Key Demo Mode** — Runs cleanly out of the box with no API keys required; plug in Gemini, OpenAI, Groq, or local Ollama anytime via `.env`.

### Featured Projects Included in Seed Data

1. **Village Fresh — Farm Products Delivery Platform** (*Full-Stack*) — Live 8-module platform with 3 independent JWT auth systems (Customer, Admin, Delivery Partner), RBAC dashboards, cart/checkout/order tracking, deployed on Vercel + Render + Aiven.
2. **BIXOO — Order List Performance Optimization** (*Backend*) — Bounded pagination, indexed MySQL queries, slim list/detail endpoints, and skeleton loading states.
3. **Admin Operations Portal** (*Frontend*) — Nested/protected React Router views, Admin & Staff RBAC, lazy-loaded routes, error boundaries, and unsaved-changes guards.
4. **Shopping Cart Management (Redux Toolkit)** (*Frontend*) — Centralized `configureStore` / `createSlice` cart state with live quantity/subtotal/total calculations.
5. **3D AI Developer Portfolio** (*AI & Full-Stack*) — Live at [vinothini-3d-portfolio.vercel.app](https://vinothini-3d-portfolio.vercel.app): Three.js/R3F UI, FastAPI, MySQL 8 / TiDB Cloud, pluggable multi-provider AI, Docker Compose, Render, and Vercel.

### Experience Included in Seed Data

1. **Full Stack Developer Intern — Stackly** (`Jan 2026 – Oct 2026`, India) — Developed full-stack modules across React JS, Python FastAPI, and MySQL from requirements through implementation, deployment, and verification; completed and deployed a multi-role farm delivery platform across eight modules; resolved defects and independently verified each module against written specifications.
2. **BI Developer — Sentient Scripts Pvt. Ltd.** (`Aug 2024 – Oct 2024`, India) — Supported reporting and data analysis initiatives.

---

## Architecture

```mermaid
flowchart LR
    Visitor["Visitor / Admin Browser"] --> FE["React 18 + Vite + Three.js"]
    FE -->|"REST /api & /health"| Proxy["Vite Dev Proxy / Nginx / HTTPS"]
    Proxy --> BE["FastAPI Backend"]
    BE --> DB["MySQL 8 (10 Tables: Portfolio, Education, Certs, Logs)"]
    BE --> AI["AI Service Router"]
    AI --> Gemini["Google Gemini REST"]
    AI --> OpenAI["OpenAI REST"]
    AI --> Groq["Groq REST"]
    AI --> Ollama["Ollama Local LLM"]
    AI --> Demo["Deterministic Demo Fallback"]
```

Database schema (`database/schema.sql`) defines **10 InnoDB `utf8mb4` tables**: `admin_users`, `profiles`, `projects`, `skills`, `experiences`, `educations`, `certifications`, `contact_messages` (including nullable reply tracking columns `reply_subject`, `reply_body`, `replied_at`, `reply_delivery`), `ai_chat_logs`, and `ai_tool_logs`.

For existing deployed MySQL / TiDB Cloud instances, run the idempotent sync script **`database/sync_resume_2026.sql`** to update `profiles`, `projects`, `skills`, and `experiences` (Stackly & Sentient Scripts) while leaving `admin_users`, `contact_messages`, `ai_chat_logs`, `ai_tool_logs`, `educations`, and `certifications` untouched.

---

## Tech Stack

| Layer | Technologies |
| --- | --- |
| **Frontend** | React 18, Vite 5, React Router 6, Three.js, `@react-three/fiber`, `@react-three/drei`, Lucide Icons, plain modern CSS (design tokens, glassmorphism) |
| **Backend** | Python 3.12+ (tested locally on 3.14), FastAPI, Pydantic v2, SQLAlchemy 2.0, PyMySQL, PyJWT, HTTPX, Uvicorn |
| **Database** | MySQL 8 (InnoDB, `utf8mb4`) in Docker/production; SQLite supported seamlessly for local dev & pytest |
| **AI Providers** | Google Gemini, OpenAI, Groq, Ollama (local), or deterministic demo fallback |
| **DevOps & Hosting** | Docker, Docker Compose, Nginx, GitHub Actions CI, Render (`render.yaml`), Vercel (`frontend/vercel.json`) |

---

## Quick Start (Local Development)

### Prerequisites

- **Python 3.12+**
- **Node.js 20+**
- **MySQL 8** *(optional for quick try-out — SQLite works out of the box)*

> **Windows PowerShell Note:** If your PowerShell ExecutionPolicy blocks `npm.ps1`, run `npm.cmd` and `npx.cmd` instead of `npm` and `npx`.

### 1. Configure Environment Variables

**Windows PowerShell:**
```powershell
cd "C:\Users\Vinothini R\.gemini\antigravity\scratch\vinothini-3d-portfolio"
Copy-Item .env.example .env
```

**macOS / Linux:**
```bash
cd portfolio  # local workspace folder may be vinothini-3d-portfolio
cp .env.example .env
```

Edit `.env` to set `DATABASE_URL` (MySQL 8 or `sqlite:///./portfolio.db` for an instant local DB without installing MySQL), strong `JWT_SECRET_KEY` / `ADMIN_PASSWORD`, and an optional AI key (e.g. `GEMINI_API_KEY`).

### 2. Start the FastAPI Backend

**Windows PowerShell:**
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000
```

**macOS / Linux:**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000
```

- Health check: `http://localhost:8000/health`
- Interactive OpenAPI docs: `http://localhost:8000/docs`

### 3. Start the React Frontend

Open a second terminal:

**Windows PowerShell:**
```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

**macOS / Linux:**
```bash
cd frontend
npm install
npm run dev
```

- App URL: `http://localhost:5173` (Vite proxies `/api` and `/health` to `http://localhost:8000`)
- AI Tools Lab: `http://localhost:5173/ai-lab`
- Admin Dashboard: `http://localhost:5173/admin`

### 4. Run Backend Tests (SQLite, No MySQL Required)

**Windows PowerShell:**
```powershell
cd backend
$env:DATABASE_URL="sqlite:///./test_local.db"; $env:AI_PROVIDER="demo"; pytest -v
```

**macOS / Linux:**
```bash
cd backend
DATABASE_URL=sqlite:///./test_local.db AI_PROVIDER=demo pytest -v
```

---

## Quick Start (Docker Compose)

Run the full **MySQL 8 + FastAPI + React/Nginx** stack with one command:

```bash
cp .env.example .env          # PowerShell: Copy-Item .env.example .env
# Edit .env with strong passwords and optional AI API keys
docker compose up -d --build
```

- Frontend (Nginx + SPA + `/api` proxy): `http://localhost:8080`
- Backend API directly: `http://localhost:8000`
- MySQL 8: `localhost:3306` (auto-initialized from `database/schema.sql` and `database/seed.sql`)

To stop and clean up:

```bash
docker compose down           # Add -v to delete MySQL/Ollama volumes
```

---

## Local AI Setup (Ollama — Optional, Free & Private)

You can run open-weight models locally with zero API keys or external data sharing.

### Option A: Ollama in Docker Compose

1. Update `.env`:
   ```env
   AI_PROVIDER=ollama
   OLLAMA_BASE_URL=http://ollama:11434
   OLLAMA_MODEL=llama3.2
   ```
2. Start the stack with the `local-ai` profile:
   ```bash
   docker compose --profile local-ai up -d --build
   ```
3. Pull the model into the persistent volume:
   ```bash
   docker compose --profile local-ai exec ollama ollama pull llama3.2
   ```

### Option B: Ollama Installed on Your Host Machine

1. Install Ollama from [ollama.com](https://ollama.com/) and pull a model:
   ```bash
   ollama pull llama3.2
   ```
2. Set in `.env`:
   ```env
   AI_PROVIDER=ollama
   OLLAMA_BASE_URL=http://localhost:11434
   OLLAMA_MODEL=llama3.2
   ```
3. Restart the backend and check `GET /api/ai/status`.

---

## Environment Variables

| Variable | Default | Description |
| --- | --- | --- |
| `DATABASE_URL` | `mysql+pymysql://portfolio:portfolio@localhost:3306/portfolio_db` | SQLAlchemy DB URL (`mysql://` is auto-normalized to `mysql+pymysql://`; SQLite `sqlite:///./portfolio.db` supported) |
| `DB_SSL_ENABLED` | `auto` | `auto` \| `true` \| `false` — `auto` enables verified TLS (via `certifi`) for TiDB Cloud or SSL query params; `false` for local Docker MySQL |
| `DB_SSL_CA` | `""` | Optional custom CA PEM file path for MySQL TLS (defaults to `certifi` bundle) |
| `AUTO_CREATE_TABLES` | `true` | Auto-create tables via SQLAlchemy on startup |
| `AUTO_SEED` | `true` | Auto-seed Vinothini's profile, projects, skills, experience, education, certifications, and admin user if empty |
| `JWT_SECRET_KEY` | *(dev-only fallback)* | Signing secret for admin JWTs — **set a 32+ char random secret in production** |
| `JWT_ALGORITHM` | `HS256` | JWT signing algorithm |
| `JWT_EXPIRE_MINUTES` | `1440` | JWT token lifetime in minutes (default 24 hours) |
| `CORS_ORIGINS` | `http://localhost:5173,http://localhost:3000,http://localhost:8080` | Comma-separated allowed frontend origins (set `https://vinothini-3d-portfolio.vercel.app` in prod) |
| `ADMIN_EMAIL` | `admin@example.com` | Initial seeded admin email |
| `ADMIN_PASSWORD` | *(dev-only fallback)* | Initial seeded admin password — **MUST be changed via env vars in production** |
| `ADMIN_NAME` | `Vinothini R` | Initial seeded admin display name |
| `AI_PROVIDER` | `auto` | `auto` \| `gemini` \| `openai` \| `groq` \| `ollama` \| `demo` |
| `GEMINI_API_KEY` | `""` | Google Gemini API key (free tier available) |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Gemini model ID |
| `OPENAI_API_KEY` | `""` | OpenAI API key |
| `OPENAI_MODEL` | `gpt-4o-mini` | OpenAI model ID |
| `GROQ_API_KEY` | `""` | Groq API key (OpenAI-compatible endpoint) |
| `GROQ_MODEL` | `llama-3.3-70b-versatile` | Groq model ID |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama base URL (`http://ollama:11434` inside Docker Compose) |
| `OLLAMA_MODEL` | `llama3.2` | Local Ollama model name |
| `SMTP_HOST` | `""` | Optional SMTP server (e.g. `smtp.gmail.com`); blank keeps Reply Composer in save-only mode |
| `SMTP_PORT` | `587` | SMTP port (587 for STARTTLS) |
| `SMTP_USER` | `""` | SMTP login username / email |
| `SMTP_PASSWORD` | `""` | SMTP password (**for Gmail, use a 16-character App Password with 2FA enabled**) |
| `SMTP_FROM_EMAIL` | `""` | Sender email address for admin replies |
| `SMTP_USE_TLS` | `true` | Enable STARTTLS for SMTP connections |
| `VITE_API_URL` | `""` | Frontend build-time backend origin (leave empty for local/Nginx proxy; set on Vercel) |

*See [`.env.example`](.env.example) for the complete annotated template (including optional `MYSQL_*` vars for Docker Compose).*

---

## API Overview

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/health` | Public | Service health, DB engine (`mysql`/`sqlite`), active AI provider |
| `GET` | `/api/portfolio` | Public | Combined profile, projects, skills, experience, education, and certifications |
| `GET` | `/api/projects`, `/api/projects/{id}` | Public | List projects or fetch single project details |
| `GET` | `/api/skills`, `/api/experience` | Public | List skills and experience timeline entries |
| `GET` | `/api/education`, `/api/certifications` | Public | List education history and certifications |
| `POST` | `/api/contact` | Public | Submit contact message |
| `GET` | `/api/ai/status` | Public | Active AI provider, configured providers, model, demo mode flag |
| `POST` | `/api/ai/chat` | Public | Portfolio-grounded AI chat (logs to `ai_chat_logs`) |
| `POST` | `/api/ai/tools/code-explain` | Public | AI Code Explainer tool |
| `POST` | `/api/ai/tools/resume-match` | Public | AI Resume / Job Description Matcher |
| `POST` | `/api/ai/tools/prompt-enhance` | Public | AI Idea / Prompt Enhancer |
| `POST` | `/api/auth/login` | Public | Authenticate admin and receive Bearer JWT |
| `GET` | `/api/auth/me` | Bearer JWT | Return current authenticated admin |
| `GET` | `/api/admin/stats` | Bearer JWT | Counts for projects, skills, experience, education, certifications, messages, AI logs |
| `PUT` | `/api/admin/profile` | Bearer JWT | Update developer profile |
| `POST/PUT/DELETE` | `/api/admin/projects`, `/{id}` | Bearer JWT | Create, update, or delete projects |
| `POST/PUT/DELETE` | `/api/admin/skills`, `/{id}` | Bearer JWT | Create, update, or delete skills |
| `POST/PUT/DELETE` | `/api/admin/experience`, `/{id}` | Bearer JWT | Create, update, or delete experience items |
| `POST/PUT/DELETE` | `/api/admin/education`, `/{id}` | Bearer JWT | Create, update, or delete education entries |
| `POST/PUT/DELETE` | `/api/admin/certifications`, `/{id}` | Bearer JWT | Create, update, or delete certifications |
| `GET/PATCH/DELETE` | `/api/admin/messages`, `/{id}` | Bearer JWT | View inbox, mark read/unread, delete messages |
| `POST` | `/api/admin/messages/{id}/reply` | Bearer JWT | Persist reply (`saved`/`smtp`), auto-mark read, optionally send via SMTP |
| `GET` | `/api/admin/ai-logs` | Bearer JWT | Inspect AI chat and tool run logs |
| `POST` | `/api/admin/ai/generate-project` | Bearer JWT | Draft project copy, tech stack, and highlights with AI |
| `POST` | `/api/admin/ai/draft-reply` | Bearer JWT | Draft a contact reply with AI (`professional`/`friendly`/`concise` tones) |

---

## Admin Setup & Security Note

> **Important:** The backend seeds an initial admin account using `ADMIN_EMAIL` and `ADMIN_PASSWORD` only when `admin_users` is empty. **Default development credentials MUST be changed via environment variables (`ADMIN_EMAIL`, `ADMIN_PASSWORD`, and a strong `JWT_SECRET_KEY`) before deploying to any public environment.**

---

## Cloud Deployment

Live deployment is running on **Vercel** (`https://vinothini-3d-portfolio.vercel.app`) + **Render** (`https://vinothini-3d-portfolio-api.onrender.com`) + **TiDB Cloud Starter**. Follow the step-by-step free-tier deployment guide in **[docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)** covering:

1. GitHub repository & CI checks (`https://github.com/vinothiniramkrishnan638/portfolio`)
2. Managed free-forever MySQL-compatible DB (**TiDB Cloud Starter** — TLS auto-enabled, all 10 tables; plus Oracle Cloud Always Free HeatWave & Raff alternatives, and `database/sync_resume_2026.sql` for updating existing DBs)
3. FastAPI backend on **Render** via [`render.yaml`](render.yaml) (`vinothini-3d-portfolio-api`, starting in `AI_PROVIDER=demo` mode) + optional **UptimeRobot** 10-minute `/health` keep-alive ping
4. React/Vite frontend on **Vercel** (`https://vercel.com/vinothini-projects`) via [`frontend/vercel.json`](frontend/vercel.json)
5. CORS & environment checklist, optional future custom domain DNS setup, self-hosted Docker Compose + Ollama guide, and security checklist

---

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a Pull Request.

## License

This project is open source and licensed under the [MIT License](LICENSE) — Copyright (c) 2026 Vinothini R.
