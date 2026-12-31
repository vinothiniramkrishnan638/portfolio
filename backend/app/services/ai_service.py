"""Portfolio-grounded AI business logic with resilient deterministic demo fallback."""

from __future__ import annotations

import json
import logging
import re
from typing import Any, Sequence

from sqlalchemy.orm import Session

from app.models import (
    AIChatLog,
    AIToolLog,
    Certification,
    Education,
    Experience,
    Profile,
    Project,
    Skill,
)
from app.services.ai_providers import (
    AIProviderError,
    DEMO_MODEL,
    DEMO_PROVIDER,
    generate_text,
    resolve_provider,
)

logger = logging.getLogger(__name__)

BRAND_DOMAIN = "vinothini-3d-portfolio.vercel.app"
DEFAULT_OWNER = "Vinothini R"

MAX_LOG_PREVIEW = 300
MAX_CHAT_USER_LOG = 2000
MAX_CHAT_REPLY_LOG = 8000
MAX_CONTEXT_CHARS = 6500
MAX_HISTORY_MESSAGES = 10

_STOPWORDS = frozenset(
    {
        "a", "an", "and", "are", "as", "at", "be", "but", "by", "can", "do", "for",
        "from", "have", "how", "i", "in", "is", "it", "me", "my", "of", "on", "or",
        "our", "so", "tell", "that", "the", "their", "this", "to", "us", "was", "we",
        "what", "where", "which", "who", "with", "will", "would", "you", "your",
        "about", "all", "also", "any", "been", "being", "both", "could", "does",
        "into", "just", "like", "more", "most", "need", "not", "other", "over",
        "should", "some", "such", "than", "then", "there", "these", "they", "those",
        "through", "using", "very", "want", "well", "were", "when", "while", "work",
        "experience", "role", "team", "years", "year", "strong", "ability", "build",
        "building", "looking", "seeking", "ideal", "candidate", "preferred", "required",
        "responsibilities", "qualifications", "skills", "knowledge", "working", "good",
    }
)

# Canonical label -> lowercase search aliases (word-boundary matched).
_SKILL_TAXONOMY: dict[str, tuple[str, ...]] = {
    "Python": ("python",),
    "JavaScript": ("javascript", "js", "es6", "ecmascript"),
    "TypeScript": ("typescript", "ts"),
    "Java": ("java",),
    "C++": ("c++", "cpp"),
    "C#": ("c#", "csharp", ".net", "dotnet"),
    "Go": ("golang",),
    "Rust": ("rust",),
    "SQL": ("sql",),
    "HTML/CSS": ("html", "html5", "css", "css3"),
    "React": ("react", "reactjs", "react.js"),
    "React Router": ("react router", "react-router", "react-router-dom"),
    "Redux Toolkit": ("redux toolkit", "redux", "createslice", "configurestore"),
    "Next.js": ("next.js", "nextjs"),
    "Vue.js": ("vue", "vuejs", "vue.js"),
    "Angular": ("angular",),
    "Vite": ("vite",),
    "Tailwind CSS": ("tailwind", "tailwindcss"),
    "Three.js": ("three.js", "threejs", "webgl", "r3f", "react three fiber"),
    "Node.js": ("node.js", "nodejs", "node"),
    "Express": ("express", "express.js", "expressjs"),
    "FastAPI": ("fastapi",),
    "Pydantic": ("pydantic", "pydantic v2"),
    "Django": ("django",),
    "Flask": ("flask",),
    "Spring Boot": ("spring boot", "springboot"),
    "REST APIs": ("rest", "restful", "rest api", "rest apis"),
    "GraphQL": ("graphql",),
    "WebSockets": ("websocket", "websockets"),
    "MySQL": ("mysql",),
    "PostgreSQL": ("postgresql", "postgres"),
    "SQLite": ("sqlite",),
    "MongoDB": ("mongodb", "mongo"),
    "Redis": ("redis",),
    "SQLAlchemy": ("sqlalchemy",),
    "Prisma": ("prisma",),
    "Docker": ("docker", "dockerfile", "docker compose"),
    "Kubernetes": ("kubernetes", "k8s"),
    "AWS": ("aws", "amazon web services"),
    "GCP": ("gcp", "google cloud"),
    "Azure": ("azure",),
    "Terraform": ("terraform",),
    "Linux": ("linux", "unix"),
    "Nginx": ("nginx",),
    "Git": ("git",),
    "Postman": ("postman", "thunder client"),
    "CI/CD": ("ci/cd", "github actions", "gitlab ci", "jenkins"),
    "Vercel": ("vercel",),
    "Render": ("render",),
    "Netlify": ("netlify",),
    "Aiven": ("aiven",),
    "Machine Learning": ("machine learning", "ml"),
    "Deep Learning": ("deep learning",),
    "PyTorch": ("pytorch",),
    "TensorFlow": ("tensorflow",),
    "scikit-learn": ("scikit-learn", "sklearn"),
    "NLP": ("nlp", "natural language processing"),
    "LLMs": ("llm", "llms", "large language model", "large language models", "generative ai", "genai"),
    "RAG": ("rag", "retrieval augmented generation", "vector database", "embeddings"),
    "LangChain": ("langchain", "langgraph"),
    "OpenAI API": ("openai", "gpt-4", "gpt-4o"),
    "Gemini API": ("gemini", "gemini api"),
    "Prompt Engineering": ("prompt engineering",),
    "Ollama": ("ollama",),
    "Pytest": ("pytest",),
    "Jest": ("jest",),
    "Playwright": ("playwright",),
    "Cypress": ("cypress",),
    "Microservices": ("microservices", "microservice"),
    "System Design": ("system design", "distributed systems"),
    "OAuth / JWT": ("oauth", "jwt", "rbac", "authentication"),
    "Observability": ("observability", "opentelemetry", "prometheus", "grafana", "sentry"),
    "Data Pipelines": ("etl", "data pipeline", "data pipelines", "airflow", "spark", "kafka"),
    "Pandas": ("pandas",),
    "NumPy": ("numpy",),
    "Agile": ("agile", "scrum"),
    "Security": ("owasp", "appsec", "security", "encryption"),
    "Figma": ("figma",),
    "Accessibility": ("accessibility", "a11y", "wcag", "aria"),
    "Performance Optimization": ("performance optimization", "profiling", "caching"),
    "Serverless": ("serverless", "lambda", "cloud functions"),
}

_TECH_DISPLAY_NAMES = {
    "fastapi": "FastAPI",
    "postgresql": "PostgreSQL",
    "postgres": "PostgreSQL",
    "mysql": "MySQL",
    "sqlite": "SQLite",
    "mongodb": "MongoDB",
    "redis": "Redis",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "nextjs": "Next.js",
    "next.js": "Next.js",
    "nodejs": "Node.js",
    "node.js": "Node.js",
    "reactjs": "React",
    "react": "React",
    "threejs": "Three.js",
    "three.js": "Three.js",
    "webgl": "WebGL",
    "tailwind": "Tailwind CSS",
    "tailwindcss": "Tailwind CSS",
    "graphql": "GraphQL",
    "sqlalchemy": "SQLAlchemy",
    "pytorch": "PyTorch",
    "tensorflow": "TensorFlow",
    "langchain": "LangChain",
    "github actions": "GitHub Actions",
    "ci/cd": "CI/CD",
    "aws": "AWS",
    "gcp": "GCP",
    "api": "REST API",
    "jwt": "JWT",
    "rag": "RAG",
    "llm": "LLM",
    "css": "CSS",
    "html": "HTML",
    "sql": "SQL",
    "openai": "OpenAI API",
    "gemini": "Gemini API",
    "groq": "Groq",
    "ollama": "Ollama",
    "nginx": "Nginx",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "pytest": "Pytest",
    "vite": "Vite",
    "python": "Python",
}


def _truncate(text: str, limit: int = MAX_LOG_PREVIEW) -> str:
    cleaned = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: max(0, limit - 3)].rstrip() + "..."


def _safe_str_list(value: Any, fallback: list[str] | None = None, limit: int = 8) -> list[str]:
    if isinstance(value, list):
        items = [str(item).strip() for item in value if str(item).strip()]
        if items:
            return items[:limit]
    elif isinstance(value, str) and value.strip():
        lines = [line.strip(" -*\t•") for line in value.splitlines() if line.strip(" -*\t•")]
        if lines:
            return lines[:limit]
    return list(fallback or [])


def _log_chat(
    db: Session,
    *,
    session_id: str,
    user_message: str,
    assistant_reply: str,
    provider: str,
    model: str,
    demo_mode: bool,
) -> None:
    try:
        entry = AIChatLog(
            session_id=_truncate(session_id or "anonymous", 120),
            user_message=(user_message or "")[:MAX_CHAT_USER_LOG],
            assistant_reply=(assistant_reply or "")[:MAX_CHAT_REPLY_LOG],
            provider=provider[:64],
            model=model[:128],
            demo_mode=bool(demo_mode),
        )
        db.add(entry)
        db.commit()
    except Exception:
        db.rollback()
        logger.warning("Failed to persist AIChatLog entry.", exc_info=True)


