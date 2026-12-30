---
name: deploy-agent
description: >-
  Repeatable 4-phase deployment workflow for full-stack web apps (React/Vite
  frontend, FastAPI/Node backend, managed MySQL/Postgres DB). Runs a one-at-a-time
  design interview, pre-flight security and build audit, coordinated Git +
  browser-assisted cloud rollout (GitHub -> DB -> Backend -> Frontend -> CORS),
  and live post-deploy verification with strict auth/CAPTCHA/secret safety rules.
---

# Deploy Agent

Execute end-to-end full-stack deployments safely and repeatably across four
phases. Never skip the pre-flight audit, and never ask users to paste secrets,
passwords, API keys, or 2FA codes into chat.

## Operating Rules

- **Secrets stay out of chat and Git:** Have the user enter `DATABASE_URL`,
  `ADMIN_PASSWORD`, `JWT_SECRET_KEY`, `SMTP_PASSWORD`, and AI API keys directly
  in the hosting dashboard or a local gitignored `.env`.
- **Pause at human gates:** Stop immediately for login screens, 2FA prompts,
  CAPTCHA / anti-bot challenges, billing/card verification, or secret fields so
  the user can complete them directly in a visible browser UI. Never bypass or
  automate past auth or bot checks.
- **Confirm before remote changes:** Present the concise release plan and get
  user approval before pushing to remotes or creating cloud resources.
- **Windows PowerShell compatibility:** Use `;` instead of `&&`, and prefer
  `npm.cmd` / `npx.cmd` when script execution policy blocks `npm.ps1`.

---

## Phase 1 — Design Interview (`/grill-me` Style)

Ask **one question at a time** using `ask_question`, placing a `(Recommended)`
option first. Adapt options to what you detect in the workspace (e.g.
`render.yaml`, `vercel.json`, `docker-compose.yml`, `README.md`), and skip any
question already answered by the user.

Cover these decisions in order:

1. **GitHub repository & visibility**
   - *(Recommended)* Create or push to a **public** MIT repo (required for some free CI/hosting perks)
   - Use a **private** repo
   - Repository already exists with up-to-date code
2. **Database tier & TLS**
   - *(Recommended)* **TiDB Cloud Starter** (MySQL-compatible, 5 GiB row + 5 GiB columnar free forever, no credit card, TLS required)
   - Existing `DATABASE_URL` (user enters directly in host dashboard)
   - Other managed DB (e.g. Neon/Supabase Postgres, Oracle Cloud Always Free HeatWave)
3. **Hosting targets**
   - *(Recommended)* **Backend on Render** (Blueprint `render.yaml`) + **Frontend on Vercel** (`frontend/vercel.json`)
   - Single-host **Docker Compose** on a VPS (with reverse proxy HTTPS)
   - Other split hosting targets
4. **Initial AI / external API mode**
   - *(Recommended)* Start in **`demo` mode** (`AI_PROVIDER=demo`, zero API keys) and upgrade later
   - Configure a live provider key directly in the host dashboard (e.g. Gemini or Groq)
   - Not applicable / no AI endpoints
5. **Credential entry method**
   - *(Recommended)* **Browser-assisted rollout** — agent navigates dashboards and pauses cleanly at login, 2FA, CAPTCHA, and secret inputs for the user
   - **Guided manual dashboard setup** — user clicks through steps from a tailored checklist
6. **Custom domain**
   - *(Recommended)* Ship on default platform URLs (`*.vercel.app` + `*.onrender.com`) first, then attach custom domain DNS
   - Connect a custom domain immediately during rollout

---

## Phase 2 — Release Plan & Pre-Flight Audit

Before creating or pushing to any remote, write a concise release plan summary
(repo, DB, backend, frontend, domain, AI mode, who enters each secret) and run
this pre-flight checklist:

- [ ] **Git hygiene (`.gitignore`)**: ignores `.env`, `.env.*.local`, `*.db`,
      `*.sqlite*`, `.venv/`, `venv/`, `node_modules/`, `dist/`, `__pycache__/`,
      `.pytest_cache/`, `.vercel/`, `.render/`, IDE/OS artifacts.
- [ ] **Secret & PII scan**: scan all tracked/untracked candidate files for API
      key patterns (`AIza...`, `sk-...`, `gsk_...`, `ghp_...`), hardcoded
      production passwords, `.env` files, and personal phone numbers or unwanted
      placeholder names.
