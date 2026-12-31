"""Tests for pluggable AI providers, Vinothini R grounded AI endpoints, and auth guards."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.config import settings
from app.database import Base, get_db
from app.main import app
from app.models import (
    AIChatLog,
    AIToolLog,
    AdminUser,
    Certification,
    Education,
    Experience,
    Profile,
    Project,
    Skill,
)
from app.security import create_access_token, hash_password
from app.services import ai_providers, ai_service


@pytest.fixture()
def db_and_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Provide an isolated SQLite DB seeded with Vinothini R portfolio data and TestClient."""
    monkeypatch.setattr(settings, "AI_PROVIDER", "demo")
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "")
    monkeypatch.setattr(settings, "GROQ_API_KEY", "")
    monkeypatch.setattr(settings, "AUTO_CREATE_TABLES", False)
    monkeypatch.setattr(settings, "AUTO_SEED", False)

    db_file = tmp_path / "test_ai.sqlite3"
    engine = create_engine(
        f"sqlite:///{db_file.as_posix()}",
        connect_args={"check_same_thread": False},
    )
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    seed_db = TestingSession()
    seed_db.add(
        AdminUser(
            email="admin-test@example.com",
            name="Vinothini R",
            password_hash=hash_password("StrongTestPass123!"),
        )
    )
    seed_db.add(
        Profile(
            full_name="Vinothini R",
            headline="Full Stack Developer",
            subheadline="React JS · Python FastAPI · MySQL",
            bio=(
                "Full Stack Developer building multi-module web applications with React JS (Vite), "
                "Python FastAPI, MySQL, SQLAlchemy 2.0, and Pydantic v2. Shipped a live three-role "
                "delivery platform featuring separate JWT authentication, role-based access control, "
                "and cloud deployment on Vercel, Render, and Aiven. Experienced optimizing high-traffic "
                "APIs via pagination, MySQL indexing, separate list/detail endpoints, and skeleton loading, "
                "and independently turning written specifications into debugged, tested modules."
            ),
            location="Erode, Tamil Nadu",
            email="vinothiniramkrishnan638@gmail.com",
            github_url="https://github.com/vinothiniramkrishnan638",
            linkedin_url="https://www.linkedin.com/in/vinothini-ramakrishnan-111b8b333",
            availability_status="Open to Full-Stack Developer Roles",
        )
    )
    seed_db.add_all(
        [
            Project(
                title="Village Fresh — Farm Products Delivery Platform",
                slug="village-fresh",
                summary="Live 3-role delivery platform across shopping, checkout, tracking, admin, and delivery.",
                description="Built with React (Vite), Tailwind CSS, Python FastAPI, MySQL, and JWT.",
                category="Full-Stack",
                tech_stack=["React (Vite)", "Tailwind CSS", "Python FastAPI", "MySQL", "JWT", "Vercel", "Render", "Aiven"],
                highlights=[
                    "8 modules end-to-end across shopping/checkout/tracking/admin/delivery",
                    "3 independent JWT auth systems with RBAC dashboards",
                ],
                github_url="https://github.com/vinothiniramkrishnan638/Farm-products-delivery-platform",
                live_url="https://farm-products-delivery-platform.vercel.app",
                featured=True,
                display_order=1,
            ),
            Project(
                title="BIXOO — Order List Performance Optimization",
                slug="bixoo-order-list-optimization",
                summary="Pagination, MySQL indexing, slim payloads, and skeleton loading for large order lists.",
                description="API performance optimization across FastAPI, MySQL, and SQLAlchemy.",
                category="Backend",
                tech_stack=["Python FastAPI", "MySQL", "SQLAlchemy", "Pagination", "Indexing"],
                highlights=["Bounded pagination for high-traffic growing order datasets"],
                featured=True,
                display_order=2,
            ),
        ]
    )
    seed_db.add_all(
        [
            Skill(name="React JS (Vite)", category="Frontend", proficiency=92, icon="layout", display_order=1),
            Skill(name="Redux Toolkit", category="Frontend", proficiency=84, icon="layers", display_order=2),
            Skill(name="FastAPI", category="Backend", proficiency=92, icon="zap", display_order=3),
            Skill(name="MySQL", category="Database", proficiency=90, icon="database", display_order=4),
        ]
    )
    seed_db.add_all(
        [
            Experience(
                role="Full Stack Developer Intern",
                company="Stackly",
                period="Jan 2026 – Oct 2026",
                location="India",
                description=(
                    "Developed full-stack modules across React JS, Python FastAPI, and MySQL "
                    "from requirements through implementation, deployment, and verification."
                ),
                highlights=[
                    "Developed full-stack modules (React JS, Python FastAPI, MySQL) from requirements through implementation and testing.",
                    "Completed and deployed a multi-role farm delivery platform across eight development modules.",
                    "Resolved defects and independently verified each module against written specifications.",
                ],
                display_order=1,
            ),
            Experience(
                role="BI Developer",
                company="Sentient Scripts Pvt. Ltd.",
                period="Aug 2024 – Oct 2024",
                location="India",
                description="Supported reporting and data analysis initiatives.",
                highlights=["Supported reporting and data analysis initiatives."],
                display_order=2,
            ),
        ]
    )
    seed_db.add_all(
        [
            Education(
                degree="MCA (Master of Computer Application)",
                institution="Government Arts & Science College",
                period="2021–2023",
                score="80.10%",
                highlights=["Postgraduate degree in computer applications"],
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
    seed_db.add_all(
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
    seed_db.commit()
    admin_row = seed_db.query(AdminUser).filter_by(email="admin-test@example.com").first()
    admin_token = create_access_token({"sub": str(admin_row.id), "email": admin_row.email})
    seed_db.close()

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as client:
            yield TestingSession, client, admin_token
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_provider_resolution_matrix():
    demo_cfg = SimpleNamespace(
        AI_PROVIDER="demo",
        GEMINI_API_KEY="g-key",
        GEMINI_MODEL="gemini-2.5-flash",
        OPENAI_API_KEY="o-key",
        OPENAI_MODEL="gpt-4o-mini",
        GROQ_API_KEY="",
        GROQ_MODEL="llama-3.3-70b-versatile",
        OLLAMA_BASE_URL="http://localhost:11434",
        OLLAMA_MODEL="llama3.2",
    )
    res_demo = ai_providers.resolve_provider(demo_cfg)
    assert res_demo.active_provider == "demo"
    assert res_demo.demo_mode is True
    assert res_demo.configured_providers == ["gemini", "openai"]

    auto_cfg = SimpleNamespace(**{**demo_cfg.__dict__, "AI_PROVIDER": "auto"})
    assert ai_providers.resolve_provider(auto_cfg).active_provider == "gemini"

    openai_auto = SimpleNamespace(**{**auto_cfg.__dict__, "GEMINI_API_KEY": ""})
    assert ai_providers.resolve_provider(openai_auto).active_provider == "openai"

    groq_auto = SimpleNamespace(**{**openai_auto.__dict__, "OPENAI_API_KEY": "", "GROQ_API_KEY": "q-key"})
    assert ai_providers.resolve_provider(groq_auto).active_provider == "groq"

    empty_auto = SimpleNamespace(**{**groq_auto.__dict__, "GROQ_API_KEY": ""})
    assert ai_providers.resolve_provider(empty_auto).demo_mode is True

    missing_key_explicit = SimpleNamespace(**{**empty_auto.__dict__, "AI_PROVIDER": "openai"})
    assert ai_providers.resolve_provider(missing_key_explicit).active_provider == "demo"

    ollama_cfg = SimpleNamespace(**{**empty_auto.__dict__, "AI_PROVIDER": "ollama"})
    res_ollama = ai_providers.resolve_provider(ollama_cfg)
    assert res_ollama.active_provider == "ollama"
    assert res_ollama.demo_mode is False
    assert "ollama" in res_ollama.configured_providers


def test_extract_json_object_resilience():
    assert ai_service.extract_json_object('{"a": 1}') == {"a": 1}
    assert ai_service.extract_json_object('```json\n{"a": 2, "b": "x"}\n```') == {"a": 2, "b": "x"}
    assert ai_service.extract_json_object('Here is the result:\n{"summary": "ok {nested}", "n": 3}\nThanks!') == {
        "summary": "ok {nested}",
        "n": 3,
    }
    assert ai_service.extract_json_object("plain text without json") is None
    assert ai_service.extract_json_object("[1, 2, 3]") is None


def test_ai_status_demo_mode(db_and_client):
    _, client, _ = db_and_client
    resp = client.get("/api/ai/status")
    assert resp.status_code == 200
    assert resp.json() == {
        "active_provider": "demo",
        "configured_providers": [],
        "model": ai_providers.DEMO_MODEL,
        "demo_mode": True,
    }


def test_ai_chat_grounded_in_vinothini_portfolio_and_logged(db_and_client):
    TestingSession, client, _ = db_and_client

    proj_resp = client.post(
        "/api/ai/chat",
        json={
            "message": "Tell me about Village Fresh",
            "history": [],
            "session_id": "sess-vino-1",
        },
    )
    assert proj_resp.status_code == 200
    data = proj_resp.json()
    assert data["demo_mode"] is True
    assert data["provider"] == "demo"
    assert "Village Fresh" in data["reply"]
    assert "FastAPI" in data["reply"]
    assert any("Vinothini R" in prompt for prompt in data["suggested_prompts"])

    exp_resp = client.post("/api/ai/chat", json={"message": "What is your work experience and internship?"})
    assert exp_resp.status_code == 200
    exp_reply = exp_resp.json()["reply"]
    assert "Stackly" in exp_reply
    assert "Full Stack Developer Intern" in exp_reply
    assert "Sentient Scripts" in exp_reply
    assert "Upskilling" not in exp_reply

    intern_resp = client.post("/api/ai/chat", json={"message": "Tell me about Stackly"})
    assert intern_resp.status_code == 200
    assert "Stackly" in intern_resp.json()["reply"]

    skills_resp = client.post("/api/ai/chat", json={"message": "List backend skills"})
    assert skills_resp.status_code == 200
    assert "FastAPI" in skills_resp.json()["reply"]

    edu_cert_resp = client.post(
        "/api/ai/chat",
        json={"message": "Share your education and certifications"},
    )
    assert edu_cert_resp.status_code == 200
    edu_cert_reply = edu_cert_resp.json()["reply"]
    assert "MCA" in edu_cert_reply
    assert "Government Arts & Science College" in edu_cert_reply
    assert "80.10%" in edu_cert_reply
    assert "IIT-M Pravartak" in edu_cert_reply
    assert "GUVI" in edu_cert_reply

    contact_resp = client.post("/api/ai/chat", json={"message": "How can I contact Vinothini?"})
    assert contact_resp.status_code == 200
    contact_reply = contact_resp.json()["reply"]
    assert "vinothiniramkrishnan638@gmail.com" in contact_reply
    assert "vinothini-3d-portfolio.vercel.app" in contact_reply
    assert "vinothinidomainname.com" not in contact_reply
    assert "Alex Rivera" not in contact_reply
    assert re.search(r"\b\d{10}\b", contact_reply) is None

    assert client.post("/api/ai/chat", json={"message": "   "}).status_code == 422

    with TestingSession() as db:
        logs = db.query(AIChatLog).all()
        assert len(logs) == 6
        assert logs[0].session_id == "sess-vino-1"
        assert logs[0].demo_mode is True


def test_code_explain_tool_and_validation(db_and_client):
    TestingSession, client, _ = db_and_client
    sample = (
        "def find_duplicate_orders(orders):\n"
        "    dupes = []\n"
        "    for i in range(len(orders)):\n"
        "        for j in range(i + 1, len(orders)):\n"
        "            if orders[i]['id'] == orders[j]['id']:\n"
        "                dupes.append(orders[i]['id'])\n"
        "    return dupes\n"
    )
    resp = client.post(
        "/api/ai/tools/code-explain",
        json={"code": sample, "language": "auto", "detail_level": "detailed"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "Python" in data["summary"]
    assert "O(n^2)" in data["complexity"]
    assert len(data["breakdown"]) >= 2
    assert len(data["improvements"]) >= 1
    assert data["demo_mode"] is True

    assert client.post("/api/ai/tools/code-explain", json={"code": "  "}).status_code == 422
    assert client.post("/api/ai/tools/code-explain", json={"code": "x = 1\n" * 4000}).status_code == 422

    long_code = "def demo():\n" + ("    x = 1\n" * 60)
    assert client.post("/api/ai/tools/code-explain", json={"code": long_code}).status_code == 200

    with TestingSession() as db:
        logs = db.query(AIToolLog).filter_by(tool_name="code-explain").all()
        assert len(logs) == 2
        assert all(len(log.input_preview) <= 300 for log in logs)
        assert all(len(log.output_preview) <= 300 for log in logs)


def test_resume_match_scoring_and_logging(db_and_client):
    TestingSession, client, _ = db_and_client
    jd = (
        "Seeking a Full Stack Developer skilled in React JS, Redux Toolkit, "
        "Python, FastAPI, Pydantic v2, MySQL, and Kubernetes."
    )
    strong_resume = (
        "Full Stack Developer experienced with React JS, Redux Toolkit, "
        "Python, FastAPI, Pydantic v2, SQLAlchemy 2.0, and MySQL."
    )
    weak_resume = "Pastry chef skilled in sourdough baking, plating, and kitchen inventory."

    strong = client.post(
        "/api/ai/tools/resume-match",
        json={"resume_text": strong_resume, "job_description": jd},
    )
    weak = client.post(
        "/api/ai/tools/resume-match",
        json={"resume_text": weak_resume, "job_description": jd},
    )
    assert strong.status_code == 200 and weak.status_code == 200
    s_data, w_data = strong.json(), weak.json()
    assert 0 <= s_data["match_score"] <= 100
    assert s_data["match_score"] > w_data["match_score"]
    assert "FastAPI" in s_data["matching_skills"]
    assert "Redux Toolkit" in s_data["matching_skills"]
    assert "Pydantic" in s_data["matching_skills"]
    assert "Kubernetes" in s_data["missing_skills"]
    assert len(s_data["tailored_bullets"]) >= 1

    assert client.post("/api/ai/tools/resume-match", json={"resume_text": "", "job_description": jd}).status_code == 422

    with TestingSession() as db:
        logs = db.query(AIToolLog).filter_by(tool_name="resume-match").all()
        assert len(logs) == 2


def test_prompt_enhance_tool(db_and_client):
    TestingSession, client, _ = db_and_client
    resp = client.post(
        "/api/ai/tools/prompt-enhance",
        json={
            "idea": "Optimize MySQL pagination and indexing for our FastAPI orders endpoint",
            "target_use": "architecture",
            "tone": "technical",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "pagination" in data["enhanced_prompt"].lower()
    assert data["system_prompt"]
    assert len(data["key_improvements"]) >= 2
    assert len(data["variations"]) >= 2
    assert data["demo_mode"] is True

    assert client.post("/api/ai/tools/prompt-enhance", json={"idea": "   "}).status_code == 422

    with TestingSession() as db:
        logs = db.query(AIToolLog).filter_by(tool_name="prompt-enhance").all()
        assert len(logs) == 1


def test_admin_generate_project_auth_and_output(db_and_client):
    TestingSession, client, admin_token = db_and_client

    unauth = client.post("/api/admin/ai/generate-project", json={"title": "Pulse 3D"})
    assert unauth.status_code in (401, 403)

    bad = client.post(
        "/api/admin/ai/generate-project",
        json={"title": "Pulse 3D"},
        headers={"Authorization": "Bearer not-a-real-jwt"},
    )
    assert bad.status_code == 401

    ok = client.post(
        "/api/admin/ai/generate-project",
        json={
            "title": "Vinothini 3D Portfolio Showcase",
            "notes": "Interactive WebGL developer portfolio with AI tools lab",
            "tech_hint": "React, Three.js, FastAPI, MySQL",
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert ok.status_code == 200
    data = ok.json()
    assert data["category"] == "3D / Creative"
    assert "Three.js" in data["tech_stack"]
    assert len(data["highlights"]) >= 3
    assert data["demo_mode"] is True

    with TestingSession() as db:
        logs = db.query(AIToolLog).filter_by(tool_name="generate-project").all()
        assert len(logs) == 1


def test_live_provider_http_clients_context_and_fallback(db_and_client, monkeypatch: pytest.MonkeyPatch):
    _, client, _ = db_and_client
    captured: list[tuple[str, dict[str, str], dict]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content.decode("utf-8"))
        captured.append((str(request.url), dict(request.headers), body))
        if "generativelanguage.googleapis.com" in str(request.url):
            return httpx.Response(
                200,
                json={"candidates": [{"content": {"parts": [{"text": '{"summary":"ok","breakdown":["step 1"],"complexity":"O(1)","improvements":["none"]}'}]}}]},
            )
        if "api.openai.com" in str(request.url) or "api.groq.com" in str(request.url):
            return httpx.Response(200, json={"choices": [{"message": {"content": "hello from compat"}}]})
        return httpx.Response(200, json={"message": {"content": "hello from ollama"}})

    transport = httpx.MockTransport(handler)
    with httpx.Client(transport=transport) as mock_client:
        gem_cfg = SimpleNamespace(
            AI_PROVIDER="gemini",
            GEMINI_API_KEY="secret-gem",
            GEMINI_MODEL="gemini-2.5-flash",
            OPENAI_API_KEY="",
            OPENAI_MODEL="gpt-4o-mini",
            GROQ_API_KEY="",
            GROQ_MODEL="llama-3.3-70b-versatile",
            OLLAMA_BASE_URL="http://localhost:11434",
            OLLAMA_MODEL="llama3.2",
        )
        res_gem = ai_providers.generate_text(
            [{"role": "user", "content": "hi"}],
            system_prompt="sys",
            json_mode=True,
            cfg=gem_cfg,
            http_client=mock_client,
        )
        assert res_gem.provider == "gemini"
        assert captured[-1][1].get("x-goog-api-key") == "secret-gem"
        assert "secret-gem" not in captured[-1][0]

        groq_cfg = SimpleNamespace(**{**gem_cfg.__dict__, "AI_PROVIDER": "groq", "GROQ_API_KEY": "secret-groq"})
        res_groq = ai_providers.generate_text(
            [{"role": "user", "content": "hi"}],
            cfg=groq_cfg,
            http_client=mock_client,
        )
        assert res_groq.text == "hello from compat"
        assert captured[-1][1].get("authorization") == "Bearer secret-groq"

        ollama_cfg = SimpleNamespace(**{**gem_cfg.__dict__, "AI_PROVIDER": "ollama"})
        res_ollama = ai_providers.generate_text(
            [{"role": "user", "content": "hi"}],
            cfg=ollama_cfg,
            http_client=mock_client,
        )
        assert res_ollama.text == "hello from ollama"
        assert captured[-1][0] == "http://localhost:11434/api/chat"

    # Confirm live LLM system_prompt includes Education, Certifications, and brand domain with no phone number.
    monkeypatch.setattr(settings, "AI_PROVIDER", "gemini")
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "fake-key")
    seen_system_prompts: list[str] = []

    def capture_and_boom(*args, **kwargs):
        seen_system_prompts.append(kwargs.get("system_prompt", ""))
        raise ai_providers.AIProviderError("simulated timeout")

    monkeypatch.setattr(ai_service, "generate_text", capture_and_boom)
    fallback_resp = client.post("/api/ai/chat", json={"message": "Tell me about Village Fresh"})
    assert fallback_resp.status_code == 200
    assert fallback_resp.json()["demo_mode"] is True
    assert "Village Fresh" in fallback_resp.json()["reply"]
    assert seen_system_prompts
    sys_prompt = seen_system_prompts[0]
    assert "vinothini-3d-portfolio.vercel.app" in sys_prompt
    assert "vinothinidomainname.com" not in sys_prompt
    assert "Stackly" in sys_prompt
    assert "## Education" in sys_prompt and "80.10%" in sys_prompt
    assert "## Certifications" in sys_prompt and "IIT-M Pravartak" in sys_prompt
    assert "Alex Rivera" not in sys_prompt
    assert re.search(r"\b\d{10}\b", sys_prompt) is None


def test_admin_draft_reply_auth_tones_logging_and_fallback(db_and_client, monkeypatch: pytest.MonkeyPatch):
    TestingSession, client, admin_token = db_and_client
    headers = {"Authorization": f"Bearer {admin_token}"}
    base_payload = {
        "message_id": 7,
        "sender_name": "Priya Sharma",
        "subject": "Full Stack Developer Role",
        "original_message": "Hi Vinothini, we have a Full Stack Developer opening using React and FastAPI. Would you like to interview?",
        "notes": "I am happy to share my resume and schedule a call next week.",
    }

    assert client.post("/api/admin/ai/draft-reply", json=base_payload).status_code in (401, 403)
    assert (
        client.post(
            "/api/admin/ai/draft-reply",
            json=base_payload,
            headers={"Authorization": "Bearer invalid-token"},
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/api/admin/ai/draft-reply",
            json={**base_payload, "sender_name": "   "},
            headers=headers,
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/admin/ai/draft-reply",
            json={**base_payload, "original_message": "  "},
            headers=headers,
        ).status_code
        == 422
    )

    for tone in ("professional", "friendly", "concise"):
        resp = client.post(
            "/api/admin/ai/draft-reply",
            json={**base_payload, "tone": tone},
            headers=headers,
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["subject"] == "Re: Full Stack Developer Role"
        assert "Priya" in data["body"]
        assert "Vinothini R" in data["body"]
        assert "vinothini-3d-portfolio.vercel.app" in data["body"]
        assert "vinothinidomainname.com" not in data["body"]
        assert "schedule a call next week" in data["body"]
        assert data["provider"] == "demo"
        assert data["model"] == ai_providers.DEMO_MODEL
        assert data["demo_mode"] is True
        assert re.search(r"\b\d{10}\b", data["body"]) is None

    # Existing "Re:" prefix should not be duplicated
    re_resp = client.post(
        "/api/admin/ai/draft-reply",
        json={**base_payload, "subject": "Re: Project Collaboration", "tone": "concise"},
        headers=headers,
    )
    assert re_resp.status_code == 200
    assert re_resp.json()["subject"] == "Re: Project Collaboration"

    # Live provider fenced-JSON parse + error fallback
    monkeypatch.setattr(settings, "AI_PROVIDER", "gemini")
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "fake-key")
    monkeypatch.setattr(
        ai_service,
        "generate_text",
        lambda *args, **kwargs: ai_providers.ProviderResponse(
            text='```json\n{"subject":"Re: Interview","body":"Hello Priya, thanks for reaching out!"}\n```',
            provider="gemini",
            model="gemini-2.5-flash",
            demo_mode=False,
        ),
    )
    live_resp = client.post("/api/admin/ai/draft-reply", json=base_payload, headers=headers)
    assert live_resp.status_code == 200
    assert live_resp.json()["provider"] == "gemini"
    assert live_resp.json()["demo_mode"] is False
    assert live_resp.json()["subject"] == "Re: Interview"

    def boom(*args, **kwargs):
        raise ai_providers.AIProviderError("timeout")

    monkeypatch.setattr(ai_service, "generate_text", boom)
    fb_resp = client.post("/api/admin/ai/draft-reply", json=base_payload, headers=headers)
    assert fb_resp.status_code == 200
    assert fb_resp.json()["demo_mode"] is True
    assert "Vinothini R" in fb_resp.json()["body"]

    with TestingSession() as db:
        logs = db.query(AIToolLog).filter_by(tool_name="draft-reply").all()
        assert len(logs) == 6
        assert all(len(log.input_preview) <= 300 for log in logs)
        assert all(len(log.output_preview) <= 300 for log in logs)