def _log_tool(
    db: Session,
    *,
    tool_name: str,
    input_preview: str,
    output_preview: str,
    provider: str,
    model: str,
    demo_mode: bool,
) -> None:
    try:
        entry = AIToolLog(
            tool_name=tool_name[:64],
            input_preview=_truncate(input_preview, MAX_LOG_PREVIEW),
            output_preview=_truncate(output_preview, MAX_LOG_PREVIEW),
            provider=provider[:64],
            model=model[:128],
            demo_mode=bool(demo_mode),
        )
        db.add(entry)
        db.commit()
    except Exception:
        db.rollback()
        logger.warning("Failed to persist AIToolLog entry for %s.", tool_name, exc_info=True)


def extract_json_object(raw_text: str) -> dict[str, Any] | None:
    """Parse a JSON object resiliently from raw LLM text or fenced markdown."""
    if not raw_text:
        return None

    text = raw_text.strip()
    candidates: list[str] = [text]

    # Strip fenced markdown code blocks if present.
    fence_matches = re.findall(r"```(?:json)?\s*([\s\S]*?)```", text, flags=re.IGNORECASE)
    candidates.extend(match.strip() for match in fence_matches if match.strip())

    # Try direct / fenced candidates first.
    for candidate in candidates:
        try:
            parsed = json.loads(candidate)
            if isinstance(parsed, dict):
                return parsed
        except (json.JSONDecodeError, ValueError):
            pass

    # Balanced-brace scan across prose-wrapped JSON output.
    start = text.find("{")
    while start != -1:
        depth = 0
        in_string = False
        escape = False
        for idx in range(start, len(text)):
            ch = text[idx]
            if in_string:
                if escape:
                    escape = False
                elif ch == "\\":
                    escape = True
                elif ch == '"':
                    in_string = False
            else:
                if ch == '"':
                    in_string = True
                elif ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        snippet = text[start : idx + 1]
                        try:
                            parsed = json.loads(snippet)
                            if isinstance(parsed, dict):
                                return parsed
                        except (json.JSONDecodeError, ValueError):
                            break
        start = text.find("{", start + 1)

    return None


def get_ai_status() -> dict[str, Any]:
    """Return active AI provider status without exposing secrets."""
    resolved = resolve_provider()
    return {
        "active_provider": resolved.active_provider,
        "configured_providers": resolved.configured_providers,
        "model": resolved.model,
        "demo_mode": resolved.demo_mode,
    }


def _load_portfolio_snapshot(db: Session) -> dict[str, Any]:
    profile = db.query(Profile).order_by(Profile.id.asc()).first()
    projects = (
        db.query(Project)
        .order_by(Project.featured.desc(), Project.display_order.asc(), Project.id.asc())
        .all()
    )
    skills = (
        db.query(Skill)
        .order_by(Skill.category.asc(), Skill.proficiency.desc(), Skill.display_order.asc())
        .all()
    )
    experience = (
        db.query(Experience)
        .order_by(Experience.display_order.asc(), Experience.id.asc())
        .all()
    )
    education = (
        db.query(Education)
        .order_by(Education.display_order.asc(), Education.id.asc())
        .all()
    )
    certifications = (
        db.query(Certification)
        .order_by(Certification.display_order.asc(), Certification.id.asc())
        .all()
    )

    profile_dict = None
    if profile is not None:
        profile_dict = {
            "full_name": profile.full_name,
            "headline": profile.headline,
            "subheadline": profile.subheadline or "",
            "bio": profile.bio or "",
            "location": profile.location or "",
            "email": profile.email or "",
            "github_url": profile.github_url or "",
            "linkedin_url": profile.linkedin_url or "",
            "twitter_url": profile.twitter_url or "",
            "resume_url": profile.resume_url or "",
            "availability_status": profile.availability_status or "",
        }

    project_list = [
        {
            "title": p.title,
            "slug": p.slug,
            "summary": p.summary or "",
            "description": p.description or "",
            "category": p.category or "Full-Stack",
            "tech_stack": [str(t) for t in (p.tech_stack or [])],
            "highlights": [str(h) for h in (p.highlights or [])],
            "github_url": p.github_url or "",
            "live_url": p.live_url or "",
            "featured": bool(p.featured),
        }
        for p in projects
    ]

    skill_list = [
        {
            "name": s.name,
            "category": s.category or "General",
            "proficiency": int(s.proficiency or 0),
        }
        for s in skills
    ]

    exp_list = [
        {
            "role": e.role,
            "company": e.company,
            "period": e.period or "",
            "location": e.location or "",
            "description": e.description or "",
            "highlights": [str(h) for h in (e.highlights or [])],
        }
        for e in experience
    ]

    education_list = [
        {
            "degree": edu.degree,
            "institution": edu.institution,
            "period": edu.period or "",
            "score": edu.score or "",
            "highlights": [str(h) for h in (edu.highlights or [])],
        }
        for edu in education
    ]

    certification_list = [
        {
            "title": cert.title,
            "issuer": cert.issuer,
            "date_label": cert.date_label or "",
            "credential_url": cert.credential_url or "",
        }
        for cert in certifications
    ]

    return {
        "profile": profile_dict,
        "projects": project_list,
        "skills": skill_list,
        "experience": exp_list,
        "education": education_list,
        "certifications": certification_list,
    }


def _format_portfolio_context(snapshot: dict[str, Any]) -> str:
    sections: list[str] = []
    profile = snapshot.get("profile")
    if profile:
        lines = [
            f"Name: {profile['full_name']}",
            f"Headline: {profile['headline']}",
        ]
        if profile["subheadline"]:
            lines.append(f"Focus: {profile['subheadline']}")
        if profile["location"]:
            lines.append(f"Location: {profile['location']}")
        if profile["availability_status"]:
            lines.append(f"Availability: {profile['availability_status']}")
        if profile["email"]:
            lines.append(f"Email: {profile['email']}")
        if profile["github_url"]:
            lines.append(f"GitHub: {profile['github_url']}")
        if profile["linkedin_url"]:
            lines.append(f"LinkedIn: {profile['linkedin_url']}")
        if profile["bio"]:
            lines.append(f"Bio: {profile['bio']}")
        sections.append("## Profile\n" + "\n".join(lines))

    projects = snapshot.get("projects") or []
    if projects:
        proj_lines = []
        for p in projects[:12]:
            stack = ", ".join(p["tech_stack"][:8])
            tag = " [Featured]" if p["featured"] else ""
            proj_lines.append(
                f"- {p['title']}{tag} ({p['category']}): {p['summary']}"
                + (f" Tech: {stack}." if stack else "")
            )
            if p["highlights"]:
                proj_lines.append(f"  Highlights: {'; '.join(p['highlights'][:3])}")
        sections.append("## Projects\n" + "\n".join(proj_lines))

    skills = snapshot.get("skills") or []
    if skills:
        grouped: dict[str, list[str]] = {}
        for s in skills:
            grouped.setdefault(s["category"], []).append(f"{s['name']} ({s['proficiency']}%)")
        skill_lines = [f"- {cat}: {', '.join(items)}" for cat, items in grouped.items()]
        sections.append("## Skills\n" + "\n".join(skill_lines))

    experience = snapshot.get("experience") or []
    if experience:
        exp_lines = []
        for e in experience[:8]:
            loc = f" | {e['location']}" if e["location"] else ""
            exp_lines.append(f"- {e['role']} at {e['company']} ({e['period']}{loc}): {e['description']}")
            if e["highlights"]:
                exp_lines.append(f"  Highlights: {'; '.join(e['highlights'][:3])}")
        sections.append("## Experience\n" + "\n".join(exp_lines))

    education = snapshot.get("education") or []
    if education:
        edu_lines = []
        for edu in education[:8]:
            score = f" | Score: {edu['score']}" if edu["score"] else ""
            edu_lines.append(f"- {edu['degree']} — {edu['institution']} ({edu['period']}{score})")
            if edu["highlights"]:
                edu_lines.append(f"  Highlights: {'; '.join(edu['highlights'][:3])}")
        sections.append("## Education\n" + "\n".join(edu_lines))

    certifications = snapshot.get("certifications") or []
    if certifications:
        cert_lines = []
        for cert in certifications[:10]:
            date_part = f" ({cert['date_label']})" if cert["date_label"] else ""
            url_part = f" | Credential: {cert['credential_url']}" if cert["credential_url"] else ""
            cert_lines.append(f"- {cert['title']} — {cert['issuer']}{date_part}{url_part}")
        sections.append("## Certifications\n" + "\n".join(cert_lines))

    context = "\n\n".join(sections) if sections else "No portfolio records are currently stored."
    if len(context) > MAX_CONTEXT_CHARS:
        context = context[:MAX_CONTEXT_CHARS] + "\n...[truncated]"
    return context


