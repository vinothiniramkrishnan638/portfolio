-- MySQL 8 Idempotent Seed Data for Vinothini R (vinothinidomainname.com)
-- Privacy: No phone numbers are stored in this seed file.
-- Note: admin_users is seeded idempotently by backend/app/seed.py on startup
-- using ADMIN_EMAIL, ADMIN_PASSWORD, and ADMIN_NAME environment variables so
-- no password hash is hardcoded in SQL.

-- Profile (only inserted when profiles table is empty)
INSERT INTO profiles (
    full_name,
    headline,
    subheadline,
    bio,
    location,
    email,
    github_url,
    linkedin_url,
    twitter_url,
    resume_url,
    availability_status
)
SELECT
    'Vinothini R',
    'Full Stack Developer',
    'React JS · Python FastAPI · MySQL',
    'Full Stack Developer building multi-module web applications across React JS (Vite), Python FastAPI, MySQL, SQLAlchemy 2.0, and Pydantic v2. Shipped a live 3-role application (Customer, Admin, Delivery Partner) with separate JWT authentication, RBAC, and cloud deployment on Vercel, Render, and Aiven. Experienced in API performance tuning (pagination, MySQL indexing, slim list/detail endpoints, skeleton loading) and turning written specifications into debugged, tested modules independently.',
    'Erode, Tamil Nadu',
    'vinothiniramkrishnan638@gmail.com',
    'https://github.com/vinothiniramkrishnan638',
    'https://www.linkedin.com/in/vinothini-ramakrishnan-111b8b333',
    '',
    '',
    'Open to Full-Stack Developer Roles'
FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM profiles LIMIT 1);

