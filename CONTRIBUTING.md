# Contributing

Thanks for checking out **Vinothini R — 3D AI Developer Portfolio** ([vinothini-3d-portfolio.vercel.app](https://vinothini-3d-portfolio.vercel.app))! This repository is open source under the [MIT License](LICENSE). Contributions that improve visual polish, accessibility, AI tooling, tests, or documentation are welcome.

## Development Workflow

1. **Fork** this repository and clone your fork.
2. **Create a branch** for your change:
   ```bash
   git checkout -b feat/your-short-description
   ```
3. **Set up locally** following the Quick Start in [README.md](README.md).
   - **Windows PowerShell note:** If script execution policy blocks `npm`, use `npm.cmd` and `npx.cmd`.
4. **Make focused changes** and keep secrets/credentials out of commits (`.env` is gitignored).
5. **Verify before opening a Pull Request**:
   - Backend checks (SQLite works out of the box — no MySQL required for tests):
     ```bash
     cd backend
     python -m compileall -q app tests
     DATABASE_URL=sqlite:///./test_local.db AI_PROVIDER=demo pytest -v
     ```
     On Windows PowerShell:
     ```powershell
     cd backend
     python -m compileall -q app tests
     $env:DATABASE_URL="sqlite:///./test_local.db"; $env:AI_PROVIDER="demo"; pytest -v
     ```
   - Frontend build:
     ```bash
     cd frontend
     npm ci        # or npm.cmd ci on restricted PowerShell
     npm run build # or npm.cmd run build
     ```
6. **Commit and push** using clear, concise commit messages (Conventional Commits such as `feat:`, `fix:`, `docs:`, `chore:` are encouraged).
7. **Open a Pull Request** describing:
   - What changed and why
   - How you verified it (tests/build output)
   - Screenshots or short recordings for UI/3D changes

## Conventions

- **Frontend:** Plain modern CSS with design tokens from `frontend/src/styles/variables.css` (no Tailwind). Keep WebGL/3D features accessible with `prefers-reduced-motion` support and error boundaries.
- **Backend:** FastAPI + SQLAlchemy 2.0 compatible with both MySQL 8 and SQLite (avoid MySQL-only column types when portable types work across all 10 tables including `educations` and `certifications`). Keep new env vars documented in `.env.example` and `README.md`.
- **AI Providers:** Always keep deterministic demo fallback working cleanly when no API key is configured or an upstream provider times out.
- **Privacy & Security:** Never hardcode real API keys, tokens, production passwords, or personal phone numbers anywhere in code, SQL, tests, or docs. Use environment variables with safe placeholders.

## Reporting Bugs & Feature Requests

Open a GitHub issue with steps to reproduce, expected vs. actual behavior, OS/runtime versions, and relevant logs (with secrets redacted).