def _build_suggested_prompts(snapshot: dict[str, Any]) -> list[str]:
    profile = snapshot.get("profile")
    owner = profile["full_name"] if profile else DEFAULT_OWNER
    projects = snapshot.get("projects") or []
    skills = snapshot.get("skills") or []
    education = snapshot.get("education") or []
    certifications = snapshot.get("certifications") or []
    prompts: list[str] = []
    if projects:
        prompts.append(f"Tell me about {projects[0]['title']}")
    else:
        prompts.append(f"What projects has {owner} built?")
    if skills:
        categories = list(dict.fromkeys(s["category"] for s in skills))
        if len(categories) >= 2:
            prompts.append(f"Summarize {owner}'s {categories[0]} and {categories[1]} skills")
        else:
            prompts.append(f"What is {owner}'s core tech stack?")
    else:
        prompts.append(f"What technologies does {owner} use?")
    if education or certifications:
        prompts.append(f"Share {owner}'s education and certifications")
    else:
        prompts.append(f"Walk through {owner}'s work experience")
    prompts.append(f"How can I contact {owner}?")
    return prompts[:4]


def _demo_chat_reply(message: str, snapshot: dict[str, Any]) -> str:
    query = message.strip().lower()
    profile = snapshot.get("profile")
    projects = snapshot.get("projects") or []
    skills = snapshot.get("skills") or []
    experience = snapshot.get("experience") or []
    education = snapshot.get("education") or []
    certifications = snapshot.get("certifications") or []
    owner = profile["full_name"] if profile else DEFAULT_OWNER

    # Match a specific project mentioned by title or slug tokens.
    for project in projects:
        title_l = project["title"].lower()
        slug_l = project["slug"].lower().replace("-", " ")
        if title_l in query or (slug_l and slug_l in query):
            stack = ", ".join(project["tech_stack"]) if project["tech_stack"] else "Not listed"
            bullets = "\n".join(f"- {h}" for h in project["highlights"][:4])
            links = []
            if project["github_url"]:
                links.append(f"GitHub: {project['github_url']}")
            if project["live_url"]:
                links.append(f"Live: {project['live_url']}")
            parts = [
                f"**{project['title']}** ({project['category']})",
                project["summary"] or project["description"],
                f"Tech stack: {stack}",
            ]
            if bullets:
                parts.append(f"Key highlights:\n{bullets}")
            if links:
                parts.append(" | ".join(links))
            return "\n\n".join(parts)

    wants_education = any(
        word in query
        for word in (
            "education", "degree", "mca", "bsc", "b.sc", "college", "university",
            "score", "percentage", "gpa", "cgpa", "academic", "study", "studied",
            "graduate", "graduated",
        )
    )
    wants_certs = any(
        word in query
        for word in (
            "certification", "certifications", "certificate", "certificates",
            "certified", "cert", "certs", "course", "coursework", "guvi",
            "iit-m", "pravartak", "credential", "credentials",
        )
    )
    if wants_education or wants_certs:
        sections: list[str] = []
        if wants_education:
            if education:
                edu_lines = [f"**{owner}'s Education:**"]
                for edu in education:
                    score_part = f" — {edu['score']}" if edu["score"] else ""
                    edu_lines.append(
                        f"- **{edu['degree']}**, {edu['institution']} ({edu['period']}{score_part})"
                    )
                    if edu["highlights"]:
                        edu_lines.append(f"  Highlights: {'; '.join(edu['highlights'][:2])}")
                sections.append("\n".join(edu_lines))
            else:
                sections.append(f"No education entries are currently stored for {owner}.")
        if wants_certs:
            if certifications:
                cert_lines = [f"**{owner}'s Certifications:**"]
                for cert in certifications:
                    date_part = f" ({cert['date_label']})" if cert["date_label"] else ""
                    line = f"- **{cert['title']}** — {cert['issuer']}{date_part}"
                    if cert["credential_url"]:
                        line += f" | Credential: {cert['credential_url']}"
                    cert_lines.append(line)
                sections.append("\n".join(cert_lines))
            else:
                sections.append(f"No certifications are currently stored for {owner}.")
        return "\n\n".join(sections)

    if any(word in query for word in ("contact", "email", "hire", "available", "availability", "reach", "freelance", "resume", "linkedin", "github", "website", "domain")):
        if not profile:
            return f"Contact details for {owner} are not yet populated in the database. Please add a Profile in the Admin panel."
        lines = [f"You can reach **{owner}** through the following channels:"]
        if profile["availability_status"]:
            lines.append(f"- Availability: {profile['availability_status']}")
        if profile["location"]:
            lines.append(f"- Location: {profile['location']}")
        if profile["email"]:
            lines.append(f"- Email: {profile['email']}")
        lines.append(f"- Portfolio: https://{BRAND_DOMAIN}")
        if profile["github_url"]:
            lines.append(f"- GitHub: {profile['github_url']}")
        if profile["linkedin_url"]:
            lines.append(f"- LinkedIn: {profile['linkedin_url']}")
        if profile["resume_url"]:
            lines.append(f"- Resume: {profile['resume_url']}")
        lines.append("You can also submit a message directly via the Contact section on this portfolio.")
        return "\n".join(lines)

    if any(word in query for word in ("experience", "career", "history", "company", "companies", "job", "role", "background", "work", "intern", "internship", "stackly", "sentient")):
        if not experience:
            return f"No work experience entries are currently stored for {owner}."
        lines = [f"Here is {owner}'s recorded experience ({len(experience)} role{'s' if len(experience) != 1 else ''}):"]
        for exp in experience[:5]:
            loc = f", {exp['location']}" if exp["location"] else ""
            lines.append(f"- **{exp['role']}** at **{exp['company']}** ({exp['period']}{loc}) — {exp['description']}")
            if exp["highlights"]:
                lines.append(f"  Key impact: {exp['highlights'][0]}")
        return "\n".join(lines)

    if any(word in query for word in ("project", "portfolio", "built", "build", "app", "apps", "showcase", "demo", "github")):
        if not projects:
            return f"No projects are currently stored for {owner}."
        featured = [p for p in projects if p["featured"]] or projects[:5]
        lines = [f"{owner} has **{len(projects)}** project{'s' if len(projects) != 1 else ''} in this portfolio. Highlights include:"]
        for p in featured[:6]:
            stack = f" [{', '.join(p['tech_stack'][:4])}]" if p["tech_stack"] else ""
            lines.append(f"- **{p['title']}** ({p['category']}): {p['summary']}{stack}")
        lines.append("Ask me about any project by name for its full stack and highlights.")
        return "\n".join(lines)

    if any(word in query for word in ("skill", "tech", "stack", "language", "framework", "tool", "frontend", "backend", "database", "devops", "cloud", "deployment", "ai", "ml")):
        if not skills:
            return f"No skills are currently recorded for {owner}."
        grouped: dict[str, list[str]] = {}
        for s in skills:
            grouped.setdefault(s["category"], []).append(f"{s['name']} ({s['proficiency']}%)")
        matched_cats = [c for c in grouped if c.lower() in query]
        selected = matched_cats if matched_cats else list(grouped.keys())
        lines = [f"Here is {owner}'s tech stack from the live portfolio database:"]
        for cat in selected:
            lines.append(f"- **{cat}**: {', '.join(grouped[cat])}")
        return "\n".join(lines)

    if any(word in query for word in ("who", "about", "bio", "introduce", "intro", "hi", "hello", "hey")):
        if profile:
            intro = f"Hi! I'm the AI portfolio assistant for **{owner}** ({BRAND_DOMAIN}) — {profile['headline']}."
            if profile["bio"]:
                intro += f"\n\n{profile['bio']}"
            summary_bits = []
            if projects:
                summary_bits.append(f"{len(projects)} project{'s' if len(projects) != 1 else ''}")
            if skills:
                summary_bits.append(f"{len(skills)} skill{'s' if len(skills) != 1 else ''}")
            if experience:
                summary_bits.append(f"{len(experience)} experience role{'s' if len(experience) != 1 else ''}")
            if education:
                summary_bits.append(f"{len(education)} degree{'s' if len(education) != 1 else ''}")
            if certifications:
                summary_bits.append(f"{len(certifications)} certification{'s' if len(certifications) != 1 else ''}")
            if summary_bits:
                intro += f"\n\nI can answer questions grounded in {', '.join(summary_bits)}."
            return intro
        return f"Hi! I'm running in demo portfolio mode for {BRAND_DOMAIN}. Add profile, projects, skills, experience, education, and certification entries to ground my responses."

    # Token search across projects, skills, education, and certifications before generic fallback.
    query_tokens = [
        tok for tok in re.findall(r"[a-z0-9+#.-]{2,}", query) if tok not in _STOPWORDS
    ]
    if query_tokens:
        matching_projects = []
        for p in projects:
            haystack = " ".join(
                [p["title"], p["summary"], p["description"], p["category"], *p["tech_stack"]]
            ).lower()
            hits = sum(1 for tok in query_tokens if tok in haystack)
            if hits:
                matching_projects.append((hits, p))
        matching_projects.sort(key=lambda item: item[0], reverse=True)

        matching_skills = [
            s for s in skills if any(tok in s["name"].lower() or tok in s["category"].lower() for tok in query_tokens)
        ]
        matching_edu = [
            edu
            for edu in education
            if any(tok in f"{edu['degree']} {edu['institution']} {edu['period']}".lower() for tok in query_tokens)
        ]
        matching_certs = [
            cert
            for cert in certifications
            if any(tok in f"{cert['title']} {cert['issuer']} {cert['date_label']}".lower() for tok in query_tokens)
        ]

        if matching_projects or matching_skills or matching_edu or matching_certs:
            lines = [f"Here's what I found in {owner}'s portfolio related to your question:"]
            if matching_projects:
                lines.append("Projects:")
                for _, p in matching_projects[:3]:
                    lines.append(f"- **{p['title']}** ({p['category']}): {p['summary']}")
            if matching_skills:
                skill_str = ", ".join(f"{s['name']} ({s['proficiency']}%)" for s in matching_skills[:8])
                lines.append(f"Skills: {skill_str}")
            if matching_edu:
                lines.append("Education:")
                for edu in matching_edu[:2]:
                    score_part = f" — {edu['score']}" if edu["score"] else ""
                    lines.append(f"- **{edu['degree']}**, {edu['institution']} ({edu['period']}{score_part})")
            if matching_certs:
                lines.append("Certifications:")
                for cert in matching_certs[:3]:
                    date_part = f" ({cert['date_label']})" if cert["date_label"] else ""
                    lines.append(f"- **{cert['title']}** — {cert['issuer']}{date_part}")
            return "\n".join(lines)

    summary = f"I'm answering in **demo mode** using live data from **{owner}'s** portfolio ({BRAND_DOMAIN})"
    if projects or skills or experience or education or certifications:
        summary += (
            f" ({len(projects)} projects, {len(skills)} skills, {len(experience)} experience entries, "
            f"{len(education)} degrees, {len(certifications)} certifications)."
        )
    else:
        summary += "."
    summary += (
        " Try asking about specific projects, skills by category, work experience, education, certifications, or contact details."
        " Configure `GEMINI_API_KEY`, `OPENAI_API_KEY`, `GROQ_API_KEY`, or `AI_PROVIDER=ollama` in `.env` for live LLM responses."
    )
    return summary


