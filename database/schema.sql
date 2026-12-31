-- MySQL 8 Schema for Vinothini R — 3D AI Portfolio (https://vinothini-3d-portfolio.vercel.app)
-- Charset: utf8mb4 / InnoDB (matches backend/app/models.py)

CREATE TABLE IF NOT EXISTS admin_users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    name VARCHAR(150) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_admin_users_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS profiles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    headline VARCHAR(255) NOT NULL,
    subheadline VARCHAR(500) NOT NULL,
    bio TEXT NOT NULL,
    location VARCHAR(150) NOT NULL,
    email VARCHAR(255) NOT NULL,
    github_url VARCHAR(500) NOT NULL,
    linkedin_url VARCHAR(500) NOT NULL,
    twitter_url VARCHAR(500) NOT NULL,
    resume_url VARCHAR(500) NOT NULL,
    availability_status VARCHAR(120) NOT NULL,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS projects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    slug VARCHAR(220) NOT NULL,
    summary VARCHAR(500) NOT NULL,
    description TEXT NOT NULL,
    category VARCHAR(80) NOT NULL,
    tech_stack JSON NOT NULL,
    highlights JSON NOT NULL,
    github_url VARCHAR(500) NOT NULL,
    live_url VARCHAR(500) NOT NULL,
    accent_color VARCHAR(32) NOT NULL DEFAULT '#22d3ee',
    featured TINYINT(1) NOT NULL DEFAULT 0,
    display_order INT NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_projects_slug (slug),
    KEY idx_projects_order (display_order, id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS skills (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(80) NOT NULL,
    proficiency INT NOT NULL,
    icon VARCHAR(80) NOT NULL,
    display_order INT NOT NULL DEFAULT 0,
    CONSTRAINT chk_skills_proficiency CHECK (proficiency BETWEEN 1 AND 100),
    KEY idx_skills_category_order (category, display_order, id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS experiences (
    id INT AUTO_INCREMENT PRIMARY KEY,
    role VARCHAR(180) NOT NULL,
    company VARCHAR(180) NOT NULL,
    period VARCHAR(80) NOT NULL,
    location VARCHAR(150) NOT NULL,
    description TEXT NOT NULL,
    highlights JSON NOT NULL,
    display_order INT NOT NULL DEFAULT 0,
    KEY idx_experiences_order (display_order, id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS educations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    degree VARCHAR(200) NOT NULL,
    institution VARCHAR(220) NOT NULL,
    period VARCHAR(80) NOT NULL,
    score VARCHAR(80) NOT NULL,
    highlights JSON NOT NULL,
    display_order INT NOT NULL DEFAULT 0,
    KEY idx_educations_order (display_order, id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS certifications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    issuer VARCHAR(180) NOT NULL,
    date_label VARCHAR(80) NOT NULL,
    credential_url VARCHAR(500) NOT NULL,
    display_order INT NOT NULL DEFAULT 0,
    KEY idx_certifications_order (display_order, id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS contact_messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    email VARCHAR(255) NOT NULL,
    subject VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    is_read TINYINT(1) NOT NULL DEFAULT 0,
    reply_subject VARCHAR(200) NULL,
    reply_body TEXT NULL,
    replied_at DATETIME NULL,
    reply_delivery VARCHAR(30) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY idx_contact_messages_created (created_at, id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS ai_chat_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    session_id VARCHAR(128) NOT NULL,
    user_message TEXT NOT NULL,
    assistant_reply TEXT NOT NULL,
    provider VARCHAR(64) NOT NULL,
    model VARCHAR(128) NOT NULL,
    demo_mode TINYINT(1) NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY idx_ai_chat_logs_session (session_id),
    KEY idx_ai_chat_logs_created (created_at, id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS ai_tool_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    tool_name VARCHAR(80) NOT NULL,
    input_preview TEXT NOT NULL,
    output_preview TEXT NOT NULL,
    provider VARCHAR(64) NOT NULL,
    model VARCHAR(128) NOT NULL,
    demo_mode TINYINT(1) NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY idx_ai_tool_logs_tool (tool_name),
    KEY idx_ai_tool_logs_created (created_at, id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS schema_migrations (
    version VARCHAR(100) PRIMARY KEY,
    applied_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
