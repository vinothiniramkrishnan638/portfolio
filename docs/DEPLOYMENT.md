# Deployment Guide (`vinothinidomainname.com`)

This guide walks through deploying **Vinothini R — 3D AI Developer Portfolio** (`vinothini-3d-portfolio`) on free/open-source infrastructure and connecting the custom domain **`vinothinidomainname.com`**:

- **GitHub Repository (public, MIT):** [github.com/vinothiniramkrishnan638/vinothini-3d-portfolio](https://github.com/vinothiniramkrishnan638/vinothini-3d-portfolio)
- **Database (free forever, no credit card):** **TiDB Cloud Starter** (MySQL-compatible, TLS required)
- **Backend API (free tier):** FastAPI on [Render project `prj-d9cs7fe1a83c739oo6sg`](https://dashboard.render.com/project/prj-d9cs7fe1a83c739oo6sg) using [`render.yaml`](../render.yaml) (`vinothini-3d-portfolio-api`)
- **Frontend UI (free tier):** React + Vite + Three.js on [Vercel (`vinothini-projects`)](https://vercel.com/vinothini-projects) using [`frontend/vercel.json`](../frontend/vercel.json)
- **Self-Hosted Alternative:** Docker Compose + optional local Ollama

> **Windows PowerShell Note:** If script execution policy blocks `npm`, use `npm.cmd` and `npx.cmd` instead of `npm` and `npx`.

---

## 1. GitHub Repository Setup

1. Ensure the public MIT repository exists at [`https://github.com/vinothiniramkrishnan638/vinothini-3d-portfolio`](https://github.com/vinothiniramkrishnan638/vinothini-3d-portfolio).
2. Verify `.env` and `*.db` files (such as `backend/portfolio_dev.db`) are **not** staged (`git status`).
3. Push the project from `C:\Users\Vinothini R\.gemini\antigravity\scratch\vinothini-3d-portfolio`:
   ```bash
   git init
   git add .
   git commit -m "feat: initial Vinothini R 3D AI portfolio"
   git branch -M main
   git remote add origin https://github.com/vinothiniramkrishnan638/vinothini-3d-portfolio.git
   git push -u origin main
   ```
4. Check the **Actions** tab to confirm `.github/workflows/ci.yml` passes both **Frontend Build** and **Backend Compile & Tests**.

---

## 2. Managed Free MySQL-Compatible Database Setup

The backend uses **10 InnoDB `utf8mb4` tables**: `admin_users`, `profiles`, `projects`, `skills`, `experiences`, `educations`, `certifications`, `contact_messages` (including nullable reply tracking columns), `ai_chat_logs`, and `ai_tool_logs`.

> **Free-tier reality check:** No managed cloud host offers 1 TB of free MySQL storage forever (and Aiven retired its free MySQL tier). **TiDB Cloud Starter** is the best non-expiring option for this portfolio: **5 GiB row + 5 GiB columnar per instance, up to 5 instances free forever (no credit card required, TLS enforced)** — up to 25 GiB row storage (+ 25 GiB columnar) across 5 instances, which is thousands of times more than a portfolio needs.
>
> **Alternatives:**
> - **Oracle Cloud Always Free MySQL HeatWave:** 50 GB free forever (requires account verification/card on signup and regional capacity).
> - **Raff:** 2 GB free MySQL-compatible tier option.

### Recommended: TiDB Cloud Starter Setup

1. Sign up at [tidbcloud.com](https://tidbcloud.com/) (no credit card needed) and click **Create Cluster** -> select **Starter** (free tier).
2. Choose the nearest region (e.g., Singapore `ap-southeast-1` for India) and create the cluster.
3. Open the cluster **SQL Editor** (or connect via MySQL CLI) and create the database:
   ```sql
   CREATE DATABASE IF NOT EXISTS portfolio_db
     CHARACTER SET utf8mb4
     COLLATE utf8mb4_unicode_ci;
   ```
4. Click **Connect** -> choose **SQLAlchemy / PyMySQL** (or copy the standard `mysql://` connection string), generate a password, and select database **`portfolio_db`**.
5. URL-encode any special characters in the password (`@`, `:`, `/`, `#`, `?`, `%`).
6. Copy the URL — either format works cleanly:
   ```text
   mysql://<USER>:<PASSWORD>@<HOST>:4000/portfolio_db
   # or
   mysql+pymysql://<USER>:<PASSWORD>@<HOST>:4000/portfolio_db
   ```
   > **Automatic TLS & URL Normalization:** The backend automatically converts `mysql://` to `mysql+pymysql://`, strips incompatible URL query args (`ssl_ca`, `ssl_verify_cert`, `ssl_verify_identity`, `ssl-mode`, `ssl_mode`, `ssl`), and enables verified TLS via `certifi` whenever `DB_SSL_ENABLED=auto` sees a `tidbcloud.com` host (or SSL query params). You do **not** need to mount a CA file on Render.
7. Leave `AUTO_CREATE_TABLES=true` and `AUTO_SEED=true` on first startup — FastAPI automatically creates all 10 tables and seeds Vinothini R's profile, 5 projects, 18 skills, 2 experience items, 2 education entries, 2 certifications, and initial admin user. *(You can also run `database/schema.sql` and `database/seed.sql` manually in the TiDB SQL Editor if preferred.)*

---

## 3. Deploy Backend on Render (FastAPI)

The repository includes a ready-to-use Blueprint at [`render.yaml`](../render.yaml) targeting your Render project: [`https://dashboard.render.com/project/prj-d9cs7fe1a83c739oo6sg`](https://dashboard.render.com/project/prj-d9cs7fe1a83c739oo6sg).

1. Open [Render](https://dashboard.render.com/project/prj-d9cs7fe1a83c739oo6sg) -> **Add new** -> **Blueprint** (or **Web Service** linked to `vinothiniramkrishnan638/vinothini-3d-portfolio`, Root Directory: `backend`).
2. Render detects `render.yaml` (`vinothini-3d-portfolio-api`, `rootDir: backend`, `plan: free`, `healthCheckPath: /health`).
3. Confirm / fill in environment variables:
   - `DATABASE_URL`: your TiDB Cloud Starter `mysql://...` or `mysql+pymysql://...` URL pointing to `portfolio_db`
   - `DB_SSL_ENABLED`: `"auto"` (already set in `render.yaml`; auto-enables verified TLS for TiDB Cloud)
   - `DB_SSL_CA`: `""` (leave blank to use `certifi` CA bundle)
   - `AUTO_CREATE_TABLES`: `"true"` and `AUTO_SEED`: `"true"`
   - `CORS_ORIGINS`: temporarily `http://localhost:5173` (update to your Vercel / `vinothinidomainname.com` origin in Step 5)
   - `ADMIN_EMAIL`: your private admin login email (e.g., `vinothiniramkrishnan638@gmail.com`)
   - `ADMIN_PASSWORD`: a strong unique password (do **not** use dev defaults)
   - `ADMIN_NAME`: `"Vinothini R"` (already set)
   - `JWT_SECRET_KEY`: auto-generated by Render (`generateValue: true`)
   - `AI_PROVIDER`: `"demo"` initially so the portfolio ships cleanly with zero API keys! *(Later, add `GEMINI_API_KEY` or `GROQ_API_KEY` and change `AI_PROVIDER` to `auto`, `gemini`, or `groq`.)*
   - **Optional SMTP replies** (`SMTP_HOST`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM_EMAIL`; defaults `SMTP_PORT=587`, `SMTP_USE_TLS=true`): leave blank for Save-Only mode (replies still persist in TiDB and offer Copy / Open in Gmail Web). For Gmail SMTP, enable 2-Step Verification and generate a 16-character **App Password** — never use your regular account password.
4. Click **Apply** and verify the health endpoint:
   ```bash
   curl https://<your-render-service>.onrender.com/health
   ```
   Expected JSON:
   ```json
   {"status":"ok","database":"mysql","ai_provider":"demo"}
   ```

> **Note:** Render free-tier web services sleep after inactivity; the first request after idle may take ~30–50 seconds.

---

## 4. Deploy Frontend on Vercel (React + Vite)

[`frontend/vercel.json`](../frontend/vercel.json) configures Vite build output, SPA route rewrites (`/ai-lab`, `/admin`), immutable asset caching, and HTTP security headers.

1. Open your Vercel team: [`https://vercel.com/vinothini-projects`](https://vercel.com/vinothini-projects) -> **Add New Project**.
2. Import [`vinothiniramkrishnan638/vinothini-3d-portfolio`](https://github.com/vinothiniramkrishnan638/vinothini-3d-portfolio).
3. Set **Root Directory** to `frontend`.
4. Confirm settings (auto-detected from `frontend/vercel.json`):
   - **Framework Preset:** Vite
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
5. Add Environment Variable:
   - `VITE_API_URL` = `https://<your-render-service>.onrender.com` *(no trailing slash)*
6. Click **Deploy** and test `/`, `/#education`, `/ai-lab`, `/admin`, and a direct browser refresh on `/ai-lab`.

---

## 5. Custom Domain DNS (`vinothinidomainname.com`) & CORS Checklist

### A. Connect `vinothinidomainname.com` in Vercel

1. In Vercel (`vinothini-projects`) -> **Project Settings** -> **Domains**, add:
   - `vinothinidomainname.com`
   - `www.vinothinidomainname.com` *(recommended: set redirect between `www` and apex)*
2. In your DNS registrar (Namecheap, GoDaddy, Cloudflare, etc.), add the exact DNS records Vercel displays:
   - **Apex (`@`):** `A` record pointing to Vercel's IP shown in the dashboard (commonly `76.76.21.21`)
   - **Subdomain (`www`):** `CNAME` record pointing to `cname.vercel-dns.com` *(or the exact target Vercel specifies)*
   - *(If using Cloudflare DNS, start with DNS-only / grey cloud during SSL verification so Vercel can issue certificates cleanly.)*
3. Wait for DNS propagation and confirm Vercel marks both domains **Valid Configuration** with automatic HTTPS/SSL active.
4. *(Optional)* To serve the API from `api.vinothinidomainname.com`, add the custom domain in Render -> **Settings** -> **Custom Domains**, create the `CNAME` record pointing `api` to your `*.onrender.com` host, then update `VITE_API_URL=https://api.vinothinidomainname.com` in Vercel and **redeploy**.

### B. Update Render `CORS_ORIGINS` & Verify End-to-End

1. In Render -> **Environment**, update:
   ```env
   CORS_ORIGINS=https://vinothinidomainname.com,https://www.vinothinidomainname.com
   ```
   *(Before your custom domain points live, use your `https://<project>.vercel.app` origin; you can keep both comma-separated with no trailing slashes and never `*`.)*
2. Save changes so Render restarts with the updated allow-list.
3. Verify in browser DevTools Network tab:
   - `GET /api/portfolio` -> `200 OK` (returns `profile`, `projects`, `skills`, `experience`, `education`, `certifications`)
   - `GET /api/education` & `GET /api/certifications` -> `200 OK`
   - `GET /api/ai/status` -> `200 OK` (`active_provider: "demo"` initially)
   - `POST /api/contact` submits cleanly with zero CORS errors
   - `POST /api/auth/login` works on `/admin` with your configured `ADMIN_EMAIL` / `ADMIN_PASSWORD`
4. Confirm `AUTO_SEED=true` populated all 10 tables (after customizing in `/admin`, you may set `AUTO_SEED=false` if preferred).

---

## 6. Self-Hosted Docker Compose + Ollama Guide

To run everything on a single VPS or workstation with Docker:

1. Copy the environment template:
   - PowerShell: `Copy-Item .env.example .env`
   - macOS/Linux: `cp .env.example .env`
2. Edit `.env` and set **strong unique values** for:
   - `MYSQL_ROOT_PASSWORD` and `MYSQL_PASSWORD`
   - `JWT_SECRET_KEY` (`python -c "import secrets; print(secrets.token_urlsafe(48))"`)
   - `ADMIN_EMAIL`, `ADMIN_PASSWORD`, and `ADMIN_NAME=Vinothini R`
   - `CORS_ORIGINS=https://vinothinidomainname.com,https://www.vinothinidomainname.com` (or `http://localhost:8080` locally)
   - `DB_SSL_ENABLED=false` is set automatically inside `docker-compose.yml` for the local `db` container (no TLS needed on the internal Docker bridge network).
   - Keep `VITE_API_URL=` empty so Nginx proxies `/api/` and `/health` to `backend:8000` on the same origin.
   - Optional: configure `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD` (use a Gmail **App Password** if using `smtp.gmail.com`), `SMTP_FROM_EMAIL`, and `SMTP_USE_TLS=true` to send admin message replies directly over email. Leave blank for Save-Only mode.
3. Start the core stack (MySQL 8 + FastAPI + React/Nginx):
   ```bash
   docker compose up -d --build
   ```
   Open `http://localhost:8080`.
4. **Optional — Enable Local AI with Ollama (no API keys required):**
   - Set in `.env`:
     ```env
     AI_PROVIDER=ollama
     OLLAMA_BASE_URL=http://ollama:11434
     OLLAMA_MODEL=llama3.2
     ```
   - Start with the `local-ai` profile:
     ```bash
     docker compose --profile local-ai up -d --build
     ```
   - Pull the model once (stored in `ollama_data` volume):
     ```bash
     docker compose --profile local-ai exec ollama ollama pull llama3.2
     ```
   - Verify `http://localhost:8080/api/ai/status` reports `active_provider: "ollama"`.
5. For public hosting, terminate HTTPS in front of port `8080` using Caddy, Traefik, or Certbot + Nginx, and do **not** expose port `3306` or `11434` directly to the internet.

---

## 7. Security & Privacy Checklist

Before going live on `vinothinidomainname.com`:

- [ ] **Change default admin credentials:** Set a strong, unique `ADMIN_EMAIL` and `ADMIN_PASSWORD` via environment variables (never leave dev defaults).
- [ ] **Strong `JWT_SECRET_KEY`:** At least 32 random bytes (`python -c "import secrets; print(secrets.token_urlsafe(48))"`).
- [ ] **Strict `CORS_ORIGINS`:** Allow only your real HTTPS origin(s), never `*` and no trailing slashes.
- [ ] **No secrets or phone numbers committed:** Verify `.env`, API keys, `SMTP_PASSWORD` / App Passwords, SQLite `.db` files (`backend/portfolio_dev.db`), and personal phone numbers are absent from Git history and public UI/docs.
- [ ] **Verified database TLS:** Keep `DB_SSL_ENABLED=auto` (or `true`) for TiDB Cloud Starter and any remote MySQL host.
- [ ] **Least-privilege DB user:** Never use `root` in a self-hosted application `DATABASE_URL`.
- [ ] **HTTPS everywhere:** Enforce TLS for both `vinothinidomainname.com` and the Render API origin.
- [ ] **AI API spend caps:** When switching from `AI_PROVIDER=demo` to Gemini/OpenAI/Groq, set usage quotas/alerts in your provider dashboard.
- [ ] **Backups:** Export periodic `mysqldump` backups from TiDB Cloud Starter or self-hosted `mysql_data`.
- [ ] **Restrict internal ports:** Keep MySQL `3306` and Ollama `11434` firewalled/internal in self-hosted deployments.