def chat_with_portfolio(
    db: Session,
    *,
    message: str,
    history: Sequence[dict[str, str]] | None = None,
    session_id: str | None = None,
) -> dict[str, Any]:
    """Answer a visitor question grounded in live portfolio DB records."""
    clean_message = message.strip()
    effective_session = (session_id or "default").strip() or "default"
    snapshot = _load_portfolio_snapshot(db)
    suggested_prompts = _build_suggested_prompts(snapshot)

    resolved = resolve_provider()
    reply_text = ""
    provider = DEMO_PROVIDER
    model = DEMO_MODEL
    demo_mode = True

    if not resolved.demo_mode:
        context = _format_portfolio_context(snapshot)
        owner = snapshot["profile"]["full_name"] if snapshot.get("profile") else DEFAULT_OWNER
        system_prompt = (
            f"You are the friendly, accurate AI portfolio assistant for {owner} ({BRAND_DOMAIN}). "
            "Answer visitor questions strictly using the portfolio context below "
            "(profile, projects, skills, experience, education, and certifications). "
            "Never share or invent a phone number. "
            "If something is not listed in the context, state that clearly instead of guessing. "
            "Keep answers concise (2-6 sentences or crisp bullet points) and professional.\n\n"
            f"PORTFOLIO CONTEXT:\n{context}"
        )

        llm_messages: list[dict[str, str]] = []
        if history:
            for item in list(history)[-MAX_HISTORY_MESSAGES:]:
                role = str(item.get("role", "")).strip().lower()
                content = str(item.get("content", "")).strip()[:2000]
                if role in ("user", "assistant") and content:
                    llm_messages.append({"role": role, "content": content})
        llm_messages.append({"role": "user", "content": clean_message})

        try:
            response = generate_text(
                llm_messages,
                system_prompt=system_prompt,
                temperature=0.4,
                max_tokens=700,
                json_mode=False,
                resolution=resolved,
            )
            reply_text = response.text
            provider = response.provider
            model = response.model
            demo_mode = False
        except AIProviderError as exc:
            logger.warning("Chat live provider failed (%s); falling back to demo mode.", exc)

    if not reply_text:
        reply_text = _demo_chat_reply(clean_message, snapshot)
        provider = DEMO_PROVIDER
        model = DEMO_MODEL
        demo_mode = True

    _log_chat(
        db,
        session_id=effective_session,
        user_message=clean_message,
        assistant_reply=reply_text,
        provider=provider,
        model=model,
        demo_mode=demo_mode,
    )

    return {
        "reply": reply_text,
        "provider": provider,
        "model": model,
        "demo_mode": demo_mode,
        "suggested_prompts": suggested_prompts,
    }


def _detect_language(code: str, requested_language: str | None) -> str:
    lang = (requested_language or "auto").strip().lower()
    if lang and lang != "auto":
        return lang

    if re.search(r"^\s*(SELECT|INSERT|UPDATE|DELETE|CREATE TABLE|WITH\s+\w+\s+AS)\b", code, re.IGNORECASE | re.MULTILINE):
        return "sql"
    if re.search(r"\bdef\s+\w+\s*\(|\bfrom\s+[\w.]+\s+import\b|\bimport\s+[\w.]+", code) and "function " not in code:
        return "python"
    if re.search(r":\s*(string|number|boolean|unknown|any|Record<|Promise<)|\binterface\s+\w+\s*\{", code):
        return "typescript"
    if re.search(r"\bpublic\s+(class|static\s+void\s+main)|System\.out\.println", code):
        return "java"
    if re.search(r"#include\s*<|std::\w+|int\s+main\s*\(", code):
        return "cpp"
    if re.search(r"\bconst\s+\w+\s*=|\bfunction\s+\w+\s*\(|=>|\bexport\s+default\b", code):
        return "javascript"
    if re.search(r"\bpackage\s+\w+|\bfunc\s+\w+\s*\(", code):
        return "go"
    if re.search(r"\bfn\s+\w+\s*\(|\blet\s+mut\b", code):
        return "rust"
    return "generic"