-- Projects (5 verified projects, keyed idempotently by unique slug)
INSERT INTO projects (
    title, slug, summary, description, category,
    tech_stack, highlights, github_url, live_url,
    accent_color, featured, display_order
)
VALUES
(
    'Village Fresh — Farm Products Delivery Platform',
    'village-fresh-farm-products-delivery-platform',
    'Live 3-role farm products delivery platform with independent JWT authentication, RBAC dashboards, and end-to-end order tracking.',
    'Built 8 modules end-to-end across shopping, checkout, order tracking, admin management, and delivery partner operations. Deployed live on Vercel (React Vite frontend), Render (Python FastAPI API), and Aiven (managed MySQL), featuring three separate JWT auth systems for Customer, Admin, and Delivery Partner roles.',
    'Full-Stack',
    JSON_ARRAY('React (Vite)', 'Tailwind CSS', 'Python FastAPI', 'MySQL', 'JWT', 'Vercel', 'Render', 'Aiven'),
    JSON_ARRAY(
        '8 modules end-to-end across shopping, checkout, tracking, admin, and delivery',
        '3 independent JWT auth systems (Customer, Admin, Delivery Partner) with RBAC dashboards',
        'Full CRUD catalog, cart, checkout, and addresses with multi-step order tracker synced from delivery partner portal',
        'Live deployment across Vercel, Render, and Aiven managed MySQL'
    ),
    'https://github.com/vinothiniramkrishnan638/Farm-products-delivery-platform',
    'https://farm-products-delivery-platform.vercel.app',
    '#10b981',
    1,
    1
),
(
    'BIXOO — Order List Performance Optimization',
    'bixoo-order-list-performance-optimization',
    'Backend API and MySQL optimization focused on fast order listing, bounded pagination, and responsive UI loading states.',
    'Optimized growing order list workloads using bounded pagination, indexed MySQL queries for filtering and sorting, and slim list-view payloads separated from full order-detail endpoints. Paired with frontend skeleton loading states to keep list navigation responsive under load.',
    'Backend',
    JSON_ARRAY('Python FastAPI', 'MySQL', 'SQLAlchemy', 'Pagination', 'Indexing'),
    JSON_ARRAY(
        'Bounded pagination for high-traffic growing order datasets',
        'Indexed MySQL queries for efficient filtering and sorting',
        'Slim list-view payloads with separate list and order-detail endpoints',
        'Frontend skeleton loading states keeping UI responsive'
    ),
    '',
    '',
    '#22d3ee',
    1,
    2
),
(
    'Admin Operations Portal',
    'admin-operations-portal',
    'Role-aware React administration portal with nested protected routes, lazy loading, and error boundaries.',
    'Designed a shared-layout operations portal with nested, protected, and dynamic routes powered by URL search params across users, reports, and settings modules. Implemented Admin and Staff RBAC, route-level error boundaries, lazy-loaded chunks, 404 catch-all handling, and unsaved-changes protection.',
    'Frontend',
    JSON_ARRAY('React JS', 'React Router', 'RBAC', 'Lazy Loading'),
    JSON_ARRAY(
        'Nested, protected, and dynamic routes with URL search params on shared layout (users, reports, settings)',
        'Admin and Staff role-based access control',
        'Lazy-loaded routes with route-level error boundaries',
        '404 catch-all and unsaved-changes protection'
    ),
    '',
    '',
    '#8b5cf6',
    1,
    3
),
(
    'Shopping Cart Management (Redux Toolkit)',
    'shopping-cart-management-redux-toolkit',
    'Centralized React shopping cart state management built with Redux Toolkit slices and live order totals.',
    'Implemented clean, predictable e-commerce cart state using configureStore and createSlice with hooks-based selection and dispatch. Supports adding items, incrementing and decrementing quantities, removing individual products, clearing the cart, and displaying live item counts, subtotals, and totals.',
    'Frontend',
    JSON_ARRAY('React JS', 'Redux Toolkit', 'CSS'),
    JSON_ARRAY(
        'Centralized state via configureStore and createSlice',
        'Add, increment/decrement quantity, remove, and clear items via useSelector/useDispatch',
        'Live responsive summary of item count, subtotal, and total price'
    ),
    '',
    '',
    '#f59e0b',
    0,
    4
),
(
    '3D AI Developer Portfolio (vinothinidomainname.com)',
    'vinothini-3d-ai-portfolio',
    'Interactive scroll-driven 3D developer portfolio with multi-provider AI tools lab and JWT-protected admin dashboard.',
    'Full-stack personal developer portfolio powered by React (Vite), Three.js / React Three Fiber, Python FastAPI, MySQL, and Docker. Includes a grounded AI portfolio chatbot, AI Tools Lab (Code Explainer, Resume/JD Matcher, Prompt Enhancer), pluggable provider support (Gemini, OpenAI, Groq, Ollama, demo fallback), and a single-owner JWT Admin CMS with an AI project helper.',
    'AI & Full-Stack',
    JSON_ARRAY('React (Vite)', 'Three.js', 'React Three Fiber', 'Python FastAPI', 'MySQL', 'JWT', 'Docker'),
    JSON_ARRAY(
        'Scroll-driven 3D journey with obsidian glassmorphism and WebGL fallback',
        'Pluggable multi-provider AI layer (Gemini, OpenAI, Groq, Ollama, grounded demo fallback)',
        'AI portfolio chatbot and AI Tools Lab (Code Explainer, Resume/JD Matcher, Prompt Enhancer)',
        'Single-owner JWT Admin Dashboard with AI content helper'
    ),
    'https://github.com/vinothiniramkrishnan638',
    'https://vinothinidomainname.com',
    '#22d3ee',
    1,
    5
)
ON DUPLICATE KEY UPDATE
    slug = slug;

-- Skills (18 items across Frontend, Backend, Database, Tools & Deployment)
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'React JS (Vite)', 'Frontend', 92, 'atom', 1 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'React JS (Vite)' AND category = 'Frontend');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'React Hooks & Router', 'Frontend', 90, 'git-branch', 2 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'React Hooks & Router' AND category = 'Frontend');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'Redux Toolkit', 'Frontend', 84, 'layers', 3 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'Redux Toolkit' AND category = 'Frontend');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'Tailwind CSS', 'Frontend', 88, 'palette', 4 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'Tailwind CSS' AND category = 'Frontend');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'HTML5 & CSS3', 'Frontend', 92, 'layout', 5 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'HTML5 & CSS3' AND category = 'Frontend');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'JavaScript (ES6+)', 'Frontend', 88, 'code', 6 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'JavaScript (ES6+)' AND category = 'Frontend');

INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'Python', 'Backend', 90, 'terminal', 7 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'Python' AND category = 'Backend');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'FastAPI', 'Backend', 92, 'zap', 8 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'FastAPI' AND category = 'Backend');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'REST API & CRUD', 'Backend', 92, 'server', 9 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'REST API & CRUD' AND category = 'Backend');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'JWT Auth & RBAC', 'Backend', 90, 'shield', 10 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'JWT Auth & RBAC' AND category = 'Backend');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'Pydantic v2', 'Backend', 88, 'check-circle', 11 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'Pydantic v2' AND category = 'Backend');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'Node.js & Express', 'Backend', 72, 'cpu', 12 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'Node.js & Express' AND category = 'Backend');

INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'MySQL', 'Database', 90, 'database', 13 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'MySQL' AND category = 'Database');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'SQLAlchemy 2.0', 'Database', 88, 'table', 14 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'SQLAlchemy 2.0' AND category = 'Database');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'MongoDB', 'Database', 70, 'hard-drive', 15 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'MongoDB' AND category = 'Database');

INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'Git & GitHub', 'Tools & Deployment', 88, 'git-merge', 16 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'Git & GitHub' AND category = 'Tools & Deployment');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'Postman / Thunder Client', 'Tools & Deployment', 86, 'send', 17 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'Postman / Thunder Client' AND category = 'Tools & Deployment');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'Vercel / Render / Netlify / Aiven', 'Tools & Deployment', 88, 'cloud', 18 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'Vercel / Render / Netlify / Aiven' AND category = 'Tools & Deployment');

-- Experience (2 items)
INSERT INTO experiences (role, company, period, location, description, highlights, display_order)
SELECT
    'BI Developer',
    'Sentient Scripts Pvt. Ltd.',
    'Aug 2024 – Oct 2024',
    'India',
    'Supported reporting and data analysis initiatives.',
    JSON_ARRAY('Supported reporting and data analysis initiatives.'),
    1
FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM experiences WHERE role = 'BI Developer' AND company = 'Sentient Scripts Pvt. Ltd.');

INSERT INTO experiences (role, company, period, location, description, highlights, display_order)
SELECT
    'Full Stack Development Upskilling',
    'GUVI & Independent Projects',
    'Oct 2024 – Dec 2025',
    'Erode, Tamil Nadu',
    'Strengthened full-stack engineering skills through structured coursework, certifications, and deployed end-to-end projects.',
    JSON_ARRAY(
        'Completed structured full-stack coursework and certifications via GUVI',
        'Built and deployed end-to-end React JS, FastAPI, and MySQL web applications'
    ),
    2
FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM experiences WHERE role = 'Full Stack Development Upskilling' AND company = 'GUVI & Independent Projects');

-- Education (2 items)
INSERT INTO educations (degree, institution, period, score, highlights, display_order)
SELECT
    'MCA (Master of Computer Application)',
    'Government Arts & Science College',
    '2021–2023',
    '80.10%',
    JSON_ARRAY(),
    1
FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM educations WHERE degree = 'MCA (Master of Computer Application)' AND institution = 'Government Arts & Science College');

INSERT INTO educations (degree, institution, period, score, highlights, display_order)
SELECT
    'B.Sc. Computer Science',
    'Gobi Arts and Science College',
    '2018–2021',
    '68.11%',
    JSON_ARRAY(),
    2
FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM educations WHERE degree = 'B.Sc. Computer Science' AND institution = 'Gobi Arts and Science College');

-- Certifications (2 items)
INSERT INTO certifications (title, issuer, date_label, credential_url, display_order)
SELECT
    'IIT-M Pravartak Certified Full Stack Development with AI Tools',
    'GUVI',
    'Mar–Jun 2025',
    '',
    1
FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM certifications WHERE title = 'IIT-M Pravartak Certified Full Stack Development with AI Tools' AND issuer = 'GUVI');

INSERT INTO certifications (title, issuer, date_label, credential_url, display_order)
SELECT
    'React JS, Advanced JavaScript, Database, HTML/CSS/Tailwind CSS, Node.js',
    'GUVI Full Stack Programme',
    'Jun 2025',
    '',
    2
FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM certifications WHERE title = 'React JS, Advanced JavaScript, Database, HTML/CSS/Tailwind CSS, Node.js' AND issuer = 'GUVI Full Stack Programme');
