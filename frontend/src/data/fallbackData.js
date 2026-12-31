// Verified offline/static fallback portfolio for Vinothini R
export const FALLBACK_PORTFOLIO = {
  profile: {
    full_name: 'Vinothini R',
    headline: 'Full Stack Developer',
    subheadline: 'React JS · Python FastAPI · MySQL',
    bio: 'Full Stack Developer building multi-module web applications with React JS (Vite), Python FastAPI, MySQL, SQLAlchemy 2.0, and Pydantic v2. Shipped a live three-role delivery platform featuring separate JWT authentication, role-based access control, and cloud deployment on Vercel, Render, and Aiven. Experienced optimizing high-traffic APIs via pagination, MySQL indexing, separate list/detail endpoints, and skeleton loading, and independently turning written specifications into debugged, tested modules.',
    location: 'Erode, Tamil Nadu',
    email: 'vinothiniramkrishnan638@gmail.com',
    github_url: 'https://github.com/vinothiniramkrishnan638',
    linkedin_url: 'https://www.linkedin.com/in/vinothini-ramakrishnan-111b8b333',
    twitter_url: '',
    resume_url: '#contact',
    availability_status: 'Open to Full-Stack Developer Roles',
  },
  projects: [
    {
      id: 1,
      title: 'Village Fresh — Farm Products Delivery Platform',
      slug: 'village-fresh-farm-products-delivery-platform',
      summary:
        'Live 3-role farm products delivery platform with independent Customer, Admin, and Delivery Partner JWT authentication and RBAC dashboards.',
      description:
        'End-to-end multi-module full-stack delivery platform covering shopping, cart, checkout, address management, multi-step order tracking, admin catalog operations, and delivery partner fulfillment—deployed live across Vercel, Render, and Aiven MySQL.',
      category: 'Full-Stack',
      tech_stack: ['React (Vite)', 'Tailwind CSS', 'Python FastAPI', 'MySQL', 'JWT', 'Vercel', 'Render', 'Aiven'],
      highlights: [
        'Engineered an end-to-end full-stack platform across eight modules unifying customer ordering, admin management, and delivery fulfillment, including catalog, cart, checkout, address CRUD, and a multi-step order tracking timeline.',
        'Implemented three independent role-based authentication systems (Customer, Admin, Delivery Partner) with separate JWT contexts, dedicated dashboards, and a delivery-partner portal syncing status updates back to the customer tracker.',
        'Deployed the application live end-to-end with the frontend on Vercel, backend on Render, and MySQL database on Aiven.',
      ],
      github_url: 'https://github.com/vinothiniramkrishnan638/Farm-products-delivery-platform',
      live_url: 'https://farm-products-delivery-platform.vercel.app',
      accent_color: '#10b981',
      featured: true,
      display_order: 1,
    },
    {
      id: 2,
      title: 'BIXOO — Order List Performance Optimization',
      slug: 'bixoo-order-list-performance-optimization',
      summary:
        'High-traffic order listing optimization combining bounded pagination, indexed MySQL queries, slim API payloads, and skeleton loading.',
      description:
        'Targeted backend and frontend performance optimization for growing order datasets. Replaced heavy unpaged payloads with indexed MySQL queries, strict list/detail endpoint separation, and responsive skeleton loading states.',
      category: 'Backend',
      tech_stack: ['Python FastAPI', 'MySQL', 'SQLAlchemy', 'Pagination', 'Indexing'],
      highlights: [
        'Optimized a high-traffic order list backend with bounded pagination and indexed MySQL queries for efficient filtering and sorting as order data grew.',
        'Trimmed list payloads with slim list-view responses, separated list and detail endpoints, and added frontend skeleton loading states to keep response times low and responsive.',
      ],
      github_url: '',
      live_url: '',
      accent_color: '#22d3ee',
      featured: true,
      display_order: 2,
    },
    {
      id: 3,
      title: 'Admin Operations Portal',
      slug: 'admin-operations-portal',
      summary:
        'Role-based React operations dashboard with nested protected routes, lazy loading, route error boundaries, and unsaved-changes guards.',
      description:
        'Structured multi-section operations portal spanning users, reports, and settings on a shared layout with URL search params, Admin/Staff RBAC controls, code-split routes, and graceful error handling.',
      category: 'Frontend',
      tech_stack: ['React JS', 'React Router', 'RBAC', 'Lazy Loading'],
      highlights: [
        'Built a shared dashboard layout with nested, protected, and dynamic routes plus URL search parameters across users, reports, and settings pages.',
        'Added role-based access control (Admin, Staff), lazy-loaded routes, route-level error handling, a 404 catch-all, and unsaved-changes protection.',
      ],
      github_url: '',
      live_url: '',
      accent_color: '#8b5cf6',
      featured: true,
      display_order: 3,
    },
    {
      id: 4,
      title: 'Shopping Cart Management (Redux Toolkit)',
      slug: 'shopping-cart-management-redux-toolkit',
      summary:
        'Centralized e-commerce cart state management built with Redux Toolkit slices, hooks, and live responsive order totals.',
      description:
        'Clean React state architecture using Redux Toolkit configureStore and createSlice to handle cart mutations reliably with real-time item counts, subtotals, and total pricing.',
      category: 'Frontend',
      tech_stack: ['React JS', 'Redux Toolkit', 'CSS'],
      highlights: [
        'Developed centralized cart state (configureStore, createSlice, useSelector, useDispatch) supporting add, increment/decrement quantity, remove, and clear actions with a live responsive summary of items, subtotal, and total price.',
      ],
      github_url: '',
      live_url: '',
      accent_color: '#f59e0b',
      featured: false,
      display_order: 4,
    },
    {
      id: 5,
      title: '3D AI Developer Portfolio',
      slug: 'vinothini-3d-ai-portfolio',
      summary:
        'Scroll-driven 3D portfolio featuring multi-provider AI chat, interactive AI Tools Lab, and a single-owner JWT Admin Studio.',
      description:
        'Full-stack obsidian glassmorphism portfolio combining React Three Fiber visuals, graceful WebGL fallback, FastAPI + MySQL persistence, pluggable AI providers (Gemini, OpenAI, Groq, Ollama, grounded demo fallback), and a secured admin CMS.',
      category: 'AI & Full-Stack',
      tech_stack: ['React (Vite)', 'Three.js', 'React Three Fiber', 'Python FastAPI', 'MySQL', 'JWT', 'Docker'],
      highlights: [
        'Scroll-driven 3D journey with obsidian glassmorphism and WebGL fallback',
        'Pluggable multi-provider AI layer (Gemini, OpenAI, Groq, Ollama, grounded demo fallback)',
        'AI portfolio chatbot and AI Tools Lab (Code Explainer, Resume/JD Matcher, Prompt Enhancer)',
        'Single-owner JWT Admin Dashboard with AI content helper and reply composer',
      ],
      github_url: 'https://github.com/vinothiniramkrishnan638/portfolio',
      live_url: 'https://vinothini-3d-portfolio.vercel.app',
      accent_color: '#22d3ee',
      featured: true,
      display_order: 5,
    },
  ],
  skills: [
    // Frontend (6)
    { id: 1, name: 'React JS (Vite)', category: 'Frontend', proficiency: 92, icon: 'layers', display_order: 1 },
    { id: 2, name: 'React Hooks & Router', category: 'Frontend', proficiency: 90, icon: 'code', display_order: 2 },
    { id: 3, name: 'Redux Toolkit', category: 'Frontend', proficiency: 84, icon: 'box', display_order: 3 },
    { id: 4, name: 'Tailwind CSS', category: 'Frontend', proficiency: 88, icon: 'palette', display_order: 4 },
    { id: 5, name: 'HTML5 & CSS3', category: 'Frontend', proficiency: 92, icon: 'layers', display_order: 5 },
    { id: 6, name: 'JavaScript (ES6+)', category: 'Frontend', proficiency: 88, icon: 'code', display_order: 6 },
    // Backend (6)
    { id: 7, name: 'Python', category: 'Backend', proficiency: 90, icon: 'terminal', display_order: 7 },
    { id: 8, name: 'FastAPI', category: 'Backend', proficiency: 92, icon: 'server', display_order: 8 },
    { id: 9, name: 'REST API & CRUD', category: 'Backend', proficiency: 92, icon: 'server', display_order: 9 },
    { id: 10, name: 'Pydantic v2', category: 'Backend', proficiency: 88, icon: 'code', display_order: 10 },
    { id: 11, name: 'JWT Auth & RBAC', category: 'Backend', proficiency: 90, icon: 'shield', display_order: 11 },
    { id: 12, name: 'Node.js & Express', category: 'Backend', proficiency: 72, icon: 'server', display_order: 12 },
    // Database (3)
    { id: 13, name: 'MySQL', category: 'Database', proficiency: 90, icon: 'database', display_order: 13 },
    { id: 14, name: 'SQLAlchemy 2.0 (DeclarativeBase)', category: 'Database', proficiency: 88, icon: 'database', display_order: 14 },
    { id: 15, name: 'MongoDB', category: 'Database', proficiency: 70, icon: 'database', display_order: 15 },
    // Tools & Deployment (3)
    { id: 16, name: 'VS Code & Git / GitHub', category: 'Tools & Deployment', proficiency: 88, icon: 'git', display_order: 16 },
    { id: 17, name: 'Postman / Thunder Client / MongoDB Compass', category: 'Tools & Deployment', proficiency: 86, icon: 'zap', display_order: 17 },
    { id: 18, name: 'Vercel / Render / Netlify / Aiven', category: 'Tools & Deployment', proficiency: 88, icon: 'globe', display_order: 18 },
  ],
  experience: [
    {
      id: 1,
      role: 'Full Stack Developer Intern',
      company: 'Stackly',
      period: 'Jan 2026 – Oct 2026',
      location: 'India',
      description:
        'Developed full-stack modules across React JS, Python FastAPI, and MySQL from requirements through implementation, deployment, and verification.',
      highlights: [
        'Developed full-stack modules (React JS, Python FastAPI, MySQL) from requirements through implementation and testing.',
        'Completed and deployed a multi-role farm delivery platform across eight development modules.',
        'Resolved defects and independently verified each module against written specifications.',
      ],
      display_order: 1,
    },
    {
      id: 2,
      role: 'BI Developer',
      company: 'Sentient Scripts Pvt. Ltd.',
      period: 'Aug 2024 – Oct 2024',
      location: 'India',
      description: 'Supported reporting and data analysis initiatives.',
      highlights: ['Supported reporting and data analysis initiatives.'],
      display_order: 2,
    },
  ],
  education: [
    {
      id: 1,
      degree: 'MCA (Master of Computer Application)',
      institution: 'Government Arts & Science College',
      period: '2021–2023',
      score: '80.10%',
      highlights: [],
      display_order: 1,
    },
    {
      id: 2,
      degree: 'B.Sc. Computer Science',
      institution: 'Gobi Arts and Science College',
      period: '2018–2021',
      score: '68.11%',
      highlights: [],
      display_order: 2,
    },
  ],
  certifications: [
    {
      id: 1,
      title: 'IIT-M Pravartak Certified Full Stack Development with AI Tools',
      issuer: 'GUVI',
      date_label: 'Mar–Jun 2025',
      credential_url: '',
      display_order: 1,
    },
    {
      id: 2,
      title: 'React JS, Advanced JavaScript, Database, HTML/CSS/Tailwind CSS, Node.js',
      issuer: 'GUVI Full Stack Programme',
      date_label: 'Jun 2025',
      credential_url: '',
      display_order: 2,
    },
  ],
};

export const STARTER_PROMPTS = [
  'Tell me about Village Fresh platform',
  'Tell me about the Stackly internship',
  'How did Vinothini optimize BIXOO orders?',
  'Summarize education & certifications',
];