def _demo_explain_code(code: str, language: str, detail_level: str) -> dict[str, Any]:
    detected = _detect_language(code, language)
    lines = code.splitlines()
    non_empty = [line for line in lines if line.strip()]
    comment_lines = [
        line for line in non_empty if line.lstrip().startswith(("#", "//", "/*", "*", "--"))
    ]

    imports = re.findall(
        r"^\s*(?:import\s+[\w.{},\s*]+|from\s+[\w.]+\s+import\s+[\w.*,\s()]+|#include\s*<[^>]+>)",
        code,
        flags=re.MULTILINE,
    )
    py_defs = re.findall(r"^\s*(?:async\s+)?def\s+(\w+)\s*\(", code, flags=re.MULTILINE)
    py_classes = re.findall(r"^\s*class\s+(\w+)\b", code, flags=re.MULTILINE)
    js_funcs = re.findall(
        r"(?:async\s+)?function\s+(\w+)\s*\(|\b(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?(?:\([^)]*\)|\w+)\s*=>",
        code,
    )
    js_func_names = [a or b for a, b in js_funcs if a or b]
    funcs = list(dict.fromkeys([*py_defs, *js_func_names]))

    loop_lines = [
        (idx + 1, line)
        for idx, line in enumerate(lines)
        if re.search(r"\b(for|while)\b", line) and not line.lstrip().startswith(("#", "//", "*"))
    ]
    nested_loop = False
    for i in range(len(loop_lines) - 1):
        l1_num, l1 = loop_lines[i]
        l2_num, l2 = loop_lines[i + 1]
        indent1 = len(l1) - len(l1.lstrip())
        indent2 = len(l2) - len(l2.lstrip())
        if l2_num - l1_num <= 10 and indent2 > indent1:
            nested_loop = True
            break

    has_try = bool(re.search(r"\b(try|catch|except|rescue)\b", code))
    has_async = bool(re.search(r"\b(async|await|Promise)\b", code))
    has_sql_star = bool(re.search(r"SELECT\s+\*", code, re.IGNORECASE))
    has_bare_except = bool(re.search(r"except\s*:", code))
    has_eval = bool(re.search(r"\b(eval|exec)\s*\(", code))
    has_secret_hint = bool(re.search(r"(api[_-]?key|password|secret)\s*[:=]\s*['\"][^'\"]{6,}['\"]", code, re.IGNORECASE))
    has_todo = bool(re.search(r"\b(TODO|FIXME|HACK)\b", code))
    has_recursion = any(
        len(re.findall(rf"\b{re.escape(fn)}\s*\(", code)) >= 2 for fn in funcs
    )

    if detected == "sql":
        if re.search(r"\bJOIN\b", code, re.IGNORECASE):
            complexity = "Query complexity depends on join keys and indexes; ensure indexed JOIN/WHERE columns."
        else:
            complexity = "O(log n) with an index on filtered columns, or O(n) for a full table scan."
    elif nested_loop:
        complexity = "Estimated O(n^2) time due to nested iteration; O(1)–O(n) extra space depending on buffering."
    elif has_recursion and loop_lines:
        complexity = "Recursive with iteration — check branching factor and base case to avoid exponential blowup."
    elif has_recursion:
        complexity = "Recursive — O(d) call-stack space where d is recursion depth; verify base case termination."
    elif loop_lines:
        complexity = "Estimated O(n) time across input iteration; review nested helper calls for hidden quadratic work."
    else:
        complexity = "Estimated O(1) control flow for fixed-size operations (excluding called library work)."

    lang_label = detected.upper() if detected in ("sql", "cpp") else detected.title()
    summary_bits = [f"{lang_label} snippet with {len(lines)} line{'s' if len(lines) != 1 else ''} ({len(non_empty)} non-empty)."]
    if py_classes:
        summary_bits.append(f"Defines class(es): {', '.join(py_classes[:4])}.")
    if funcs:
        summary_bits.append(f"Defines function(s): {', '.join(funcs[:5])}.")
    if has_async:
        summary_bits.append("Uses asynchronous control flow.")
    if detected == "sql":
        clauses = [c for c in ("SELECT", "FROM", "JOIN", "WHERE", "GROUP BY", "ORDER BY", "LIMIT") if re.search(rf"\b{c}\b", code, re.IGNORECASE)]
        if clauses:
            summary_bits.append(f"Executes SQL clauses: {', '.join(clauses)}.")
    summary = " ".join(summary_bits)

    breakdown: list[str] = []
    if imports:
        breakdown.append(f"Dependencies/imports: {len(imports)} import statement(s) load external modules or symbols.")
    if py_classes:
        breakdown.append(f"Type definitions: declares {', '.join(py_classes[:5])}.")
    if funcs:
        breakdown.append(f"Callable units: implements {', '.join(funcs[:6])}.")
    if loop_lines:
        breakdown.append(
            f"Iteration: contains {len(loop_lines)} loop construct(s)"
            + (" including nested loops." if nested_loop else ".")
        )
    if has_async:
        breakdown.append("Concurrency: uses async/await or Promises for non-blocking I/O.")
    if has_try:
        breakdown.append("Error handling: includes explicit try/except/catch guards.")
    if detected == "sql":
        breakdown.append("Data query: projects/mutates relational rows; inspect filters and joins for selectivity.")
    if not breakdown:
        breakdown.append("Executes sequential statements/expressions to compute or return a value.")
    if detail_level == "detailed":
        breakdown.append(
            f"Readability snapshot: {len(comment_lines)} comment line(s), "
            f"{len(lines) - len(non_empty)} blank separator line(s)."
        )

    max_breakdown = 3 if detail_level == "concise" else 7
    breakdown = breakdown[:max_breakdown]

    improvements: list[str] = []
    if has_secret_hint:
        improvements.append("Move hardcoded credentials or API keys into environment variables rather than source literals.")
    if has_eval:
        improvements.append("Avoid eval()/exec() on untrusted input; use explicit parsing or safe dispatch maps instead.")
    if has_bare_except:
        improvements.append("Replace bare `except:` clauses with specific exception types so real bugs are not masked.")
    if has_sql_star:
        improvements.append("Replace `SELECT *` with explicit column names to cut payload size and prevent schema surprises.")
    if nested_loop:
        improvements.append("Check whether the nested loop can use a hash map/set lookup to reduce O(n^2) work to O(n).")
    if not has_try and (has_async or detected in ("python", "javascript", "typescript", "java")):
        improvements.append("Add structured error handling around I/O, parsing, or boundary inputs with clear error context.")
    if has_todo:
        improvements.append("Resolve or track TODO/FIXME markers in issue tracking before shipping to production.")
    if not comment_lines and len(non_empty) >= 12:
        improvements.append("Add a brief docstring or header comment explaining inputs, outputs, and edge-case assumptions.")
    if not improvements:
        improvements.append("Add targeted unit tests covering empty inputs, boundary values, and failure paths.")
        if detail_level == "detailed":
            improvements.append("Keep functions small and single-purpose with explicit type annotations where supported.")

    return {
        "summary": summary,
        "breakdown": breakdown,
        "complexity": complexity,
        "improvements": improvements[:6],
    }


def explain_code(
    db: Session,
    *,
    code: str,
    language: str = "auto",
    detail_level: str = "detailed",
) -> dict[str, Any]:
    """Explain a code snippet using the active AI provider or deterministic analyzer."""
    clean_code = code.strip()
    clean_lang = (language or "auto").strip().lower() or "auto"
    clean_detail = "concise" if detail_level == "concise" else "detailed"

    resolved = resolve_provider()
    result_data: dict[str, Any] | None = None
    provider = DEMO_PROVIDER
    model = DEMO_MODEL
    demo_mode = True

    if not resolved.demo_mode:
        system_prompt = (
            "You are a senior software engineer explaining code clearly. "
            "Respond ONLY with a valid JSON object using these exact keys: "
            '{"summary": string, "breakdown": string[], "complexity": string, "improvements": string[]}. '
            f"Tailor verbosity to detail_level='{clean_detail}'."
        )
        user_prompt = (
            f"Language hint: {clean_lang}\n"
            f"Detail level: {clean_detail}\n\n"
            f"Code:\n```\n{clean_code}\n```"
        )
        try:
            response = generate_text(
                [{"role": "user", "content": user_prompt}],
                system_prompt=system_prompt,
                temperature=0.2,
                max_tokens=1100,
                json_mode=True,
                resolution=resolved,
            )
            parsed = extract_json_object(response.text)
            if parsed is not None:
                fallback = _demo_explain_code(clean_code, clean_lang, clean_detail)
                result_data = {
                    "summary": str(parsed.get("summary") or fallback["summary"]).strip(),
                    "breakdown": _safe_str_list(parsed.get("breakdown"), fallback["breakdown"], limit=8),
                    "complexity": str(parsed.get("complexity") or fallback["complexity"]).strip(),
                    "improvements": _safe_str_list(parsed.get("improvements"), fallback["improvements"], limit=8),
                }
                provider = response.provider
                model = response.model
                demo_mode = False
            else:
                logger.warning("code-explain returned non-JSON output; falling back to demo mode.")
        except AIProviderError as exc:
            logger.warning("code-explain live provider failed (%s); falling back to demo mode.", exc)

    if result_data is None:
        result_data = _demo_explain_code(clean_code, clean_lang, clean_detail)
        provider = DEMO_PROVIDER
        model = DEMO_MODEL
        demo_mode = True

    _log_tool(
        db,
        tool_name="code-explain",
        input_preview=f"[{clean_lang}/{clean_detail}] {clean_code}",
        output_preview=result_data["summary"],
        provider=provider,
        model=model,
        demo_mode=demo_mode,
    )

    return {
        **result_data,
        "provider": provider,
        "demo_mode": demo_mode,
    }


def _alias_present(text_lower: str, alias: str) -> bool:
    if any(ch in alias for ch in "+#./"):
        return re.search(rf"(?<![a-z0-9]){re.escape(alias)}(?![a-z0-9])", text_lower) is not None
    return re.search(rf"\b{re.escape(alias)}\b", text_lower) is not None


def _extract_skills(text: str) -> set[str]:
    lower = text.lower()
    found: set[str] = set()
    for canonical, aliases in _SKILL_TAXONOMY.items():
        if any(_alias_present(lower, alias) for alias in aliases):
            found.add(canonical)
    return found


def _extract_keywords(text: str) -> set[str]:
    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]{2,}", text.lower())
    return {tok.strip(".-") for tok in tokens if tok not in _STOPWORDS and len(tok.strip(".-")) >= 3}


