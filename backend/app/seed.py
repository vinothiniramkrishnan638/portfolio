"""Idempotent database seed data matching database/seed.sql (Vinothini R)."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.config import settings
from app.models import AdminUser, Certification, Education, Experience, Profile, Project, Skill
from app.security import hash_password

DEFAULT_PROFILE = {
    "full_name": "Vinothini R",
    "headline": "Full Stack Developer",
    "subheadline": "React JS · Python FastAPI · MySQL",
    "bio": (
        "Full Stack Developer building multi-module web applications across "
        "React JS (Vite), Python FastAPI, MySQL, SQLAlchemy 2.0, and Pydantic v2. "
        "Shipped a live 3-role application (Customer, Admin, Delivery Partner) with "
        "separate JWT authentication, RBAC, and cloud deployment on Vercel, Render, "
        "and Aiven. Experienced in API performance tuning (pagination, MySQL indexing, "
        "slim list/detail endpoints, skeleton loading) and turning written specifications "
        "into debugged, tested modules independently."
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
            "Built 8 modules end-to-end across shopping, checkout, order tracking, "
            "admin management, and delivery partner operations. Deployed live on "
            "Vercel (React Vite frontend), Render (Python FastAPI API), and Aiven "
            "(managed MySQL), featuring three separate JWT auth systems for Customer, "
            "Admin, and Delivery Partner roles."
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
            "8 modules end-to-end across shopping, checkout, tracking, admin, and delivery",
            "3 independent JWT auth systems (Customer, Admin, Delivery Partner) with RBAC dashboards",
            "Full CRUD catalog, cart, checkout, and addresses with multi-step order tracker synced from delivery partner portal",
            "Live deployment across Vercel, Render, and Aiven managed MySQL",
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
            "Optimized growing order list workloads using bounded pagination, indexed "
            "MySQL queries for filtering and sorting, and slim list-view payloads "
            "separated from full order-detail endpoints. Paired with frontend skeleton "
            "loading states to keep list navigation responsive under load."
        ),
        "category": "Backend",
        "tech_stack": ["Python FastAPI", "MySQL", "SQLAlchemy", "Pagination", "Indexing"],
        "highlights": [
            "Bounded pagination for high-traffic growing order datasets",
            "Indexed MySQL queries for efficient filtering and sorting",
            "Slim list-view payloads with separate list and order-detail endpoints",
            "Frontend skeleton loading states keeping UI responsive",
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
            "Designed a shared-layout operations portal with nested, protected, and "
            "dynamic routes powered by URL search params across users, reports, and "
            "settings modules. Implemented Admin and Staff RBAC, route-level error "
            "boundaries, lazy-loaded chunks, 404 catch-all handling, and "
            "unsaved-changes protection."
        ),
        "category": "Frontend",
        "tech_stack": ["React JS", "React Router", "RBAC", "Lazy Loading"],
        "highlights": [
            "Nested, protected, and dynamic routes with URL search params on shared layout (users, reports, settings)",
            "Admin and Staff role-based access control",
            "Lazy-loaded routes with route-level error boundaries",
            "404 catch-all and unsaved-changes protection",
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
            "Implemented clean, predictable e-commerce cart state using configureStore "
            "and createSlice with hooks-based selection and dispatch. Supports adding "
            "items, incrementing and decrementing quantities, removing individual "
            "products, clearing the cart, and displaying live item counts, subtotals, "
            "and totals."
        ),
        "category": "Frontend",
        "tech_stack": ["React JS", "Redux Toolkit", "CSS"],
        "highlights": [
            "Centralized state via configureStore and createSlice",
            "Add, increment/decrement quantity, remove, and clear items via useSelector/useDispatch",
            "Live responsive summary of item count, subtotal, and total price",
        ],
        "github_url": "",
        "live_url": "",
        "accent_color": "#f59e0b",
        "featured": False,
        "display_order": 4,
    },
    {
        "title": "3D AI Developer Portfolio (vinothinidomainname.com)",
        "slug": "vinothini-3d-ai-portfolio",
        "summary": (
            "Interactive scroll-driven 3D developer portfolio with multi-provider "
            "AI tools lab and JWT-protected admin dashboard."
        ),
        "description": (
            "Full-stack personal developer portfolio powered by React (Vite), "
            "Three.js / React Three Fiber, Python FastAPI, MySQL, and Docker. "
            "Includes a grounded AI portfolio chatbot, AI Tools Lab (Code Explainer, "
            "Resume/JD Matcher, Prompt Enhancer), pluggable provider support (Gemini, "
            "OpenAI, Groq, Ollama, demo fallback), and a single-owner JWT Admin CMS "
            "with an AI project helper."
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
            "Single-owner JWT Admin Dashboard with AI content helper",
        ],
        "github_url": "https://github.com/vinothiniramkrishnan638",
        "live_url": "https://vinothinidomainname.com",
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
    {"name": "JWT Auth & RBAC", "category": "Backend", "proficiency": 90, "icon": "shield", "display_order": 10},
    {"name": "Pydantic v2", "category": "Backend", "proficiency": 88, "icon": "check-circle", "display_order": 11},
    {"name": "Node.js & Express", "category": "Backend", "proficiency": 72, "icon": "cpu", "display_order": 12},
    {"name": "MySQL", "category": "Database", "proficiency": 90, "icon": "database", "display_order": 13},
    {"name": "SQLAlchemy 2.0", "category": "Database", "proficiency": 88, "icon": "table", "display_order": 14},
    {"name": "MongoDB", "category": "Database", "proficiency": 70, "icon": "hard-drive", "display_order": 15},
    {"name": "Git & GitHub", "category": "Tools & Deployment", "proficiency": 88, "icon": "git-merge", "display_order": 16},
    {"name": "Postman / Thunder Client", "category": "Tools & Deployment", "proficiency": 86, "icon": "send", "display_order": 17},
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
    {
        "role": "Full Stack Development Upskilling",
        "company": "GUVI & Independent Projects",
        "period": "Oct 2024 – Dec 2025",
        "location": "Erode, Tamil Nadu",
        "description": (
            "Strengthened full-stack engineering skills through structured coursework, "
            "certifications, and deployed end-to-end projects."
        ),
        "highlights": [
            "Completed structured full-stack coursework and certifications via GUVI",
            "Built and deployed end-to-end React JS, FastAPI, and MySQL web applications",
        ],
        "display_order": 2,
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