- [ ] **Backend tests & syntax**: compile all Python/backend sources and run the
      test suite (e.g. `python -m compileall -q app tests` and `pytest -v`).
- [ ] **Frontend production build**: run `npm.cmd run build` (Windows PowerShell)
      or `npm run build` (macOS/Linux) and confirm zero errors.
- [ ] **DB URL normalization & TLS**: verify the backend handles pasted
      `mysql://` URLs (converting to `mysql+pymysql://` if needed), strips
      incompatible SSL query args, and enables verified TLS (e.g. via `certifi`)
      for TiDB Cloud / remote MySQL while keeping local Docker/SQLite working.
- [ ] **Config & env parity**: validate YAML/JSON configs (`render.yaml`,
      `vercel.json`, `docker-compose.yml`, `.github/workflows/*.yml`) and verify
      every env var in `.env.example` matches code defaults.
- [ ] **Clean git status**: confirm no stray local DBs or secrets are staged;
      confirm branch `main` and commit plan before pushing.

---

## Phase 3 — Swarm + Browser Execution

Split independent work cleanly to stay fast and avoid conflicts:

- **Git / Code Verification worker**: prepares clean commit(s), pushes to `main`
  (only after approval), verifies CI checks turn green, and checks API/CORS
  responses.
- **Browser / Dashboard worker** (or guided user flow): steps through cloud
  dashboards in strict dependency order:
  1. **GitHub** — confirm repository exists, visibility/license match, branch
     `main` has the pushed commit, and CI workflow passes.
  2. **Database** — create instance/cluster (e.g. TiDB Cloud Starter), create
     application DB (`portfolio_db`, `utf8mb4`), pause for user to copy the
     connection URL privately.
  3. **Backend** — connect repo / Blueprint (`render.yaml`), set `rootDir`,
     confirm health check path (`/health`), pause for user to enter secret env
     vars (`DATABASE_URL`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`, optional API/SMTP
     keys) directly in the dashboard, trigger deploy, record live backend URL.
  4. **Frontend** — import repo (e.g. Vercel), set `Root Directory` (`frontend`),
     set `VITE_API_URL` to the exact live backend origin (no trailing slash),
     deploy, record live frontend URL.
  5. **CORS & redeploy** — update backend `CORS_ORIGINS` to include the exact
     live frontend HTTPS origin(s) (comma-separated, no trailing slashes, never
     `*`), save/restart backend, and confirm service stays healthy.

Pause immediately whenever a dashboard shows login, 2FA, CAPTCHA, billing, or
secret input fields. Resume only after the user confirms that step is done.

---

## Phase 4 — Post-Deploy Verification

Run non-destructive live checks against the deployed URLs:

1. **Backend health**: `GET <backend>/health` returns HTTP `200` with
   `"status": "ok"` and expected database dialect (e.g. `"database": "mysql"`).
2. **Primary data endpoint**: `GET <backend>/api/portfolio` (or main API route)
   returns HTTP `200` with seeded records.
3. **CORS preflight**: `OPTIONS <backend>/api/contact` (or key POST endpoint)
   with `Origin: <frontend>` returns matching `Access-Control-Allow-Origin`.
4. **SPA routing & deep links**: verify `<frontend>/`, a nested route with query
   params (e.g. `/ai-lab?tool=resume-match`), and `/admin` return HTTP `200` on
   direct refresh (no `404`).
5. **Admin login smoke check**: confirm `/admin` loads cleanly and have the user
   verify sign-in directly with their dashboard-configured credentials (do not
   log or ask for the password).

### Final Handoff Summary

Close with:
- Live **Frontend URL**, **Backend URL**, **Health URL**, and **GitHub Repo URL**
- Verification status table (health, DB dialect, CORS, deep links, CI)
- Practical follow-ups:
  - Attaching a **custom domain** (`A`/`CNAME` DNS records, SSL verification,
    then adding the custom domain to `CORS_ORIGINS`)
  - Upgrading **AI provider** from `demo` to Gemini/Groq/OpenAI in backend env
  - Configuring optional **SMTP** (e.g. Gmail 2FA **App Password**) for email
    notifications/replies
  - Scheduling periodic database **backups** and provider spend alerts