def _demo_resume_match(resume_text: str, job_description: str) -> dict[str, Any]:
    resume_skills = _extract_skills(resume_text)
    jd_skills = _extract_skills(job_description)

    matching_skills = sorted(resume_skills & jd_skills)
    missing_skills = sorted(jd_skills - resume_skills)

    resume_kw = _extract_keywords(resume_text)
    jd_kw = _extract_keywords(job_description)
    kw_overlap = (len(resume_kw & jd_kw) / len(jd_kw)) if jd_kw else 0.0

    if jd_skills:
        skill_overlap = len(matching_skills) / len(jd_skills)
        raw_score = round((skill_overlap * 78.0 + kw_overlap * 22.0))
    else:
        raw_score = round(kw_overlap * 100.0)
        # Surface top shared descriptive keywords when no taxonomy skills appeared.
        matching_skills = sorted(list(resume_kw & jd_kw))[:8]
        missing_skills = sorted(list(jd_kw - resume_kw))[:6]

    match_score = max(0, min(100, int(raw_score)))

    tailored_bullets: list[str] = []
    if matching_skills:
        top_pair = ", ".join(matching_skills[:3])
        tailored_bullets.append(
            f"Built and shipped production features leveraging {top_pair}, aligning architecture choices with reliability and maintainability targets."
        )
    if len(matching_skills) >= 2:
        tailored_bullets.append(
            f"Collaborated across the stack using {matching_skills[0]} and {matching_skills[1]} to streamline delivery, testing, and deployment workflows."
        )
    if missing_skills:
        gaps = ", ".join(missing_skills[:3])
        tailored_bullets.append(
            f"If applicable to your real experience, explicitly highlight hands-on exposure or adjacent projects related to {gaps} — avoid claiming unverified skills."
        )
    tailored_bullets.append(
        "Quantify impact on your top 2-3 role bullets (e.g., latency reduction, test coverage, user adoption, or deployment speed) to stand out in recruiter screening."
    )

    if match_score >= 75:
        tier = "Strong alignment"
    elif match_score >= 50:
        tier = "Moderate alignment"
    else:
        tier = "Partial alignment"

    if jd_skills:
        summary = (
            f"{tier} ({match_score}/100): matched {len(matching_skills)} of {len(jd_skills)} "
            f"identified role skill(s). "
            + (
                f"Prioritize clarifying or building experience in {', '.join(missing_skills[:4])}."
                if missing_skills
                else "Every detected role skill is represented on the resume."
            )
        )
    else:
        summary = (
            f"{tier} ({match_score}/100) based on terminology overlap between the resume and job description."
        )

    return {
        "match_score": match_score,
        "matching_skills": matching_skills[:20],
        "missing_skills": missing_skills[:20],
        "tailored_bullets": tailored_bullets[:5],
        "summary": summary,
    }


def match_resume_to_jd(
    db: Session,
    *,
    resume_text: str,
    job_description: str,
) -> dict[str, Any]:
    """Compare resume text against a job description and return overlap analysis."""
    clean_resume = resume_text.strip()
    clean_jd = job_description.strip()

    resolved = resolve_provider()
    result_data: dict[str, Any] | None = None
    provider = DEMO_PROVIDER
    model = DEMO_MODEL
    demo_mode = True

    if not resolved.demo_mode:
        system_prompt = (
            "You are a technical hiring advisor evaluating resume-to-job alignment accurately and honestly. "
            "Never invent experience the candidate does not have. Respond ONLY with a valid JSON object: "
            '{"match_score": integer 0-100, "matching_skills": string[], "missing_skills": string[], '
            '"tailored_bullets": string[], "summary": string}.'
        )
        user_prompt = (
            f"RESUME:\n{clean_resume}\n\n"
            f"JOB DESCRIPTION:\n{clean_jd}"
        )
        try:
            response = generate_text(
                [{"role": "user", "content": user_prompt}],
                system_prompt=system_prompt,
                temperature=0.2,
                max_tokens=1100,
                json_mode=True,
                resolution=resolved,
            )
            parsed = extract_json_object(response.text)
            if parsed is not None:
                fallback = _demo_resume_match(clean_resume, clean_jd)
                try:
                    score = int(round(float(parsed.get("match_score", fallback["match_score"]))))
                except (TypeError, ValueError):
                    score = fallback["match_score"]
                result_data = {
                    "match_score": max(0, min(100, score)),
                    "matching_skills": _safe_str_list(parsed.get("matching_skills"), fallback["matching_skills"], limit=20),
                    "missing_skills": _safe_str_list(parsed.get("missing_skills"), fallback["missing_skills"], limit=20),
                    "tailored_bullets": _safe_str_list(parsed.get("tailored_bullets"), fallback["tailored_bullets"], limit=6),
                    "summary": str(parsed.get("summary") or fallback["summary"]).strip(),
                }
                provider = response.provider
                model = response.model
                demo_mode = False
            else:
                logger.warning("resume-match returned non-JSON output; falling back to demo mode.")
        except AIProviderError as exc:
            logger.warning("resume-match live provider failed (%s); falling back to demo mode.", exc)

    if result_data is None:
        result_data = _demo_resume_match(clean_resume, clean_jd)
        provider = DEMO_PROVIDER
        model = DEMO_MODEL
        demo_mode = True

    _log_tool(
        db,
        tool_name="resume-match",
        input_preview=f"Resume({len(clean_resume)}c) vs JD({len(clean_jd)}c): {clean_jd}",
        output_preview=f"Score {result_data['match_score']}/100 - {result_data['summary']}",
        provider=provider,
        model=model,
        demo_mode=demo_mode,
    )

    return {
        **result_data,
        "provider": provider,
        "demo_mode": demo_mode,
    }


def _demo_enhance_prompt(idea: str, target_use: str, tone: str) -> dict[str, Any]:
    use_key = (target_use or "coding").strip().lower() or "coding"
    tone_key = (tone or "technical").strip().lower() or "technical"

    role_map = {
        "coding": "a principal software engineer specializing in clean, testable production code",
        "architecture": "a staff systems architect experienced in distributed systems, security, and maintainability",
        "writing": "an experienced technical editor and communicator",
        "research": "a rigorous research analyst who distinguishes verified facts from assumptions",
        "agent": "an autonomous AI workflow designer creating reliable, tool-using agent prompts",
    }
    output_map = {
        "coding": "Provide (1) minimal design plan, (2) complete runnable code, (3) edge cases handled, and (4) verification steps/tests.",
        "architecture": "Provide (1) high-level architecture diagram/flow, (2) component contracts, (3) trade-offs and risks, and (4) rollout steps.",
        "writing": "Provide (1) clear headline/hook, (2) scannable structured sections, (3) concrete examples, and (4) crisp call-to-action.",
        "research": "Provide (1) executive summary, (2) structured comparison table, (3) key evidence/limitations, and (4) recommended next actions.",
        "agent": "Provide (1) objective and scope boundaries, (2) allowed tools and guardrails, (3) step-by-step execution loop, and (4) stop/escalation criteria.",
    }
    tone_guidance = {
        "technical": "Use precise engineering terminology, avoid fluff, and surface concrete trade-offs.",
        "concise": "Keep sentences tight and scannable; prefer bullets over long paragraphs.",
        "creative": "Offer original framing and memorable metaphors while remaining actionable.",
        "executive": "Lead with outcomes, business impact, risk, and decision options in plain language.",
    }

    role = role_map.get(use_key, f"a senior specialist in {use_key}")
    output_spec = output_map.get(use_key, "Provide structured, immediately actionable output with clear acceptance criteria.")
    style_note = tone_guidance.get(tone_key, f"Maintain a {tone_key} tone throughout.")

    enhanced_prompt = (
        f"## Objective\n{idea}\n\n"
        "## Context & Constraints\n"
        "- Clarify any missing assumptions explicitly before jumping into conclusions.\n"
        "- Prioritize correctness, simplicity, and real-world edge cases over speculative complexity.\n"
        "- Do not fabricate facts, APIs, metrics, or unverified claims.\n\n"
        "## Output Format\n"
        f"{output_spec}\n\n"
        "## Quality & Style\n"
        f"{style_note}\n"
        "End with a brief checklist verifying the result satisfies the objective."
    )

    system_prompt = (
        f"You are {role}. {style_note} "
        "State assumptions plainly, validate inputs and edge cases, and keep recommendations grounded and verifiable."
    )

    key_improvements = [
        f"Added explicit role framing tailored to `{use_key}` tasks.",
        "Separated objective, constraints, output format, and quality checklist for predictable results.",
        f"Encoded `{tone_key}` tone guidance so the model stays consistent.",
        "Added anti-hallucination guardrails requiring explicit assumptions instead of guesses.",
    ]

    variations = [
        f"Concise: Act as {role}. Accomplish this in <= 8 bullets with clear next steps: {idea}",
        f"Step-by-step: First list 3 clarifying assumptions and edge cases for '{idea}', then draft the final {use_key} deliverable in a {tone_key} tone.",
        f"Critic/Review: Produce an initial solution for '{idea}', critique its top 3 weaknesses, and present an improved final version.",
    ]

    return {
        "enhanced_prompt": enhanced_prompt,
        "system_prompt": system_prompt,
        "key_improvements": key_improvements,
        "variations": variations,
    }


