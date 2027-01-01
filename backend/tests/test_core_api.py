"""Core API tests using an isolated temporary SQLite database."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.config import settings  # noqa: E402
from app.database import (  # noqa: E402
    Base,
    _build_engine_kwargs,
    _build_ssl_context,
    _normalize_database_url,
    get_db,
)
from app.main import app, ensure_contact_reply_columns  # noqa: E402
from app.models import (  # noqa: E402
    AdminUser,
    AIChatLog,
    AIToolLog,
    Certification,
    ContactMessage,
    Education,
    Experience,
    Profile,
    Project,
    SchemaMigration,
    Skill,
)
from app.security import hash_password, verify_password  # noqa: E402
from app.seed import RESUME_MIGRATION_VERSION, apply_one_time_migrations, seed_database  # noqa: E402
from sqlalchemy import inspect, text  # noqa: E402


@pytest.fixture(scope="module")
def test_session_factory(tmp_path_factory: pytest.TempPathFactory):
    tmp_dir = tmp_path_factory.mktemp("portfolio_core_test")
    db_path = tmp_dir / "test_portfolio.sqlite"
    test_engine = create_engine(
        f"sqlite:///{db_path.as_posix()}",
        connect_args={"check_same_thread": False},
        future=True,
    )
    TestingSession = sessionmaker(bind=test_engine, autocommit=False, autoflush=False)
    Base.metadata.create_all(bind=test_engine)

    with TestingSession() as db:
        seed_database(db)

    try:
        yield TestingSession
    finally:
        test_engine.dispose()


@pytest.fixture(scope="module")
def client(test_session_factory):
    orig_values = {
        "AUTO_CREATE_TABLES": settings.AUTO_CREATE_TABLES,
        "AUTO_SEED": settings.AUTO_SEED,
        "ADMIN_EMAIL": settings.ADMIN_EMAIL,
        "ADMIN_PASSWORD": settings.ADMIN_PASSWORD,
        "ADMIN_NAME": settings.ADMIN_NAME,
        "AI_PROVIDER": settings.AI_PROVIDER,
        "JWT_SECRET_KEY": settings.JWT_SECRET_KEY,
    }
    settings.AUTO_CREATE_TABLES = False
    settings.AUTO_SEED = False
    settings.ADMIN_EMAIL = "admin@example.com"
    settings.ADMIN_PASSWORD = "ChangeMe123!"
    settings.ADMIN_NAME = "Vinothini R"
    settings.AI_PROVIDER = "demo"
    settings.JWT_SECRET_KEY = "test-secret-key-that-is-at-least-32-characters-long"

    def _override_get_db():
        db = test_session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)
        for key, value in orig_values.items():
            setattr(settings, key, value)


def _auth_headers(client: TestClient) -> dict[str, str]:
    res = client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "ChangeMe123!"},
    )
    assert res.status_code == 200, res.text
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_password_hashing_roundtrip() -> None:
    hashed = hash_password("S3curePass!42")
    assert hashed.startswith("scrypt$")
    assert verify_password("S3curePass!42", hashed) is True
    assert verify_password("WrongPass", hashed) is False
    assert verify_password("S3curePass!42", "malformed-hash") is False


def test_health_and_seeded_portfolio(client: TestClient, test_session_factory) -> None:
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok", "database": "sqlite", "ai_provider": "demo"}

    portfolio = client.get("/api/portfolio")
    assert portfolio.status_code == 200
    data = portfolio.json()
    assert data["profile"]["full_name"] == "Vinothini R"
    assert data["profile"]["email"] == "vinothiniramkrishnan638@gmail.com"
    assert "three-role delivery platform" in data["profile"]["bio"]
    assert len(data["projects"]) == 5
    assert data["projects"][4]["title"] == "3D AI Developer Portfolio"
    assert data["projects"][4]["live_url"] == "https://vinothini-3d-portfolio.vercel.app"
    assert data["projects"][4]["github_url"] == "https://github.com/vinothiniramkrishnan638/portfolio"
    assert len(data["projects"][0]["highlights"]) == 3
    assert len(data["projects"][1]["highlights"]) == 2
    assert len(data["projects"][2]["highlights"]) == 2
    assert len(data["projects"][3]["highlights"]) == 1
    assert len(data["skills"]) == 18
    assert len(data["experience"]) == 1
    assert data["experience"][0]["company"] == "Sentient Scripts Pvt. Ltd."
    assert data["experience"][0]["role"] == "BI Developer"
    assert data["experience"][0]["display_order"] == 1
    assert len(data["education"]) == 2
    assert len(data["certifications"]) == 2
    assert "alex " + "rivera" not in portfolio.text.lower()
    assert "vinothinidomainname" + ".com" not in portfolio.text.lower()
    assert "full stack development " + "upskilling" not in portfolio.text.lower()
    assert "stack" + "ly" not in portfolio.text.lower()

    # Verify idempotent reseeding does not duplicate records
    with test_session_factory() as db:
        seed_database(db)
    portfolio_again = client.get("/api/portfolio").json()
    assert len(portfolio_again["projects"]) == 5
    assert len(portfolio_again["skills"]) == 18
    assert len(portfolio_again["experience"]) == 1
    assert len(portfolio_again["education"]) == 2
    assert len(portfolio_again["certifications"]) == 2


def test_public_project_skill_experience_education_certs_and_404(client: TestClient) -> None:
    projects = client.get("/api/projects")
    assert projects.status_code == 200
    first_id = projects.json()[0]["id"]

    detail = client.get(f"/api/projects/{first_id}")
    assert detail.status_code == 200
    assert detail.json()["id"] == first_id

    featured = client.get("/api/projects?featured=true")
    assert featured.status_code == 200
    assert len(featured.json()) == 4
    assert all(item["featured"] for item in featured.json())

    missing = client.get("/api/projects/99999")
    assert missing.status_code == 404

    skills = client.get("/api/skills?category=Frontend")
    assert skills.status_code == 200
    assert len(skills.json()) == 6

    exp = client.get("/api/experience")
    assert exp.status_code == 200
    assert len(exp.json()) == 1

    edu = client.get("/api/education")
    assert edu.status_code == 200
    assert len(edu.json()) == 2
    assert edu.json()[0]["degree"].startswith("MCA")

    certs = client.get("/api/certifications")
    assert certs.status_code == 200
    assert len(certs.json()) == 2
    assert "IIT-M Pravartak" in certs.json()[0]["title"]


def test_contact_submission_and_validation(client: TestClient) -> None:
    bad = client.post(
        "/api/contact",
        json={"name": "Jane", "email": "not-an-email", "subject": "Hi", "message": "Test"},
    )
    assert bad.status_code == 422

    ok = client.post(
        "/api/contact",
        json={
            "name": "Recruiter",
            "email": "recruiter@example.com",
            "subject": "Full-Stack Role",
            "message": "Interested in discussing a Full Stack Developer opportunity.",
        },
    )
    assert ok.status_code == 201
    body = ok.json()
    assert body["status"] == "received"
    assert isinstance(body["id"], int)
    assert "created_at" in body


def test_auth_login_me_and_unauthorized_guards(client: TestClient) -> None:
    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/admin/stats").status_code == 401
    assert (
        client.get("/api/admin/stats", headers={"Authorization": "Bearer invalid.token.here"}).status_code
        == 401
    )

    bad_login = client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "wrong-password"},
    )
    assert bad_login.status_code == 401

    login_res = client.post(
        "/api/auth/login",
        json={"email": "ADMIN@EXAMPLE.COM", "password": "ChangeMe123!"},
    )
    assert login_res.status_code == 200
    payload = login_res.json()
    assert payload["token_type"] == "bearer"
    assert payload["admin"]["email"] == "admin@example.com"

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {payload['access_token']}"})
    assert me.status_code == 200
    assert me.json()["name"] == "Vinothini R"


def test_admin_profile_and_project_crud_with_unique_slugs(client: TestClient) -> None:
    headers = _auth_headers(client)

    bad_prof = client.put(
        "/api/admin/profile",
        headers=headers,
        json={"full_name": "   "},
    )
    assert bad_prof.status_code == 422

    prof = client.put(
        "/api/admin/profile",
        headers=headers,
        json={"location": "Bengaluru, India"},
    )
    assert prof.status_code == 200
    assert prof.json()["location"] == "Bengaluru, India"

    # Restore original seeded location
    restore = client.put(
        "/api/admin/profile",
        headers=headers,
        json={"location": "Erode, Tamil Nadu"},
    )
    assert restore.status_code == 200

    p1 = client.post(
        "/api/admin/projects",
        headers=headers,
        json={
            "title": "Orbital Shader Lab",
            "summary": "Interactive shader playground",
            "description": "Full WebGL2 shader editor with presets.",
            "category": "Frontend",
            "tech_stack": ["Three.js", "GLSL"],
            "highlights": ["Smooth 60fps shader previews"],
            "featured": True,
            "display_order": 99,
        },
    )
    assert p1.status_code == 201
    p1_data = p1.json()
    assert p1_data["slug"] == "orbital-shader-lab"

    p2 = client.post(
        "/api/admin/projects",
        headers=headers,
        json={
            "title": "Orbital Shader Lab",
            "summary": "Duplicate title test",
            "description": "Should receive a unique slug suffix.",
            "category": "Frontend",
            "tech_stack": ["Three.js"],
            "highlights": ["Unique slug"],
        },
    )
    assert p2.status_code == 201
    p2_data = p2.json()
    assert p2_data["slug"] == "orbital-shader-lab-2"

    upd = client.put(
        f"/api/admin/projects/{p2_data['id']}",
        headers=headers,
        json={"slug": "orbital-shader-lab", "featured": True},
    )
    assert upd.status_code == 200
    assert upd.json()["slug"] == "orbital-shader-lab-2"
    assert upd.json()["featured"] is True

    assert client.put("/api/admin/projects/99999", headers=headers, json={"title": "Nope"}).status_code == 404
    assert client.delete("/api/admin/projects/99999", headers=headers).status_code == 404

    assert client.delete(f"/api/admin/projects/{p1_data['id']}", headers=headers).status_code == 200
    assert client.delete(f"/api/admin/projects/{p2_data['id']}", headers=headers).status_code == 200


def test_admin_skills_experience_education_certs_messages_stats_and_ai_logs(
    client: TestClient, test_session_factory
) -> None:
    headers = _auth_headers(client)

    # Skills validation & CRUD
    bad_skill = client.post(
        "/api/admin/skills",
        headers=headers,
        json={"name": "Invalid", "category": "Backend", "proficiency": 150},
    )
    assert bad_skill.status_code == 422

    skill = client.post(
        "/api/admin/skills",
        headers=headers,
        json={"name": "Docker", "category": "Tools & Deployment", "proficiency": 82, "icon": "container"},
    )
    assert skill.status_code == 201
    skill_id = skill.json()["id"]

    skill_upd = client.put(
        f"/api/admin/skills/{skill_id}",
        headers=headers,
        json={"proficiency": 89},
    )
    assert skill_upd.status_code == 200
    assert skill_upd.json()["proficiency"] == 89

    # Experience CRUD
    exp = client.post(
        "/api/admin/experience",
        headers=headers,
        json={
            "role": "Full Stack Engineer",
            "company": "Example Tech",
            "period": "2026 - Present",
            "location": "Remote",
            "description": "Building React and FastAPI applications.",
            "highlights": ["Shipped APIs"],
            "display_order": 0,
        },
    )
    assert exp.status_code == 201
    exp_id = exp.json()["id"]

    exp_upd = client.put(
        f"/api/admin/experience/{exp_id}",
        headers=headers,
        json={"location": "Erode, Tamil Nadu"},
    )
    assert exp_upd.status_code == 200
    assert exp_upd.json()["location"] == "Erode, Tamil Nadu"

    # Education CRUD
    bad_edu = client.post(
        "/api/admin/education",
        headers=headers,
        json={"degree": "   ", "institution": "Test College", "period": "2024"},
    )
    assert bad_edu.status_code == 422

    edu = client.post(
        "/api/admin/education",
        headers=headers,
        json={
            "degree": "PG Diploma in Cloud Engineering",
            "institution": "Test Institute",
            "period": "2026",
            "score": "90%",
            "highlights": ["FastAPI", "MySQL"],
            "display_order": 3,
        },
    )
    assert edu.status_code == 201
    edu_id = edu.json()["id"]

    edu_upd = client.put(
        f"/api/admin/education/{edu_id}",
        headers=headers,
        json={"score": "92%"},
    )
    assert edu_upd.status_code == 200
    assert edu_upd.json()["score"] == "92%"
    assert client.delete("/api/admin/education/99999", headers=headers).status_code == 404

    # Certifications CRUD
    cert = client.post(
        "/api/admin/certifications",
        headers=headers,
        json={
            "title": "SQL Performance Tuning",
            "issuer": "Test Academy",
            "date_label": "Jan 2026",
            "credential_url": "https://example.com/cert",
            "display_order": 3,
        },
    )
    assert cert.status_code == 201
    cert_id = cert.json()["id"]

    cert_upd = client.put(
        f"/api/admin/certifications/{cert_id}",
        headers=headers,
        json={"date_label": "Feb 2026"},
    )
    assert cert_upd.status_code == 200
    assert cert_upd.json()["date_label"] == "Feb 2026"
    assert client.delete("/api/admin/certifications/99999", headers=headers).status_code == 404

    # Insert sample AI logs and inspect via admin endpoint
    with test_session_factory() as db:
        db.add(
            AIChatLog(
                session_id="test-session",
                user_message="Tell me about Vinothini R",
                assistant_reply="Vinothini R is a Full Stack Developer.",
                provider="demo",
                model="demo-local",
                demo_mode=True,
            )
        )
        db.add(
            AIToolLog(
                tool_name="code-explain",
                input_preview="def f(): return 1",
                output_preview="Returns constant 1.",
                provider="demo",
                model="demo-local",
                demo_mode=True,
            )
        )
        db.commit()

    messages = client.get("/api/admin/messages", headers=headers)
    assert messages.status_code == 200
    assert len(messages.json()) >= 1
    msg_id = messages.json()[0]["id"]

    stats_before = client.get("/api/admin/stats", headers=headers).json()
    assert stats_before["projects"] == 5
    assert stats_before["skills"] == 19
    assert stats_before["experience"] == 2
    assert stats_before["education"] == 3
    assert stats_before["certifications"] == 3
    assert stats_before["messages"] >= 1
    assert stats_before["unread_messages"] >= 1
    assert stats_before["ai_chats"] >= 1
    assert stats_before["ai_tools"] >= 1

    patched = client.patch(
        f"/api/admin/messages/{msg_id}",
        headers=headers,
        json={"is_read": True},
    )
    assert patched.status_code == 200
    assert patched.json()["is_read"] is True

    logs = client.get("/api/admin/ai-logs", headers=headers)
    assert logs.status_code == 200
    assert len(logs.json()["chat_logs"]) >= 1
    assert len(logs.json()["tool_logs"]) >= 1

    # Cleanup
    assert client.delete(f"/api/admin/messages/{msg_id}", headers=headers).status_code == 200
    assert client.delete(f"/api/admin/skills/{skill_id}", headers=headers).status_code == 200
    assert client.delete(f"/api/admin/experience/{exp_id}", headers=headers).status_code == 200
    assert client.delete(f"/api/admin/education/{edu_id}", headers=headers).status_code == 200
    assert client.delete(f"/api/admin/certifications/{cert_id}", headers=headers).status_code == 200
    assert "educations" in Base.metadata.tables
    assert "certifications" in Base.metadata.tables


def test_admin_message_reply_saved_smtp_and_errors(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    headers = _auth_headers(client)

    # Auth guard & missing message
    assert (
        client.post(
            "/api/admin/messages/1/reply",
            json={"subject": "Re: Hi", "body": "Thanks!"},
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/api/admin/messages/99999/reply",
            headers=headers,
            json={"subject": "Re: Hi", "body": "Thanks!"},
        ).status_code
        == 404
    )

    # Create a fresh unread contact message
    created = client.post(
        "/api/contact",
        json={
            "name": "Hiring Manager",
            "email": "hiring@example.com",
            "subject": "Interview Request",
            "message": "Would you be available to chat next week?",
        },
    )
    assert created.status_code == 201
    msg_id = created.json()["id"]

    # Validation: whitespace-only subject/body -> 422
    assert (
        client.post(
            f"/api/admin/messages/{msg_id}/reply",
            headers=headers,
            json={"subject": "   ", "body": "Valid body"},
        ).status_code
        == 422
    )
    assert (
        client.post(
            f"/api/admin/messages/{msg_id}/reply",
            headers=headers,
            json={"subject": "Re: Interview", "body": "   "},
        ).status_code
        == 422
    )

    # Unconfigured SMTP -> saved fallback, auto mark-read
    monkeypatch.setattr(settings, "SMTP_HOST", "")
    monkeypatch.setattr(settings, "SMTP_FROM_EMAIL", "")
    monkeypatch.setattr(settings, "SMTP_USER", "")

    stats = client.get("/api/admin/stats", headers=headers).json()
    assert stats["smtp_configured"] is False

    saved = client.post(
        f"/api/admin/messages/{msg_id}/reply",
        headers=headers,
        json={
            "subject": "Re: Interview Request",
            "body": "Thank you! I would be glad to connect.",
            "send_email": True,
        },
    )
    assert saved.status_code == 200, saved.text
    saved_data = saved.json()
    assert saved_data["delivery"] == "saved"
    assert saved_data["email_sent"] is False
    assert saved_data["message"]["is_read"] is True
    assert saved_data["message"]["reply_subject"] == "Re: Interview Request"
    assert saved_data["message"]["reply_body"] == "Thank you! I would be glad to connect."
    assert saved_data["message"]["reply_delivery"] == "saved"
    assert saved_data["message"]["replied_at"] is not None

    # Configured SMTP success (mocked)
    monkeypatch.setattr(settings, "SMTP_HOST", "smtp.example.com")
    monkeypatch.setattr(settings, "SMTP_PORT", 587)
    monkeypatch.setattr(settings, "SMTP_USER", "sender@example.com")
    monkeypatch.setattr(settings, "SMTP_PASSWORD", "app-password-placeholder")
    monkeypatch.setattr(settings, "SMTP_FROM_EMAIL", "sender@example.com")
    monkeypatch.setattr(settings, "SMTP_USE_TLS", True)

    stats_smtp = client.get("/api/admin/stats", headers=headers).json()
    assert stats_smtp["smtp_configured"] is True

    sent_payloads: list[dict[str, str]] = []

    class _FakeSMTP:
        def __init__(self, host: str, port: int, timeout: int = 15) -> None:
            self.host = host
            self.port = port

        def __enter__(self) -> "_FakeSMTP":
            return self

        def __exit__(self, *_args) -> None:
            return None

        def starttls(self) -> None:
            sent_payloads.append({"tls": "true"})

        def login(self, user: str, password: str) -> None:
            sent_payloads.append({"login": user})

        def send_message(self, email_msg) -> None:
            sent_payloads.append(
                {
                    "to": str(email_msg["To"]),
                    "subject": str(email_msg["Subject"]),
                    "body": email_msg.get_content().strip(),
                }
            )

    monkeypatch.setattr("app.routers.admin.smtplib.SMTP", _FakeSMTP)

    ok_smtp = client.post(
        f"/api/admin/messages/{msg_id}/reply",
        headers=headers,
        json={
            "subject": "Re: Interview Request (Confirmed)",
            "body": "Looking forward to speaking with you.",
            "send_email": True,
        },
    )
    assert ok_smtp.status_code == 200, ok_smtp.text
    smtp_data = ok_smtp.json()
    assert smtp_data["delivery"] == "smtp"
    assert smtp_data["email_sent"] is True
    assert smtp_data["message"]["reply_delivery"] == "smtp"
    assert any(p.get("to") == "hiring@example.com" for p in sent_payloads)
    assert any(p.get("tls") == "true" for p in sent_payloads)

    # Configured SMTP failure -> still saves reply cleanly with 200
    class _BrokenSMTP:
        def __init__(self, *_args, **_kwargs) -> None:
            raise OSError("connection refused")

    monkeypatch.setattr("app.routers.admin.smtplib.SMTP", _BrokenSMTP)

    failed_smtp = client.post(
        f"/api/admin/messages/{msg_id}/reply",
        headers=headers,
        json={
            "subject": "Re: Follow-up",
            "body": "Saving this reply despite SMTP error.",
            "send_email": True,
        },
    )
    assert failed_smtp.status_code == 200, failed_smtp.text
    fail_data = failed_smtp.json()
    assert fail_data["delivery"] == "saved"
    assert fail_data["email_sent"] is False
    assert fail_data["message"]["reply_subject"] == "Re: Follow-up"
    assert fail_data["message"]["reply_body"] == "Saving this reply despite SMTP error."
    assert "app-password-placeholder" not in failed_smtp.text

    # Cleanup
    assert client.delete(f"/api/admin/messages/{msg_id}", headers=headers).status_code == 200


def test_legacy_contact_messages_migration_idempotent(tmp_path: Path) -> None:
    legacy_db = tmp_path / "legacy.sqlite"
    legacy_engine = create_engine(
        f"sqlite:///{legacy_db.as_posix()}",
        connect_args={"check_same_thread": False},
        future=True,
    )
    try:
        with legacy_engine.begin() as conn:
            conn.execute(
                text(
                    """
                    CREATE TABLE contact_messages (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name VARCHAR(150) NOT NULL,
                        email VARCHAR(255) NOT NULL,
                        subject VARCHAR(255) NOT NULL,
                        message TEXT NOT NULL,
                        is_read BOOLEAN NOT NULL DEFAULT 0,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                    """
                )
            )
            conn.execute(
                text(
                    "INSERT INTO contact_messages (name, email, subject, message) "
                    "VALUES ('Old Sender', 'old@example.com', 'Legacy', 'Preserved row')"
                )
            )

        added_first = ensure_contact_reply_columns(legacy_engine)
        assert set(added_first) == {"reply_subject", "reply_body", "replied_at", "reply_delivery"}

        # Second call is a no-op
        assert ensure_contact_reply_columns(legacy_engine) == []

        cols = {c["name"] for c in inspect(legacy_engine).get_columns("contact_messages")}
        assert {"reply_subject", "reply_body", "replied_at", "reply_delivery"}.issubset(cols)

        with legacy_engine.connect() as conn:
            row = conn.execute(text("SELECT name, message FROM contact_messages")).fetchone()
        assert row == ("Old Sender", "Preserved row")
    finally:
        legacy_engine.dispose()


def test_database_url_normalization_and_tls_helpers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import ssl as ssl_mod

    # 1. mysql:// converts to mysql+pymysql:// and strips SSL query params while keeping charset
    raw_tidb_url = (
        "mysql://user:pass@gateway01.us-east-1.prod.aws.tidbcloud.com:4000/portfolio_db"
        "?charset=utf8mb4&ssl_ca=/etc/ssl/cert.pem&ssl_verify_cert=true&ssl_verify_identity=true&ssl-mode=VERIFY_IDENTITY"
    )
    norm_url, ssl_params = _normalize_database_url(raw_tidb_url)
    assert norm_url == (
        "mysql+pymysql://user:pass@gateway01.us-east-1.prod.aws.tidbcloud.com:4000/portfolio_db"
        "?charset=utf8mb4"
    )
    assert ssl_params == {
        "ssl_ca": "/etc/ssl/cert.pem",
        "ssl_verify_cert": "true",
        "ssl_verify_identity": "true",
        "ssl-mode": "VERIFY_IDENTITY",
    }

    # 2. TiDB Cloud auto-TLS builds verified SSLContext
    ctx = _build_ssl_context(
        "gateway01.us-east-1.prod.aws.tidbcloud.com",
        {},
        ssl_enabled="auto",
        ssl_ca="",
    )
    assert isinstance(ctx, ssl_mod.SSLContext)
    assert ctx.verify_mode == ssl_mod.CERT_REQUIRED
    assert ctx.check_hostname is True

    # 3. _build_engine_kwargs attaches connect_args["ssl"] for TiDB Cloud
    tidb_kwargs = _build_engine_kwargs(raw_tidb_url, ssl_enabled="auto", ssl_ca="")
    assert tidb_kwargs["pool_pre_ping"] is True
    assert isinstance(tidb_kwargs["connect_args"]["ssl"], ssl_mod.SSLContext)

    # 4. Explicit DB_SSL_ENABLED=false disables SSL even on tidbcloud.com
    assert (
        _build_ssl_context(
            "gateway01.us-east-1.prod.aws.tidbcloud.com",
            {"ssl_verify_identity": "true"},
            ssl_enabled="false",
        )
        is None
    )
    disabled_kwargs = _build_engine_kwargs(raw_tidb_url, ssl_enabled="false")
    assert "connect_args" not in disabled_kwargs

    # 5. Explicit DB_SSL_ENABLED=true enables SSL for non-TiDB MySQL host
    local_ssl = _build_ssl_context("db.internal.example", {}, ssl_enabled="true", ssl_ca="")
    assert isinstance(local_ssl, ssl_mod.SSLContext)
    assert local_ssl.verify_mode == ssl_mod.CERT_REQUIRED

    # 6. Custom DB_SSL_CA file path is passed through when present
    fake_ca = tmp_path / "custom-ca.pem"
    fake_ca.write_text("placeholder", encoding="utf-8")
    captured_ca: list[str | None] = []
    real_ctx = ssl_mod.create_default_context()

    def _spy_create_ctx(*, cafile=None):
        captured_ca.append(cafile)
        return real_ctx

    monkeypatch.setattr("app.database.ssl.create_default_context", _spy_create_ctx)
    ca_ctx = _build_ssl_context("db.example.com", {}, ssl_enabled="true", ssl_ca=str(fake_ca))
    assert ca_ctx is real_ctx
    assert captured_ca == [str(fake_ca)]

    # 7. ssl_verify_cert=false disables verification only when explicitly requested in URL
    monkeypatch.undo()
    unverified_ctx = _build_ssl_context(
        "db.example.com",
        {"ssl_verify_cert": "false"},
        ssl_enabled="auto",
        ssl_ca="",
    )
    assert isinstance(unverified_ctx, ssl_mod.SSLContext)
    assert unverified_ctx.check_hostname is False
    assert unverified_ctx.verify_mode == ssl_mod.CERT_NONE

    # 8. SQLite URLs are untouched and never enable SSL
    sqlite_url = "sqlite:///C:/example/portfolio.db"
    sq_norm, sq_params = _normalize_database_url(sqlite_url)
    assert sq_norm == sqlite_url
    assert sq_params == {}
    sq_kwargs = _build_engine_kwargs(sqlite_url, ssl_enabled="true")
    assert sq_kwargs["connect_args"] == {"check_same_thread": False}
    assert "ssl" not in sq_kwargs["connect_args"]


def test_one_time_resume_migration_preserves_future_admin_edits(tmp_path: Path) -> None:
    mig_db = tmp_path / "migration_test.sqlite"
    mig_engine = create_engine(
        f"sqlite:///{mig_db.as_posix()}",
        connect_args={"check_same_thread": False},
        future=True,
    )
    MigSession = sessionmaker(bind=mig_engine, autocommit=False, autoflush=False)
    Base.metadata.create_all(bind=mig_engine)

    old_domain = "vinothinidomainname" + ".com"
    old_exp_role = "Full Stack Development " + "Upskilling"

    try:
        with MigSession() as db:
            # Seed legacy state + matching admin/message/edu/cert rows
            db.add(
                AdminUser(
                    email=settings.ADMIN_EMAIL.strip().lower(),
                    name="Vinothini R",
                    password_hash=hash_password("TempTestPass123!"),
                )
            )
            db.add(
                ContactMessage(
                    name="Recruiter",
                    email="recruiter@example.com",
                    subject="Hello",
                    message="Keep this row untouched.",
                )
            )
            db.add_all(
                [
                    Education(
                        degree="MCA (Master of Computer Application)",
                        institution="Government Arts & Science College",
                        period="2021–2023",
                        score="80.10%",
                        highlights=[],
                        display_order=1,
                    ),
                    Education(
                        degree="B.Sc. Computer Science",
                        institution="Gobi Arts and Science College",
                        period="2018–2021",
                        score="68.11%",
                        highlights=[],
                        display_order=2,
                    ),
                ]
            )
            db.add_all(
                [
                    Certification(
                        title="IIT-M Pravartak Certified Full Stack Development with AI Tools",
                        issuer="GUVI",
                        date_label="Mar–Jun 2025",
                        credential_url="",
                        display_order=1,
                    ),
                    Certification(
                        title="React JS, Advanced JavaScript, Database, HTML/CSS/Tailwind CSS, Node.js",
                        issuer="GUVI Full Stack Programme",
                        date_label="Jun 2025",
                        credential_url="",
                        display_order=2,
                    ),
                ]
            )
            db.add(
                Profile(
                    full_name="Vinothini R",
                    headline="Full Stack Developer",
                    subheadline="Old sub",
                    bio="Legacy bio before 2026 sync.",
                    location="Erode, Tamil Nadu",
                    email="vinothiniramkrishnan638@gmail.com",
                    github_url="https://github.com/vinothiniramkrishnan638",
                    linkedin_url="https://www.linkedin.com/in/vinothini-ramakrishnan-111b8b333",
                    twitter_url="",
                    resume_url="https://example.com/keep-resume.pdf",
                    availability_status="Open to Full-Stack Developer Roles",
                )
            )
            db.add(
                Project(
                    title="Old Portfolio Title",
                    slug="3d-ai-developer-portfolio",
                    summary="Old summary",
                    description="Old desc",
                    category="AI & Full-Stack",
                    tech_stack=["React"],
                    highlights=["Old highlight"],
                    github_url="https://github.com/vinothiniramkrishnan638",
                    live_url=f"https://{old_domain}",
                    accent_color="#22d3ee",
                    featured=True,
                    display_order=5,
                )
            )
            db.add_all(
                [
                    Skill(
                        name="SQLAlchemy 2.0",
                        category="Database",
                        proficiency=80,
                        icon="table",
                        display_order=14,
                    ),
                    Skill(
                        name="Git & GitHub",
                        category="Tools & Deployment",
                        proficiency=80,
                        icon="git-merge",
                        display_order=16,
                    ),
                    Skill(
                        name="Postman / Thunder Client",
                        category="Tools & Deployment",
                        proficiency=80,
                        icon="send",
                        display_order=17,
                    ),
                ]
            )
            db.add(
                Experience(
                    role=old_exp_role,
                    company="GUVI & Independent Projects",
                    period="Oct 2024 – Dec 2025",
                    location="Erode, Tamil Nadu",
                    description="Old upskilling role.",
                    highlights=["Old bullet"],
                    display_order=2,
                )
            )
            db.add(
                Experience(
                    role="BI Developer",
                    company="Sentient Scripts Pvt. Ltd.",
                    period="Aug 2024 – Oct 2024",
                    location="India",
                    description="Old BI desc",
                    highlights=["Old BI"],
                    display_order=1,
                )
            )
            db.commit()

            # First run applies migration BEFORE seed_database (matching lifespan order)
            assert apply_one_time_migrations(db) is True
            seed_database(db)

            assert db.query(SchemaMigration).filter_by(version=RESUME_MIGRATION_VERSION).first() is not None
            assert db.query(SchemaMigration).filter_by(version="2027_remove_stackly_v1").first() is not None
            assert db.query(Profile).count() == 1
            prof = db.query(Profile).first()
            assert "three-role delivery platform" in prof.bio
            assert prof.resume_url == "https://example.com/keep-resume.pdf"

            proj5 = db.query(Project).filter_by(slug="vinothini-3d-ai-portfolio").first()
            assert proj5 is not None
            assert proj5.live_url == "https://vinothini-3d-portfolio.vercel.app"
            assert proj5.github_url == "https://github.com/vinothiniramkrishnan638/portfolio"
            assert db.query(Project).filter_by(slug="3d-ai-developer-portfolio").first() is None
            assert db.query(Project).count() == 5

            skill_names = {s.name for s in db.query(Skill).all()}
            assert db.query(Skill).count() == 18
            assert "SQLAlchemy 2.0 (DeclarativeBase)" in skill_names
            assert "VS Code & Git / GitHub" in skill_names
            assert "Postman / Thunder Client / MongoDB Compass" in skill_names
            assert "SQLAlchemy 2.0" not in skill_names
            assert "Git & GitHub" not in skill_names
            assert "Postman / Thunder Client" not in skill_names

            exps = db.query(Experience).order_by(Experience.display_order.asc()).all()
            assert len(exps) == 1
            assert [(e.company, e.display_order) for e in exps] == [
                ("Sentient Scripts Pvt. Ltd.", 1),
            ]
            assert db.query(Experience).filter_by(role=old_exp_role).first() is None
            assert db.query(Experience).filter_by(company="Stack" + "ly").first() is None

            # Protected tables untouched & exact row counts (no duplicates)
            assert db.query(AdminUser).count() == 1
            assert db.query(AdminUser).filter_by(email=settings.ADMIN_EMAIL.strip().lower()).first() is not None
            assert db.query(ContactMessage).filter_by(message="Keep this row untouched.").first() is not None
            assert db.query(Education).count() == 2
            assert db.query(Certification).count() == 2

            # Simulate custom /admin edit after migration
            prof.location = "Chennai, India"
            exps[0].description = "Custom admin edit preserved."
            db.commit()

            # Second run must be a no-op and preserve custom /admin edits
            assert apply_one_time_migrations(db) is False
            db.expire_all()
            assert db.query(Profile).first().location == "Chennai, India"
            assert db.query(Experience).filter_by(company="Sentient Scripts Pvt. Ltd.").first().description == "Custom admin edit preserved."
    finally:
        mig_engine.dispose()
