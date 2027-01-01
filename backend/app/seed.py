"""Idempotent database seed data matching database/seed.sql (Vinothini R)."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.config import settings
from app.models import (
    AdminUser,
    Certification,
    Education,
    Experience,
    Profile,
    Project,
    SchemaMigration,
    Skill,
)
from app.security import hash_password

DEFAULT_PROFILE = {
    "full_name": "Vinothini R",
    "headline": "Full Stack Developer",
    "subheadline": "React JS · Python FastAPI · MySQL",
    "bio": (
        "Full Stack Developer building multi-module web applications with "
        "React JS (Vite), Python FastAPI, MySQL, SQLAlchemy 2.0, and Pydantic v2. "
        "Shipped a live three-role delivery platform featuring separate JWT "
        "authentication, role-based access control, and cloud deployment on Vercel, "
        "Render, and Aiven. Experienced optimizing high-traffic APIs via pagination, "
        "MySQL indexing, separate list/detail endpoints, and skeleton loading, and "
        "independently turning written specifications into debugged, tested modules."
    ),
    "location": "Erode, Tamil Nadu",
    "email": "vinothiniramkrishnan638@gmail.com",
    "github_url": "https://github.com/vinothiniramkrishnan638",
    "linkedin_url": "https://www.linkedin.com/in/vinothini-ramakrishnan-111b8b333",
    "twitter_url": "",
    "resume_url": "",
    "availability_status": "Open to Full-Stack Developer Roles",
}

DEFAULT_PROJECTS = [
    {
        "title": "Village Fresh — Farm Products Delivery Platform",
        "slug": "village-fresh-farm-products-delivery-platform",
        "summary": (
            "Live 3-role farm products delivery platform with independent JWT "
            "authentication, RBAC dashboards, and end-to-end order tracking."
        ),
        "description": (
            "Engineered an end-to-end full-stack platform across eight modules "
            "unifying customer ordering, admin management, and delivery fulfillment. "
            "Features three separate JWT authentication contexts (Customer, Admin, "
            "Delivery Partner) and live deployment across Vercel, Render, and Aiven."
        ),
        "category": "Full-Stack",
        "tech_stack": [
            "React (Vite)",
            "Tailwind CSS",
            "Python FastAPI",
            "MySQL",
            "JWT",
            "Vercel",
            "Render",
            "Aiven",
        ],
        "highlights": [
            (
                "Engineered an end-to-end full-stack platform across eight modules "
                "unifying customer ordering, admin management, and delivery fulfillment, "
                "including catalog, cart, checkout, address CRUD, and a multi-step order "
                "tracking timeline."
            ),
            (
                "Implemented three independent role-based authentication systems "
                "(Customer, Admin, Delivery Partner) with separate JWT contexts, "
                "dedicated dashboards, and a delivery-partner portal syncing status "
                "updates back to the customer tracker."
            ),
            (
                "Deployed the application live end-to-end with the frontend on Vercel, "
                "backend on Render, and MySQL database on Aiven."
            ),
        ],
        "github_url": "https://github.com/vinothiniramkrishnan638/Farm-products-delivery-platform",
        "live_url": "https://farm-products-delivery-platform.vercel.app",
        "accent_color": "#10b981",
        "featured": True,
        "display_order": 1,
    },
    {
        "title": "BIXOO — Order List Performance Optimization",
        "slug": "bixoo-order-list-performance-optimization",
        "summary": (
            "Backend API and MySQL optimization focused on fast order listing, "
            "bounded pagination, and responsive UI loading states."
        ),
        "description": (
            "Optimized a high-traffic order list backend with bounded pagination, "
            "indexed MySQL queries for filtering and sorting, slim list-view payloads "
            "separated from detail endpoints, and frontend skeleton loading states."
        ),
        "category": "Backend",
        "tech_stack": ["Python FastAPI", "MySQL", "SQLAlchemy", "Pagination", "Indexing"],
        "highlights": [
            (
                "Optimized a high-traffic order list backend with bounded pagination and "
                "indexed MySQL queries for efficient filtering and sorting as order data grew."
            ),
            (
                "Trimmed list payloads with slim list-view responses, separated list and "
                "detail endpoints, and added frontend skeleton loading states to keep "
                "response times low and responsive."
            ),
        ],
        "github_url": "",
        "live_url": "",
        "accent_color": "#22d3ee",
        "featured": True,
        "display_order": 2,
    },
    {
        "title": "Admin Operations Portal",
        "slug": "admin-operations-portal",
        "summary": (
            "Role-aware React administration portal with nested protected routes, "
            "lazy loading, and error boundaries."
        ),
        "description": (
            "Built a shared dashboard layout with nested, protected, and dynamic routes "
            "powered by URL search parameters across users, reports, and settings pages, "
            "complete with Admin/Staff RBAC, lazy loading, error handling, and "
            "unsaved-changes protection."
        ),
        "category": "Frontend",
        "tech_stack": ["React JS", "React Router", "RBAC", "Lazy Loading"],
        "highlights": [
            (
                "Built a shared dashboard layout with nested, protected, and dynamic "
                "routes plus URL search parameters across users, reports, and settings pages."
            ),
            (
                "Added role-based access control (Admin, Staff), lazy-loaded routes, "
                "route-level error handling, a 404 catch-all, and unsaved-changes protection."
            ),
        ],
        "github_url": "",
        "live_url": "",
        "accent_color": "#8b5cf6",
        "featured": True,
        "display_order": 3,
    },
    {
        "title": "Shopping Cart Management (Redux Toolkit)",
        "slug": "shopping-cart-management-redux-toolkit",
        "summary": (
            "Centralized React shopping cart state management built with Redux Toolkit "
            "slices and live order totals."
        ),
        "description": (
            "Developed centralized cart state using Redux Toolkit (configureStore, "
            "createSlice, useSelector, useDispatch) with full item quantity controls "
            "and a live responsive summary of items, subtotal, and total price."
        ),
        "category": "Frontend",
        "tech_stack": ["React JS", "Redux Toolkit", "CSS"],
        "highlights": [
            (
                "Developed centralized cart state (configureStore, createSlice, "
                "useSelector, useDispatch) supporting add, increment/decrement quantity, "
                "remove, and clear actions with a live responsive summary of items, "
                "subtotal, and total price."
            ),
        ],
        "github_url": "",
        "live_url": "",
        "accent_color": "#f59e0b",
        "featured": False,
        "display_order": 4,
    },
    {
        "title": "3D AI Developer Portfolio",
        "slug": "vinothini-3d-ai-portfolio",
        "summary": (
            "Interactive scroll-driven 3D developer portfolio with multi-provider "
            "AI tools lab and JWT-protected admin dashboard."
        ),
        "description": (
            "Full-stack personal developer portfolio built with React (Vite), "
            "Three.js / React Three Fiber, Python FastAPI, MySQL, and Docker. "
            "Deployed live with a grounded AI portfolio chatbot, AI Tools Lab, "
            "and a single-owner JWT Admin CMS."
        ),
        "category": "AI & Full-Stack",
        "tech_stack": [
            "React (Vite)",
            "Three.js",
            "React Three Fiber",
            "Python FastAPI",
            "MySQL",
            "JWT",
            "Docker",
        ],
        "highlights": [
            "Scroll-driven 3D journey with obsidian glassmorphism and WebGL fallback",
            "Pluggable multi-provider AI layer (Gemini, OpenAI, Groq, Ollama, grounded demo fallback)",
            "AI portfolio chatbot and AI Tools Lab (Code Explainer, Resume/JD Matcher, Prompt Enhancer)",
            "Single-owner JWT Admin Dashboard with AI content helper and reply composer",
        ],
        "github_url": "https://github.com/vinothiniramkrishnan638/portfolio",
        "live_url": "https://vinothini-3d-portfolio.vercel.app",
        "accent_color": "#22d3ee",
        "featured": True,
        "display_order": 5,
    },
]

DEFAULT_SKILLS = [
    {"name": "React JS (Vite)", "category": "Frontend", "proficiency": 92, "icon": "atom", "display_order": 1},
    {"name": "React Hooks & Router", "category": "Frontend", "proficiency": 90, "icon": "git-branch", "display_order": 2},
    {"name": "Redux Toolkit", "category": "Frontend", "proficiency": 84, "icon": "layers", "display_order": 3},
    {"name": "Tailwind CSS", "category": "Frontend", "proficiency": 88, "icon": "palette", "display_order": 4},
    {"name": "HTML5 & CSS3", "category": "Frontend", "proficiency": 92, "icon": "layout", "display_order": 5},
    {"name": "JavaScript (ES6+)", "category": "Frontend", "proficiency": 88, "icon": "code", "display_order": 6},
    {"name": "Python", "category": "Backend", "proficiency": 90, "icon": "terminal", "display_order": 7},
    {"name": "FastAPI", "category": "Backend", "proficiency": 92, "icon": "zap", "display_order": 8},
    {"name": "REST API & CRUD", "category": "Backend", "proficiency": 92, "icon": "server", "display_order": 9},
    {"name": "Pydantic v2", "category": "Backend", "proficiency": 88, "icon": "check-circle", "display_order": 10},
    {"name": "JWT Auth & RBAC", "category": "Backend", "proficiency": 90, "icon": "shield", "display_order": 11},
    {"name": "Node.js & Express", "category": "Backend", "proficiency": 72, "icon": "cpu", "display_order": 12},
    {"name": "MySQL", "category": "Database", "proficiency": 90, "icon": "database", "display_order": 13},
    {"name": "SQLAlchemy 2.0 (DeclarativeBase)", "category": "Database", "proficiency": 88, "icon": "table", "display_order": 14},
    {"name": "MongoDB", "category": "Database", "proficiency": 70, "icon": "hard-drive", "display_order": 15},
    {"name": "VS Code & Git / GitHub", "category": "Tools & Deployment", "proficiency": 88, "icon": "git-merge", "display_order": 16},
    {"name": "Postman / Thunder Client / MongoDB Compass", "category": "Tools & Deployment", "proficiency": 86, "icon": "send", "display_order": 17},
    {"name": "Vercel / Render / Netlify / Aiven", "category": "Tools & Deployment", "proficiency": 88, "icon": "cloud", "display_order": 18},
]

DEFAULT_EXPERIENCE = [
    {
        "role": "BI Developer",
        "company": "Sentient Scripts Pvt. Ltd.",
        "period": "Aug 2024 – Oct 2024",
        "location": "India",
        "description": "Supported reporting and data analysis initiatives.",
        "highlights": ["Supported reporting and data analysis initiatives."],
        "display_order": 1,
    },
]

DEFAULT_EDUCATION = [
    {
        "degree": "MCA (Master of Computer Application)",
        "institution": "Government Arts & Science College",
        "period": "2021–2023",
        "score": "80.10%",
        "highlights": [],
        "display_order": 1,
    },
    {
        "degree": "B.Sc. Computer Science",
        "institution": "Gobi Arts and Science College",
        "period": "2018–2021",
        "score": "68.11%",
        "highlights": [],
        "display_order": 2,
    },
]

DEFAULT_CERTIFICATIONS = [
    {
        "title": "IIT-M Pravartak Certified Full Stack Development with AI Tools",
        "issuer": "GUVI",
        "date_label": "Mar–Jun 2025",
        "credential_url": "",
        "display_order": 1,
    },
    {
        "title": "React JS, Advanced JavaScript, Database, HTML/CSS/Tailwind CSS, Node.js",
        "issuer": "GUVI Full Stack Programme",
        "date_label": "Jun 2025",
        "credential_url": "",
        "display_order": 2,
    },
]


def seed_database(db: Session) -> None:
    """Seed admin account and verified portfolio data idempotently."""
    admin_email = settings.ADMIN_EMAIL.strip().lower()
    if not db.query(AdminUser).filter(AdminUser.email == admin_email).first():
        db.add(
            AdminUser(
                email=admin_email,
                name=settings.ADMIN_NAME.strip() or "Vinothini R",
                password_hash=hash_password(settings.ADMIN_PASSWORD),
            )
        )

    if db.query(Profile).first() is None:
        db.add(Profile(**DEFAULT_PROFILE))

    existing_slugs = {row[0] for row in db.query(Project.slug).all()}
    for project_data in DEFAULT_PROJECTS:
        if project_data["slug"] not in existing_slugs:
            db.add(Project(**project_data))

    existing_skills = {
        (name, category) for name, category in db.query(Skill.name, Skill.category).all()
    }
    for skill_data in DEFAULT_SKILLS:
        key = (skill_data["name"], skill_data["category"])
        if key not in existing_skills:
            db.add(Skill(**skill_data))

    existing_experience = {
        (role, company) for role, company in db.query(Experience.role, Experience.company).all()
    }
    for exp_data in DEFAULT_EXPERIENCE:
        key = (exp_data["role"], exp_data["company"])
        if key not in existing_experience:
            db.add(Experience(**exp_data))

    existing_education = {
        (degree, institution)
        for degree, institution in db.query(Education.degree, Education.institution).all()
    }
    for edu_data in DEFAULT_EDUCATION:
        key = (edu_data["degree"], edu_data["institution"])
        if key not in existing_education:
            db.add(Education(**edu_data))

    existing_certifications = {
        (title, issuer)
        for title, issuer in db.query(Certification.title, Certification.issuer).all()
    }
    for cert_data in DEFAULT_CERTIFICATIONS:
        key = (cert_data["title"], cert_data["issuer"])
        if key not in existing_certifications:
            db.add(Certification(**cert_data))

    db.commit()


RESUME_MIGRATION_VERSION = "2026_resume_stackly_v1"
REMOVE_STACKLY_MIGRATION_VERSION = "2027_remove_stackly_v1"

_LEGACY_SKILL_RENAMES: tuple[tuple[str, str, str], ...] = (
    ("SQLAlchemy 2.0", "Database", "SQLAlchemy 2.0 (DeclarativeBase)"),
    ("Git & GitHub", "Tools & Deployment", "VS Code & Git / GitHub"),
    ("Postman / Thunder Client", "Tools & Deployment", "Postman / Thunder Client / MongoDB Compass"),
)


def apply_one_time_migrations(db: Session) -> bool:
    """Apply pending one-time data migrations exactly once.

    Returns True when any migration was applied, or False if all are already
    recorded in schema_migrations (protecting subsequent /admin edits forever).
    Never modifies admin_users, contact_messages, ai_chat_logs, ai_tool_logs,
    educations, or certifications.
    """
    applied_any = False

    if (
        db.query(SchemaMigration)
        .filter(SchemaMigration.version == RESUME_MIGRATION_VERSION)
        .first()
        is None
    ):
        # 1. Profile
        profile = db.query(Profile).order_by(Profile.id.asc()).first()
        if profile is None:
            db.add(Profile(**DEFAULT_PROFILE))
        else:
            for field in (
                "full_name",
                "headline",
                "subheadline",
                "bio",
                "location",
                "email",
                "github_url",
                "linkedin_url",
                "availability_status",
            ):
                setattr(profile, field, DEFAULT_PROFILE[field])

        # 2. Projects (normalize legacy portfolio slug if present, then upsert 5 projects)
        has_new_slug = (
            db.query(Project.id).filter(Project.slug == "vinothini-3d-ai-portfolio").first()
            is not None
        )
        if not has_new_slug:
            legacy_proj = (
                db.query(Project).filter(Project.slug == "3d-ai-developer-portfolio").first()
            )
            if legacy_proj is not None:
                legacy_proj.slug = "vinothini-3d-ai-portfolio"
                db.flush()

        for project_data in DEFAULT_PROJECTS:
            existing_proj = db.query(Project).filter(Project.slug == project_data["slug"]).first()
            if existing_proj is None:
                db.add(Project(**project_data))
            else:
                for key, value in project_data.items():
                    if key != "slug":
                        setattr(existing_proj, key, value)

        # 3. Skills (safe in-place renames, remove superseded legacy dupes, then upsert/sync all 18)
        for old_name, category, new_name in _LEGACY_SKILL_RENAMES:
            target_exists = (
                db.query(Skill.id)
                .filter(Skill.name == new_name, Skill.category == category)
                .first()
                is not None
            )
            legacy_skill = (
                db.query(Skill)
                .filter(Skill.name == old_name, Skill.category == category)
                .first()
            )
            if legacy_skill is not None:
                if target_exists:
                    db.delete(legacy_skill)
                else:
                    legacy_skill.name = new_name
                db.flush()

        for skill_data in DEFAULT_SKILLS:
            existing_skill = (
                db.query(Skill)
                .filter(Skill.name == skill_data["name"], Skill.category == skill_data["category"])
                .first()
            )
            if existing_skill is None:
                db.add(Skill(**skill_data))
            else:
                existing_skill.proficiency = skill_data["proficiency"]
                existing_skill.icon = skill_data["icon"]
                existing_skill.display_order = skill_data["display_order"]

        # 4. Experience (remove deprecated upskilling entry, upsert default experience)
        db.query(Experience).filter(Experience.role == "Full Stack Development Upskilling").delete(
            synchronize_session=False
        )
        for exp_data in DEFAULT_EXPERIENCE:
            existing_exp = (
                db.query(Experience)
                .filter(
                    Experience.role == exp_data["role"], Experience.company == exp_data["company"]
                )
                .first()
            )
            if existing_exp is None:
                db.add(Experience(**exp_data))
            else:
                existing_exp.period = exp_data["period"]
                existing_exp.location = exp_data["location"]
                existing_exp.description = exp_data["description"]
                existing_exp.highlights = exp_data["highlights"]
                existing_exp.display_order = exp_data["display_order"]

        db.add(SchemaMigration(version=RESUME_MIGRATION_VERSION))
        db.commit()
        applied_any = True

    if (
        db.query(SchemaMigration)
        .filter(SchemaMigration.version == REMOVE_STACKLY_MIGRATION_VERSION)
        .first()
        is None
    ):
        legacy_company = "Stack" + "ly"
        db.query(Experience).filter(Experience.company == legacy_company).delete(
            synchronize_session=False
        )
        bi_exp = (
            db.query(Experience)
            .filter(
                Experience.role == "BI Developer",
                Experience.company == "Sentient Scripts Pvt. Ltd.",
            )
            .first()
        )
        if bi_exp is not None:
            bi_exp.display_order = 1

        db.add(SchemaMigration(version=REMOVE_STACKLY_MIGRATION_VERSION))
        db.commit()
        applied_any = True

    return applied_any