def enhance_prompt(
    db: Session,
    *,
    idea: str,
    target_use: str = "coding",
    tone: str = "technical",
) -> dict[str, Any]:
    """Transform a rough idea into a structured production-ready prompt."""
    clean_idea = idea.strip()
    clean_use = (target_use or "coding").strip().lower() or "coding"
    clean_tone = (tone or "technical").strip().lower() or "technical"

    resolved = resolve_provider()
    result_data: dict[str, Any] | None = None
    provider = DEMO_PROVIDER
    model = DEMO_MODEL
    demo_mode = True

    if not resolved.demo_mode:
        system_prompt = (
            "You are a prompt engineering specialist. Improve the user's raw idea into a clear, "
            "structured prompt with constraints and output format. Respond ONLY with valid JSON: "
            '{"enhanced_prompt": string, "system_prompt": string, "key_improvements": string[], "variations": string[]}.'
        )
        user_prompt = (
            f"Raw idea: {clean_idea}\n"
            f"Target use: {clean_use}\n"
            f"Tone: {clean_tone}"
        )
        try:
            response = generate_text(
                [{"role": "user", "content": user_prompt}],
                system_prompt=system_prompt,
                temperature=0.45,
                max_tokens=1200,
                json_mode=True,
                resolution=resolved,
            )
            parsed = extract_json_object(response.text)
            if parsed is not None:
                fallback = _demo_enhance_prompt(clean_idea, clean_use, clean_tone)
                result_data = {
                    "enhanced_prompt": str(parsed.get("enhanced_prompt") or fallback["enhanced_prompt"]).strip(),
                    "system_prompt": str(parsed.get("system_prompt") or fallback["system_prompt"]).strip(),
                    "key_improvements": _safe_str_list(parsed.get("key_improvements"), fallback["key_improvements"], limit=6),
                    "variations": _safe_str_list(parsed.get("variations"), fallback["variations"], limit=5),
                }
                provider = response.provider
                model = response.model
                demo_mode = False
            else:
                logger.warning("prompt-enhance returned non-JSON output; falling back to demo mode.")
        except AIProviderError as exc:
            logger.warning("prompt-enhance live provider failed (%s); falling back to demo mode.", exc)

    if result_data is None:
        result_data = _demo_enhance_prompt(clean_idea, clean_use, clean_tone)
        provider = DEMO_PROVIDER
        model = DEMO_MODEL
        demo_mode = True

    _log_tool(
        db,
        tool_name="prompt-enhance",
        input_preview=f"[{clean_use}/{clean_tone}] {clean_idea}",
        output_preview=result_data["enhanced_prompt"],
        provider=provider,
        model=model,
        demo_mode=demo_mode,
    )

    return {
        **result_data,
        "provider": provider,
        "demo_mode": demo_mode,
    }


def _parse_tech_hint(tech_hint: str, combined_text: str) -> list[str]:
    items: list[str] = []
    if tech_hint.strip():
        for raw in re.split(r"[,;/|\n]+", tech_hint):
            token = raw.strip()
            if not token:
                continue
            normalized = _TECH_DISPLAY_NAMES.get(token.lower(), token)
            if normalized not in items:
                items.append(normalized)

    if not items:
        detected = sorted(_extract_skills(combined_text))
        items = detected[:6]

    return items[:10]


def _infer_category(combined_text: str) -> str:
    lower = combined_text.lower()
    if any(k in lower for k in ("3d", "three.js", "threejs", "webgl", "shader", "canvas", "vr", "ar")):
        return "3D / Creative"
    if any(k in lower for k in ("ai", "llm", "rag", "ml", "agent", "chatbot", "nlp", "gemini", "openai", "ollama")):
        return "AI / ML"
    if any(k in lower for k in ("docker", "kubernetes", "ci/cd", "terraform", "infra", "devops", "deploy")):
        return "DevOps / Cloud"
    if any(k in lower for k in ("etl", "pipeline", "analytics", "dashboard", "data warehouse", "spark")):
        return "Data Engineering"
    if any(k in lower for k in ("mobile", "ios", "android", "react native", "flutter")):
        return "Mobile"
    if any(k in lower for k in ("api", "microservice", "backend", "database", "worker", "queue")):
        return "Backend / API"
    return "Full-Stack"


def _demo_generate_project(title: str, notes: str, tech_hint: str) -> dict[str, Any]:
    combined = f"{title} {notes} {tech_hint}"
    category = _infer_category(combined)
    tech_stack = _parse_tech_hint(tech_hint, combined)

    if not tech_stack:
        default_stacks = {
            "AI / ML": ["Python", "FastAPI", "React", "MySQL", "Docker"],
            "3D / Creative": ["React", "Three.js", "WebGL", "Vite", "CSS"],
            "DevOps / Cloud": ["Docker", "GitHub Actions", "Nginx", "Linux", "Python"],
            "Backend / API": ["Python", "FastAPI", "MySQL", "SQLAlchemy", "Pytest"],
            "Data Engineering": ["Python", "SQL", "Pandas", "Docker", "PostgreSQL"],
            "Mobile": ["TypeScript", "React", "REST APIs", "SQLite"],
        }
        tech_stack = default_stacks.get(category, ["React", "FastAPI", "Python", "MySQL", "Docker"])

    primary_tech = ", ".join(tech_stack[:3])
    summary = (
        f"{title} is a {category.lower()} application built with {primary_tech}"
        + (f" focusing on {notes.strip().rstrip('.')}." if notes.strip() else " designed for clean UX, modularity, and production readiness.")
    )
    if len(summary) > 220:
        summary = summary[:217].rstrip() + "..."

    description_parts = [
        f"{title} delivers a structured {category.lower()} workflow powered by {', '.join(tech_stack[:5])}.",
    ]
    if notes.strip():
        description_parts.append(f"Project goals and notes: {notes.strip()}")
    description_parts.append(
        "The architecture emphasizes clear API contracts, input validation, resilient error handling, "
        "and responsive UI/UX so the project can be run locally or deployed cleanly to cloud hosting."
    )

    highlights = [
        f"Architected modular {category.lower()} components using {primary_tech}.",
        "Implemented strict input validation, structured error responses, and environment-based configuration.",
        "Added responsive flows and clear observability/logging for smooth debugging and demos.",
        "Packaged with reproducible local setup and automated test coverage.",
    ]

    return {
        "summary": summary,
        "description": "\n\n".join(description_parts),
        "tech_stack": tech_stack,
        "highlights": highlights,
        "category": category,
    }


def generate_project_draft(
    db: Session,
    *,
    title: str,
    notes: str = "",
    tech_hint: str = "",
) -> dict[str, Any]:
    """Generate structured portfolio project copy for authenticated admins."""
    clean_title = title.strip()
    clean_notes = (notes or "").strip()
    clean_hint = (tech_hint or "").strip()

    resolved = resolve_provider()
    result_data: dict[str, Any] | None = None
    provider = DEMO_PROVIDER
    model = DEMO_MODEL
    demo_mode = True

    if not resolved.demo_mode:
        system_prompt = (
            "You are helping a software developer write polished portfolio project entries. "
            "Do not invent fake performance percentages or user counts that were not provided in the notes. "
            "Respond ONLY with a valid JSON object: "
            '{"summary": string, "description": string, "tech_stack": string[], '
            '"highlights": string[], "category": string}.'
        )
        user_prompt = (
            f"Project title: {clean_title}\n"
            f"Notes: {clean_notes or '(none provided)'}\n"
            f"Tech hint: {clean_hint or '(infer reasonable stack)'}"
        )
        try:
            response = generate_text(
                [{"role": "user", "content": user_prompt}],
                system_prompt=system_prompt,
                temperature=0.5,
                max_tokens=1100,
                json_mode=True,
                resolution=resolved,
            )
            parsed = extract_json_object(response.text)
            if parsed is not None:
                fallback = _demo_generate_project(clean_title, clean_notes, clean_hint)
                result_data = {
                    "summary": str(parsed.get("summary") or fallback["summary"]).strip(),
                    "description": str(parsed.get("description") or fallback["description"]).strip(),
                    "tech_stack": _safe_str_list(parsed.get("tech_stack"), fallback["tech_stack"], limit=12),
                    "highlights": _safe_str_list(parsed.get("highlights"), fallback["highlights"], limit=6),
                    "category": str(parsed.get("category") or fallback["category"]).strip()[:64],
                }
                provider = response.provider
                model = response.model
                demo_mode = False
            else:
                logger.warning("generate-project returned non-JSON output; falling back to demo mode.")
        except AIProviderError as exc:
            logger.warning("generate-project live provider failed (%s); falling back to demo mode.", exc)

    if result_data is None:
        result_data = _demo_generate_project(clean_title, clean_notes, clean_hint)
        provider = DEMO_PROVIDER
        model = DEMO_MODEL
        demo_mode = True

    _log_tool(
        db,
        tool_name="generate-project",
        input_preview=f"Title: {clean_title} | Tech: {clean_hint} | Notes: {clean_notes}",
        output_preview=result_data["summary"],
        provider=provider,
        model=model,
        demo_mode=demo_mode,
    )

    return {
        **result_data,
        "provider": provider,
        "demo_mode": demo_mode,
    }


