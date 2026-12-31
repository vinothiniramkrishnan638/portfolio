-- MySQL 8 Idempotent Seed Data for Vinothini R (https://vinothini-3d-portfolio.vercel.app)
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
    'Full Stack Developer building multi-module web applications with React JS (Vite), Python FastAPI, MySQL, SQLAlchemy 2.0, and Pydantic v2. Shipped a live three-role delivery platform featuring separate JWT authentication, role-based access control, and cloud deployment on Vercel, Render, and Aiven. Experienced optimizing high-traffic APIs via pagination, MySQL indexing, separate list/detail endpoints, and skeleton loading, and independently turning written specifications into debugged, tested modules.',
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
    'Engineered an end-to-end full-stack platform across eight modules unifying customer ordering, admin management, and delivery fulfillment. Features three separate JWT authentication contexts (Customer, Admin, Delivery Partner) and live deployment across Vercel, Render, and Aiven.',
    'Full-Stack',
    JSON_ARRAY('React (Vite)', 'Tailwind CSS', 'Python FastAPI', 'MySQL', 'JWT', 'Vercel', 'Render', 'Aiven'),
    JSON_ARRAY(
        'Engineered an end-to-end full-stack platform across eight modules unifying customer ordering, admin management, and delivery fulfillment, including catalog, cart, checkout, address CRUD, and a multi-step order tracking timeline.',
        'Implemented three independent role-based authentication systems (Customer, Admin, Delivery Partner) with separate JWT contexts, dedicated dashboards, and a delivery-partner portal syncing status updates back to the customer tracker.',
        'Deployed the application live end-to-end with the frontend on Vercel, backend on Render, and MySQL database on Aiven.'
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
    'Optimized a high-traffic order list backend with bounded pagination, indexed MySQL queries for filtering and sorting, slim list-view payloads separated from detail endpoints, and frontend skeleton loading states.',
    'Backend',
    JSON_ARRAY('Python FastAPI', 'MySQL', 'SQLAlchemy', 'Pagination', 'Indexing'),
    JSON_ARRAY(
        'Optimized a high-traffic order list backend with bounded pagination and indexed MySQL queries for efficient filtering and sorting as order data grew.',
        'Trimmed list payloads with slim list-view responses, separated list and detail endpoints, and added frontend skeleton loading states to keep response times low and responsive.'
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
    'Built a shared dashboard layout with nested, protected, and dynamic routes powered by URL search parameters across users, reports, and settings pages, complete with Admin/Staff RBAC, lazy loading, error handling, and unsaved-changes protection.',
    'Frontend',
    JSON_ARRAY('React JS', 'React Router', 'RBAC', 'Lazy Loading'),
    JSON_ARRAY(
        'Built a shared dashboard layout with nested, protected, and dynamic routes plus URL search parameters across users, reports, and settings pages.',
        'Added role-based access control (Admin, Staff), lazy-loaded routes, route-level error handling, a 404 catch-all, and unsaved-changes protection.'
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
    'Developed centralized cart state using Redux Toolkit (configureStore, createSlice, useSelector, useDispatch) with full item quantity controls and a live responsive summary of items, subtotal, and total price.',
    'Frontend',
    JSON_ARRAY('React JS', 'Redux Toolkit', 'CSS'),
    JSON_ARRAY(
        'Developed centralized cart state (configureStore, createSlice, useSelector, useDispatch) supporting add, increment/decrement quantity, remove, and clear actions with a live responsive summary of items, subtotal, and total price.'
    ),
    '',
    '',
    '#f59e0b',
    0,
    4
),
(
    '3D AI Developer Portfolio',
    'vinothini-3d-ai-portfolio',
    'Interactive scroll-driven 3D developer portfolio with multi-provider AI tools lab and JWT-protected admin dashboard.',
    'Full-stack personal developer portfolio built with React (Vite), Three.js / React Three Fiber, Python FastAPI, MySQL, and Docker. Deployed live with a grounded AI portfolio chatbot, AI Tools Lab, and a single-owner JWT Admin CMS.',
    'AI & Full-Stack',
    JSON_ARRAY('React (Vite)', 'Three.js', 'React Three Fiber', 'Python FastAPI', 'MySQL', 'JWT', 'Docker'),
    JSON_ARRAY(
        'Scroll-driven 3D journey with obsidian glassmorphism and WebGL fallback',
        'Pluggable multi-provider AI layer (Gemini, OpenAI, Groq, Ollama, grounded demo fallback)',
        'AI portfolio chatbot and AI Tools Lab (Code Explainer, Resume/JD Matcher, Prompt Enhancer)',
        'Single-owner JWT Admin Dashboard with AI content helper and reply composer'
    ),
    'https://github.com/vinothiniramkrishnan638/portfolio',
    'https://vinothini-3d-portfolio.vercel.app',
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
SELECT 'Pydantic v2', 'Backend', 88, 'check-circle', 10 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'Pydantic v2' AND category = 'Backend');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'JWT Auth & RBAC', 'Backend', 90, 'shield', 11 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'JWT Auth & RBAC' AND category = 'Backend');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'Node.js & Express', 'Backend', 72, 'cpu', 12 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'Node.js & Express' AND category = 'Backend');

INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'MySQL', 'Database', 90, 'database', 13 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'MySQL' AND category = 'Database');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'SQLAlchemy 2.0 (DeclarativeBase)', 'Database', 88, 'table', 14 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'SQLAlchemy 2.0 (DeclarativeBase)' AND category = 'Database');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'MongoDB', 'Database', 70, 'hard-drive', 15 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'MongoDB' AND category = 'Database');

INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'VS Code & Git / GitHub', 'Tools & Deployment', 88, 'git-merge', 16 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'VS Code & Git / GitHub' AND category = 'Tools & Deployment');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'Postman / Thunder Client / MongoDB Compass', 'Tools & Deployment', 86, 'send', 17 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'Postman / Thunder Client / MongoDB Compass' AND category = 'Tools & Deployment');
INSERT INTO skills (name, category, proficiency, icon, display_order)
SELECT 'Vercel / Render / Netlify / Aiven', 'Tools & Deployment', 88, 'cloud', 18 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM skills WHERE name = 'Vercel / Render / Netlify / Aiven' AND category = 'Tools & Deployment');

-- Experience (2 items)
INSERT INTO experiences (role, company, period, location, description, highlights, display_order)
SELECT
    'Full Stack Developer Intern',
    'Stackly',
    'Jan 2026 – Oct 2026',
    'India',
    'Developed full-stack modules across React JS, Python FastAPI, and MySQL from requirements through implementation, deployment, and verification.',
    JSON_ARRAY(
        'Developed full-stack modules (React JS, Python FastAPI, MySQL) from requirements through implementation and testing.',
        'Completed and deployed a multi-role farm delivery platform across eight development modules.',
        'Resolved defects and independently verified each module against written specifications.'
    ),
    1
FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM experiences WHERE role = 'Full Stack Developer Intern' AND company = 'Stackly');

INSERT INTO experiences (role, company, period, location, description, highlights, display_order)
SELECT
    'BI Developer',
    'Sentient Scripts Pvt. Ltd.',
    'Aug 2024 – Oct 2024',
    'India',
    'Supported reporting and data analysis initiatives.',
    JSON_ARRAY('Supported reporting and data analysis initiatives.'),
    2
FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM experiences WHERE role = 'BI Developer' AND company = 'Sentient Scripts Pvt. Ltd.');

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