def _normalize_reply_subject(subject: str) -> str:
    cleaned = re.sub(r"\s+", " ", (subject or "")).strip()
    if not cleaned:
        return f"Re: Your message on {BRAND_DOMAIN}"
    if re.match(r"^re\s*:", cleaned, flags=re.IGNORECASE):
        return cleaned[:200]
    return f"Re: {cleaned}"[:200]


def _demo_draft_reply(
    *,
    sender_name: str,
    subject: str,
    original_message: str,
    tone: str,
    notes: str,
    profile_dict: dict[str, Any] | None,
) -> dict[str, str]:
    owner = (profile_dict or {}).get("full_name") or DEFAULT_OWNER
    availability = (profile_dict or {}).get("availability_status") or ""
    headline = (profile_dict or {}).get("headline") or "Full Stack Developer"
    subheadline = (profile_dict or {}).get("subheadline") or "React JS · Python FastAPI · MySQL"
    reply_subject = _normalize_reply_subject(subject)

    first_name = sender_name.strip().split()[0] if sender_name.strip() else "there"
    msg_lower = original_message.lower()
    note_clean = notes.strip()

    is_hiring = any(
        w in msg_lower
        for w in ("role", "position", "job", "hiring", "interview", "opportunity", "opening", "recruit", "developer")
    )
    is_collab = any(
        w in msg_lower
        for w in ("project", "collaborat", "freelance", "build", "website", "app", "contract", "partner")
    )

    if is_hiring:
        topic_line = (
            f"Thank you for reaching out about the opportunity."
            + (f" I'm currently {availability.lower()}." if availability else "")
            + " I would be glad to share more details about my experience and discuss how my background aligns with the role."
        )
        concise_topic = (
            "Thanks for reaching out about the opportunity."
            + (f" I'm currently {availability.lower()}." if availability else "")
            + " Happy to connect via email to discuss next steps."
        )
    elif is_collab:
        topic_line = (
            f"Thank you for reaching out about collaborating on your project. "
            f"As a {headline} ({subheadline}), I'd love to learn more about your goals, timeline, and scope."
        )
        concise_topic = (
            f"Thanks for your note about collaborating. I'd be glad to hear more about your scope and timeline over email."
        )
    else:
        topic_line = (
            f"Thank you for getting in touch through {BRAND_DOMAIN}. "
            "I appreciate you taking the time to write and would be happy to continue the conversation via email."
        )
        concise_topic = (
            f"Thanks for reaching out via {BRAND_DOMAIN}. Happy to follow up on this over email."
        )

    if tone == "concise":
        parts = [f"Hi {first_name},", "", concise_topic]
        if note_clean:
            parts.extend(["", note_clean])
        parts.extend(["", f"Best,\n{owner}\n{BRAND_DOMAIN}"])
    elif tone == "friendly":
        parts = [
            f"Hi {first_name},",
            "",
            f"So glad to hear from you! {topic_line}",
        ]
        if note_clean:
            parts.extend(["", note_clean])
        parts.extend(
            [
                "",
                "Looking forward to hearing back — feel free to reply directly to this email with any details or convenient times to chat.",
                "",
                f"Warm regards,\n{owner}\n{BRAND_DOMAIN}",
            ]
        )
    else:
        parts = [
            f"Hello {first_name},",
            "",
            topic_line,
        ]
        if note_clean:
            parts.extend(["", note_clean])
        parts.extend(
            [
                "",
                "Please feel free to share any additional details or preferred next steps by replying to this email.",
                "",
                f"Best regards,\n{owner}\n{BRAND_DOMAIN}",
            ]
        )

    return {
        "subject": reply_subject,
        "body": "\n".join(parts),
    }


def draft_reply(
    db: Session,
    *,
    sender_name: str,
    original_message: str,
    subject: str = "",
    tone: str = "professional",
    notes: str = "",
    message_id: int | None = None,
) -> dict[str, Any]:
    """Draft a reply to a contact inbox message using live profile grounding."""
    clean_sender = sender_name.strip()
    clean_original = original_message.strip()
    clean_subject = (subject or "").strip()
    clean_tone = (tone or "professional").strip().lower()
    if clean_tone not in ("professional", "friendly", "concise"):
        clean_tone = "professional"
    clean_notes = (notes or "").strip()

    profile = db.query(Profile).order_by(Profile.id.asc()).first()
    profile_dict: dict[str, Any] | None = None
    if profile is not None:
        profile_dict = {
            "full_name": profile.full_name,
            "headline": profile.headline,
            "subheadline": profile.subheadline or "",
            "email": profile.email or "",
            "availability_status": profile.availability_status or "",
            "location": profile.location or "",
            "linkedin_url": profile.linkedin_url or "",
            "github_url": profile.github_url or "",
        }

    owner = (profile_dict or {}).get("full_name") or DEFAULT_OWNER
    resolved = resolve_provider()
    result_data: dict[str, str] | None = None
    provider = DEMO_PROVIDER
    model = DEMO_MODEL
    demo_mode = True

    if not resolved.demo_mode:
        profile_lines = [f"Name: {owner}", f"Portfolio: https://{BRAND_DOMAIN}"]
        if profile_dict:
            if profile_dict["headline"]:
                profile_lines.append(f"Headline: {profile_dict['headline']}")
            if profile_dict["subheadline"]:
                profile_lines.append(f"Stack: {profile_dict['subheadline']}")
            if profile_dict["availability_status"]:
                profile_lines.append(f"Availability: {profile_dict['availability_status']}")
            if profile_dict["location"]:
                profile_lines.append(f"Location: {profile_dict['location']}")

        system_prompt = (
            f"You are drafting an email reply on behalf of {owner} ({BRAND_DOMAIN}). "
            f"Write in a {clean_tone} tone. Stay grounded in the sender's message, owner profile, "
            "and optional reply notes. Never invent phone numbers, dates, pricing, or unverified commitments. "
            'Respond ONLY with a valid JSON object: {"subject": string, "body": string}.\n\n'
            "OWNER PROFILE:\n" + "\n".join(profile_lines)
        )
        user_prompt = (
            f"Sender name: {clean_sender}\n"
            f"Original subject: {clean_subject or '(no subject)'}\n"
            f"Original message:\n{clean_original}\n\n"
            f"Requested tone: {clean_tone}\n"
            f"Owner notes to include: {clean_notes or '(none)'}"
        )
        try:
            response = generate_text(
                [{"role": "user", "content": user_prompt}],
                system_prompt=system_prompt,
                temperature=0.35,
                max_tokens=700,
                json_mode=True,
                resolution=resolved,
            )
            parsed = extract_json_object(response.text)
            if parsed is not None:
                fallback = _demo_draft_reply(
                    sender_name=clean_sender,
                    subject=clean_subject,
                    original_message=clean_original,
                    tone=clean_tone,
                    notes=clean_notes,
                    profile_dict=profile_dict,
                )
                draft_subject = str(parsed.get("subject") or fallback["subject"]).strip()[:200]
                draft_body = str(parsed.get("body") or fallback["body"]).strip()
                if draft_body:
                    result_data = {"subject": draft_subject, "body": draft_body}
                    provider = response.provider
                    model = response.model
                    demo_mode = False
            else:
                logger.warning("draft-reply returned non-JSON output; falling back to demo mode.")
        except AIProviderError as exc:
            logger.warning("draft-reply live provider failed (%s); falling back to demo mode.", exc)

    if result_data is None:
        result_data = _demo_draft_reply(
            sender_name=clean_sender,
            subject=clean_subject,
            original_message=clean_original,
            tone=clean_tone,
            notes=clean_notes,
            profile_dict=profile_dict,
        )
        provider = DEMO_PROVIDER
        model = DEMO_MODEL
        demo_mode = True

    msg_tag = f"#{message_id} " if message_id is not None else ""
    _log_tool(
        db,
        tool_name="draft-reply",
        input_preview=f"[{clean_tone}] {msg_tag}{clean_sender} | {clean_subject}: {clean_original}",
        output_preview=f"{result_data['subject']} — {result_data['body']}",
        provider=provider,
        model=model,
        demo_mode=demo_mode,
    )

    return {
        "subject": result_data["subject"],
        "body": result_data["body"],
        "provider": provider,
        "model": model,
        "demo_mode": demo_mode,
    }
