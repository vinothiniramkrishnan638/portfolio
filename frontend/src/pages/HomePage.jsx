import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  ArrowUpRight,
  Award,
  Briefcase,
  CheckCircle2,
  Code2,
  Cpu,
  Database,
  FileSearch,
  Github,
  Globe,
  GraduationCap,
  Layers,
  Linkedin,
  Mail,
  MapPin,
  Rocket,
  Send,
  Sparkles,
  Star,
  Terminal,
  Wand2,
  WifiOff,
  Wrench,
} from 'lucide-react';
import HeroScene from '../components/HeroScene.jsx';
import ProjectModal from '../components/ProjectModal.jsx';
import Footer from '../components/Footer.jsx';
import { getPortfolio, submitContact } from '../services/api.js';
import { FALLBACK_PORTFOLIO } from '../data/fallbackData.js';

const CATEGORY_ICONS = {
  Frontend: Layers,
  Backend: Terminal,
  Database,
  Tools: Wrench,
  Deployment: Globe,
  'Tools & Deployment': Wrench,
  AI: Sparkles,
  DevOps: Cpu,
};

function Toast({ toast, onDismiss }) {
  if (!toast) return null;
  return (
    <div
      className={`toast-banner toast-banner--${toast.type}`}
      role="status"
      aria-live="polite"
      onClick={onDismiss}
    >
      <CheckCircle2
        size={18}
        color={toast.type === 'error' ? '#f43f5e' : '#10b981'}
      />
      <span>{toast.message}</span>
    </div>
  );
}

export default function HomePage({ onProfileLoaded }) {
  const [portfolio, setPortfolio] = useState(FALLBACK_PORTFOLIO);
  // 'loading' | 'live' | 'waking' | 'offline'
  const [apiState, setApiState] = useState('loading');
  const [activeCategory, setActiveCategory] = useState('All');
  const [selectedProject, setSelectedProject] = useState(null);
  const [skillsVisible, setSkillsVisible] = useState(false);
  const skillsSectionRef = useRef(null);

  // Contact form state
  const [form, setForm] = useState({ name: '', email: '', subject: '', message: '' });
  const [formErrors, setFormErrors] = useState({});
  const [submitting, setSubmitting] = useState(false);
  const [toast, setToast] = useState(null);

  const showToast = (type, message) => {
    setToast({ type, message });
    window.setTimeout(() => {
      setToast((curr) => (curr?.message === message ? null : curr));
    }, 4500);
  };

  useEffect(() => {
    let active = true;
    let retryTimer = null;

    const loadPortfolio = (attempt = 0) => {
      getPortfolio()
        .then((data) => {
          if (!active || !data) return;
          const merged = {
            profile: data.profile || FALLBACK_PORTFOLIO.profile,
            projects: Array.isArray(data.projects) ? data.projects : FALLBACK_PORTFOLIO.projects,
            skills: Array.isArray(data.skills) ? data.skills : FALLBACK_PORTFOLIO.skills,
            experience: Array.isArray(data.experience)
              ? data.experience
              : FALLBACK_PORTFOLIO.experience,
            education: Array.isArray(data.education)
              ? data.education
              : FALLBACK_PORTFOLIO.education,
            certifications: Array.isArray(data.certifications)
              ? data.certifications
              : FALLBACK_PORTFOLIO.certifications,
          };
          setPortfolio(merged);
          setApiState('live');
          onProfileLoaded?.(merged.profile);
        })
        .catch(() => {
          if (!active) return;
          onProfileLoaded?.(FALLBACK_PORTFOLIO.profile);
          if (attempt === 0) {
            setApiState('waking');
            retryTimer = window.setTimeout(() => {
              if (active) loadPortfolio(1);
            }, 12000);
          } else {
            setApiState('offline');
          }
        });
    };

    loadPortfolio(0);
    return () => {
      active = false;
      if (retryTimer) window.clearTimeout(retryTimer);
    };
  }, [onProfileLoaded]);

  // Animate skill bars when scrolled into view
  useEffect(() => {
    const node = skillsSectionRef.current;
    if (!node || typeof IntersectionObserver === 'undefined') {
      setSkillsVisible(true);
      return undefined;
    }
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => entry.isIntersecting)) {
          setSkillsVisible(true);
          observer.disconnect();
        }
      },
      { threshold: 0.18 }
    );
    observer.observe(node);
    return () => observer.disconnect();
  }, []);

  const profile = portfolio.profile || FALLBACK_PORTFOLIO.profile;
  const projects = portfolio.projects || [];
  const skills = portfolio.skills || [];
  const experience = portfolio.experience || [];
  const education = portfolio.education || [];
  const certifications = portfolio.certifications || [];

  const categories = useMemo(() => {
    const unique = Array.from(new Set(projects.map((p) => p.category).filter(Boolean)));
    return ['All', ...unique];
  }, [projects]);

  const filteredProjects = useMemo(() => {
    if (activeCategory === 'All') return projects;
    return projects.filter((p) => p.category === activeCategory);
  }, [projects, activeCategory]);

  const groupedSkills = useMemo(() => {
    return skills.reduce((acc, skill) => {
      const cat = skill.category || 'Core';
      if (!acc[cat]) acc[cat] = [];
      acc[cat].push(skill);
      return acc;
    }, {});
  }, [skills]);

  const validateContact = () => {
    const errors = {};
    if (!form.name.trim() || form.name.trim().length < 2) {
      errors.name = 'Please enter your name.';
    }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email.trim())) {
      errors.email = 'Please enter a valid email address.';
    }
    if (!form.subject.trim() || form.subject.trim().length < 3) {
      errors.subject = 'Please add a short subject.';
    }
    if (!form.message.trim() || form.message.trim().length < 10) {
      errors.message = 'Message should be at least 10 characters.';
    }
    return errors;
  };

  const handleContactSubmit = async (event) => {
    event.preventDefault();
    const errors = validateContact();
    setFormErrors(errors);
    if (Object.keys(errors).length > 0) return;

    setSubmitting(true);
    try {
      await submitContact({
        name: form.name.trim(),
        email: form.email.trim(),
        subject: form.subject.trim(),
        message: form.message.trim(),
      });
      setForm({ name: '', email: '', subject: '', message: '' });
      showToast('success', 'Message received! Thanks for reaching out.');
    } catch (err) {
      showToast(
        'error',
        err?.message || 'Unable to send message right now. Please try emailing directly.'
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <>
      <HeroScene />
      <div className="cyber-grid-overlay" aria-hidden="true" />
      <Toast toast={toast} onDismiss={() => setToast(null)} />

      {apiState === 'waking' ? (
        <div className="offline-banner section-container" role="status" aria-live="polite">
          <div className="offline-banner__inner offline-banner__inner--waking">
            <span className="offline-banner__pulse" aria-hidden="true" />
            <span>Waking live API…</span>
          </div>
        </div>
      ) : apiState === 'offline' ? (
        <div className="offline-banner section-container" role="status" aria-live="polite">
          <div className="offline-banner__inner">
            <WifiOff size={14} aria-hidden="true" />
            <span>Previewing snapshot data — live API is waking up or unreachable.</span>
          </div>
        </div>
      ) : null}

      {/* HERO SECTION */}
      <section className="hero-section" id="top">
        <div className="section-container">
          <div className="hero-grid">
            <div className="hero-content">
              <div className="hero-status">
                <span className="hero-status__dot" />
                <span>{profile.availability_status || 'Open to Full-Stack Developer Roles'}</span>
              </div>

              <h1 className="hero-title">
                Hi, I&apos;m <span className="gradient-text">{profile.full_name}</span>
              </h1>

              <p className="hero-headline">{profile.headline || 'Full Stack Developer'}</p>

              <p className="hero-description">
                {profile.subheadline || 'React JS · Python FastAPI · MySQL'} — building multi-role
                cloud web apps, indexed FastAPI backends, and interactive 3D experiences.
              </p>

              <div className="hero-ctas">
                <a href="#projects" className="btn-primary">
                  <Rocket size={17} />
                  Explore Projects
                </a>
                <Link to="/ai-lab" className="btn-secondary">
                  <Sparkles size={17} color="#22d3ee" />
                  Launch AI Lab
                </Link>
                <a href="#contact" className="btn-secondary">
                  <Mail size={16} />
                  Contact
                </a>
              </div>

              <div className="hero-meta-row">
                <span className="hero-meta-item">
                  <MapPin size={15} color="#22d3ee" />
                  {profile.location}
                </span>
                <span className="hero-meta-item">
                  <Globe size={15} color="#8b5cf6" />
                  vinothini-3d-portfolio.vercel.app
                </span>
                <span className="hero-meta-item">
                  <Layers size={15} color="#10b981" />
                  {projects.length} Shipped Projects
                </span>
              </div>
            </div>

            <aside className="hero-floating-card" aria-label="Developer System Snapshot">
              <div className="hero-terminal-bar">
                <span className="hero-terminal-dot" style={{ background: '#f43f5e' }} />
                <span className="hero-terminal-dot" style={{ background: '#f59e0b' }} />
                <span className="hero-terminal-dot" style={{ background: '#10b981' }} />
                <span className="hero-terminal-title">vinothini-3d-portfolio.vercel.app</span>
              </div>
              <pre className="hero-terminal-code">
                <code>
                  {`{\n  `}
                  <span className="hero-terminal-key">&quot;developer&quot;</span>: <span className="hero-terminal-str">&quot;{profile.full_name}&quot;</span>,{`\n  `}
                  <span className="hero-terminal-key">&quot;role&quot;</span>: <span className="hero-terminal-str">&quot;{profile.headline}&quot;</span>,{`\n  `}
                  <span className="hero-terminal-key">&quot;stack&quot;</span>: [<span className="hero-terminal-accent">&quot;React JS&quot;</span>, <span className="hero-terminal-accent">&quot;FastAPI&quot;</span>, <span className="hero-terminal-accent">&quot;MySQL&quot;</span>],{`\n  `}
                  <span className="hero-terminal-key">&quot;cloud&quot;</span>: [<span className="hero-terminal-str">&quot;Vercel&quot;</span>, <span className="hero-terminal-str">&quot;Render&quot;</span>, <span className="hero-terminal-str">&quot;TiDB Cloud&quot;</span>],{`\n  `}
                  <span className="hero-terminal-key">&quot;projects&quot;</span>: {projects.length},{`\n  `}
                  <span className="hero-terminal-key">&quot;skills&quot;</span>: {skills.length},{`\n  `}
                  <span className="hero-terminal-key">&quot;certifications&quot;</span>: {certifications.length}
                  {`\n}`}
                </code>
              </pre>
            </aside>
          </div>
        </div>

        <a href="#about" className="scroll-indicator" aria-label="Scroll to About section">
          <div className="scroll-indicator__mouse">
            <span className="scroll-indicator__wheel" />
          </div>
          <span>Scroll</span>
        </a>
      </section>

      {/* ABOUT & STATS */}
      <section className="portfolio-section" id="about">
        <div className="section-container">
          <div className="section-header">
            <span className="section-eyebrow">
              <Terminal size={14} />
              01 · Profile Overview
            </span>
            <h2 className="section-title">
              Shipping <span className="gradient-text">end-to-end full-stack</span> systems
            </h2>
          </div>

          <div className="about-grid">
            <div className="glass-card about-card">
              <p className="about-bio">{profile.bio}</p>
              <div className="about-tags">
                <span className="badge">React JS (Vite) + Router</span>
                <span className="badge badge-violet">Python FastAPI + Pydantic v2</span>
                <span className="badge badge-emerald">MySQL + SQLAlchemy 2.0</span>
                <span className="badge">JWT Auth &amp; RBAC</span>
                <span className="badge badge-amber">Vercel · Render · Aiven</span>
              </div>
            </div>

            <div className="stats-grid">
              <div className="glass-card stat-card">
                <span className="stat-card__icon">
                  <Rocket size={18} />
                </span>
                <span className="stat-card__value gradient-text">{projects.length}</span>
                <span className="stat-card__label">Portfolio Projects</span>
              </div>
              <div className="glass-card stat-card">
                <span className="stat-card__icon">
                  <Layers size={18} />
                </span>
                <span className="stat-card__value gradient-text">{skills.length}</span>
                <span className="stat-card__label">Core Technical Skills</span>
              </div>
              <div className="glass-card stat-card">
                <span className="stat-card__icon">
                  <GraduationCap size={18} />
                </span>
                <span className="stat-card__value gradient-text">{education.length}</span>
                <span className="stat-card__label">CS Degrees (MCA + B.Sc.)</span>
              </div>
              <div className="glass-card stat-card">
                <span className="stat-card__icon">
                  <Award size={18} />
                </span>
                <span className="stat-card__value gradient-text">{certifications.length}</span>
                <span className="stat-card__label">Certifications Earned</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* PROJECTS */}
      <section className="portfolio-section" id="projects">
        <div className="section-container">
          <div className="section-header">
            <span className="section-eyebrow">
              <Code2 size={14} />
              02 · Selected Works
            </span>
            <h2 className="section-title">
              Featured <span className="gradient-text">Projects</span>
            </h2>
            <p className="section-subtitle">
              Production full-stack builds, FastAPI performance tuning, React architecture, and interactive AI experiences. Select any card to inspect highlights and links.
            </p>
          </div>

          <div className="filter-bar" role="tablist" aria-label="Filter projects by category">
            {categories.map((category) => (
              <button
                key={category}
                type="button"
                role="tab"
                aria-selected={activeCategory === category}
                className={`filter-pill${
                  activeCategory === category ? ' filter-pill--active' : ''
                }`}
                onClick={() => setActiveCategory(category)}
              >
                {category}
              </button>
            ))}
          </div>

          <div className="projects-grid">
            {filteredProjects.map((project) => {
              const accent = project.accent_color || '#22d3ee';
              const stack = Array.isArray(project.tech_stack) ? project.tech_stack : [];
              return (
                <button
                  key={project.id ?? project.slug}
                  type="button"
                  className="glass-card project-card"
                  onClick={() => setSelectedProject(project)}
                >
                  <div
                    className="project-card__accent"
                    style={{ background: `linear-gradient(90deg, ${accent}, #8b5cf6)` }}
                  />
                  <div className="project-card__body">
                    <div className="project-card__top">
                      <span className="badge">{project.category || 'Project'}</span>
                      {project.featured ? (
                        <span className="badge badge-violet">
                          <Star size={11} />
                          Featured
                        </span>
                      ) : null}
                    </div>
                    <h3 className="project-card__title">{project.title}</h3>
                    <p className="project-card__summary">{project.summary}</p>
                    <div className="project-card__stack">
                      {stack.slice(0, 4).map((tech, idx) => (
                        <span key={idx} className="project-card__tech">
                          {tech}
                        </span>
                      ))}
                      {stack.length > 4 ? (
                        <span className="project-card__tech">+{stack.length - 4}</span>
                      ) : null}
                    </div>
                    <div className="project-card__footer">
                      <span>Inspect Details</span>
                      <ArrowUpRight size={16} />
                    </div>
                  </div>
                </button>
              );
            })}
          </div>
        </div>
      </section>

      {/* SKILLS MATRIX */}
      <section className="portfolio-section" id="skills" ref={skillsSectionRef}>
        <div className="section-container">
          <div className="section-header">
            <span className="section-eyebrow">
              <Cpu size={14} />
              03 · Technical Depth
            </span>
            <h2 className="section-title">
              Skills <span className="gradient-text">Matrix</span>
            </h2>
            <p className="section-subtitle">
              Practical strength across React JS, Python FastAPI, relational MySQL modeling, API tooling, and cloud deployment platforms.
            </p>
          </div>

          <div className="skills-grid">
            {Object.entries(groupedSkills).map(([category, list]) => {
              const IconComp = CATEGORY_ICONS[category] || Layers;
              return (
                <div key={category} className="glass-card skill-group">
                  <div className="skill-group__header">
                    <h3 className="skill-group__title">
                      <IconComp size={18} color="#22d3ee" />
                      {category}
                    </h3>
                    <span className="badge">{list.length} skills</span>
                  </div>
                  <div className="skill-list">
                    {list.map((skill) => {
                      const pct = Math.min(Math.max(Number(skill.proficiency) || 0, 1), 100);
                      return (
                        <div key={skill.id ?? skill.name}>
                          <div className="skill-row__meta">
                            <span className="skill-row__name">{skill.name}</span>
                            <span className="skill-row__pct">{pct}%</span>
                          </div>
                          <div
                            className="skill-bar"
                            role="progressbar"
                            aria-valuenow={pct}
                            aria-valuemin={0}
                            aria-valuemax={100}
                            aria-label={skill.name}
                          >
                            <div
                              className="skill-bar__fill"
                              style={{ width: skillsVisible ? `${pct}%` : '0%' }}
                            />
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* EXPERIENCE TIMELINE */}
      <section className="portfolio-section" id="experience">
        <div className="section-container">
          <div className="section-header">
            <span className="section-eyebrow">
              <Briefcase size={14} />
              04 · Career &amp; Growth
            </span>
            <h2 className="section-title">
              Experience <span className="gradient-text">Timeline</span>
            </h2>
          </div>

          <div className="timeline">
            {experience.map((item) => {
              const highlights = Array.isArray(item.highlights) ? item.highlights : [];
              return (
                <article
                  key={item.id ?? `${item.company}-${item.period}`}
                  className="glass-card timeline-item"
                >
                  <div className="timeline-item__top">
                    <div>
                      <h3 className="timeline-item__role">{item.role}</h3>
                      <div className="timeline-item__company">{item.company}</div>
                    </div>
                    <div className="timeline-item__meta">
                      <span className="badge">{item.period}</span>
                      {item.location ? (
                        <span className="badge badge-violet">{item.location}</span>
                      ) : null}
                    </div>
                  </div>
                  <p className="timeline-item__desc">{item.description}</p>
                  {highlights.length > 0 ? (
                    <ul className="timeline-item__highlights">
                      {highlights.map((hl, idx) => (
                        <li key={idx}>
                          <CheckCircle2 size={15} />
                          <span>{hl}</span>
                        </li>
                      ))}
                    </ul>
                  ) : null}
                </article>
              );
            })}
          </div>
        </div>
      </section>

      {/* EDUCATION & CERTIFICATIONS */}
      <section className="portfolio-section" id="education">
        <div className="section-container">
          <div className="section-header">
            <span className="section-eyebrow">
              <GraduationCap size={14} />
              05 · Academic &amp; Credentials
            </span>
            <h2 className="section-title">
              Education &amp; <span className="gradient-text">Certifications</span>
            </h2>
            <p className="section-subtitle">
              Computer Science foundations paired with IIT-M Pravartak certified full-stack engineering and AI tools training.
            </p>
          </div>

          <div className="credentials-grid">
            <div className="credentials-column">
              <h3 className="credentials-column__heading">
                <GraduationCap size={20} color="#22d3ee" />
                Education
              </h3>
              {education.map((edu) => {
                const highlights = Array.isArray(edu.highlights) ? edu.highlights : [];
                return (
                  <article
                    key={edu.id ?? `${edu.degree}-${edu.period}`}
                    className="glass-card credential-card"
                  >
                    <span className="credential-card__icon" aria-hidden="true">
                      <GraduationCap size={21} />
                    </span>
                    <div className="credential-card__body">
                      <h4 className="credential-card__title">{edu.degree}</h4>
                      <div className="credential-card__issuer">{edu.institution}</div>
                      <div className="credential-card__meta">
                        {edu.period ? <span className="badge">{edu.period}</span> : null}
                        {edu.score ? (
                          <span className="badge badge-emerald">Score: {edu.score}</span>
                        ) : null}
                      </div>
                      {highlights.length > 0 ? (
                        <ul className="timeline-item__highlights" style={{ marginTop: '0.45rem' }}>
                          {highlights.map((hl, idx) => (
                            <li key={idx}>
                              <CheckCircle2 size={14} />
                              <span>{hl}</span>
                            </li>
                          ))}
                        </ul>
                      ) : null}
                    </div>
                  </article>
                );
              })}
            </div>

            <div className="credentials-column">
              <h3 className="credentials-column__heading">
                <Award size={20} color="#a78bfa" />
                Certifications
              </h3>
              {certifications.map((cert) => (
                <article
                  key={cert.id ?? `${cert.title}-${cert.date_label}`}
                  className="glass-card credential-card"
                >
                  <span
                    className="credential-card__icon credential-card__icon--cert"
                    aria-hidden="true"
                  >
                    <Award size={21} />
                  </span>
                  <div className="credential-card__body">
                    <h4 className="credential-card__title">{cert.title}</h4>
                    <div className="credential-card__issuer">{cert.issuer}</div>
                    <div className="credential-card__meta">
                      {cert.date_label ? (
                        <span className="badge badge-violet">{cert.date_label}</span>
                      ) : null}
                    </div>
                    {cert.credential_url ? (
                      <a
                        href={cert.credential_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="credential-card__link"
                      >
                        Verify Credential <ArrowUpRight size={14} />
                      </a>
                    ) : null}
                  </div>
                </article>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* AI TOOLS LAB SPOTLIGHT */}
      <section className="portfolio-section" id="ai-tools">
        <div className="section-container">
          <div className="ailab-spotlight">
            <div className="ailab-spotlight__head">
              <div>
                <span className="section-eyebrow">
                  <Sparkles size={14} />
                  06 · Interactive AI Workbench
                </span>
                <h2 className="section-title" style={{ marginBottom: '0.5rem' }}>
                  Try the <span className="gradient-text">AI Tools Lab</span>
                </h2>
                <p className="section-subtitle" style={{ maxWidth: '580px' }}>
                  Powered by a pluggable FastAPI AI backend supporting Gemini, OpenAI, Groq, Ollama, and an instant deterministic demo fallback.
                </p>
              </div>
              <Link to="/ai-lab" className="btn-primary">
                Open Full Lab
                <ArrowRight size={17} />
              </Link>
            </div>

            <div className="ailab-cards">
              <Link to="/ai-lab?tool=code-explain" className="ailab-tool-card">
                <span className="ailab-tool-card__icon">
                  <Code2 size={22} />
                </span>
                <h3 className="ailab-tool-card__title">Code Explainer</h3>
                <p className="ailab-tool-card__desc">
                  Paste any Python, React, JS, SQL, or FastAPI snippet to get step-by-step explanations, complexity, and optimization tips.
                </p>
                <span className="ailab-tool-card__cta">
                  Launch Tool <ArrowUpRight size={15} />
                </span>
              </Link>

              <Link to="/ai-lab?tool=resume-match" className="ailab-tool-card">
                <span className="ailab-tool-card__icon">
                  <FileSearch size={22} />
                </span>
                <h3 className="ailab-tool-card__title">Resume / JD Matcher</h3>
                <p className="ailab-tool-card__desc">
                  Compare a resume against a target job description with an animated fit gauge, skill gap chips, and tailored bullet points.
                </p>
                <span className="ailab-tool-card__cta">
                  Launch Tool <ArrowUpRight size={15} />
                </span>
              </Link>

              <Link to="/ai-lab?tool=prompt-enhance" className="ailab-tool-card">
                <span className="ailab-tool-card__icon">
                  <Wand2 size={22} />
                </span>
                <h3 className="ailab-tool-card__title">Prompt Enhancer</h3>
                <p className="ailab-tool-card__desc">
                  Transform rough ideas into structured, production-grade prompts complete with system instructions and variations.
                </p>
                <span className="ailab-tool-card__cta">
                  Launch Tool <ArrowUpRight size={15} />
                </span>
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* CONTACT */}
      <section className="portfolio-section" id="contact">
        <div className="section-container">
          <div className="section-header">
            <span className="section-eyebrow">
              <Mail size={14} />
              07 · Get In Touch
            </span>
            <h2 className="section-title">
              Let&apos;s build something <span className="gradient-text">impactful</span>
            </h2>
            <p className="section-subtitle">
              Hiring for a Full Stack Developer role or collaborating on a React + FastAPI + MySQL build? Send a message directly to my inbox.
            </p>
          </div>

          <div className="contact-grid">
            <div className="glass-card contact-info">
              <div className="contact-info__list">
                <div className="contact-info__item">
                  <span className="contact-info__icon">
                    <Mail size={18} />
                  </span>
                  <div>
                    <div className="contact-info__label">Email</div>
                    <a href={`mailto:${profile.email}`} className="contact-info__value">
                      {profile.email}
                    </a>
                  </div>
                </div>

                <div className="contact-info__item">
                  <span className="contact-info__icon">
                    <MapPin size={18} />
                  </span>
                  <div>
                    <div className="contact-info__label">Location</div>
                    <div className="contact-info__value">{profile.location}</div>
                  </div>
                </div>

                <div className="contact-info__item">
                  <span className="contact-info__icon">
                    <Globe size={18} />
                  </span>
                  <div>
                    <div className="contact-info__label">Website</div>
                    <a
                      href="https://vinothini-3d-portfolio.vercel.app"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="contact-info__value"
                    >
                      vinothini-3d-portfolio.vercel.app
                    </a>
                  </div>
                </div>

                {profile.github_url ? (
                  <div className="contact-info__item">
                    <span className="contact-info__icon">
                      <Github size={18} />
                    </span>
                    <div>
                      <div className="contact-info__label">GitHub</div>
                      <a
                        href={profile.github_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="contact-info__value"
                      >
                        {profile.github_url.replace(/^https?:\/\//, '')}
                      </a>
                    </div>
                  </div>
                ) : null}

                {profile.linkedin_url ? (
                  <div className="contact-info__item">
                    <span className="contact-info__icon">
                      <Linkedin size={18} />
                    </span>
                    <div>
                      <div className="contact-info__label">LinkedIn</div>
                      <a
                        href={profile.linkedin_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="contact-info__value"
                      >
                        {profile.linkedin_url.replace(/^https?:\/\//, '')}
                      </a>
                    </div>
                  </div>
                ) : null}
              </div>

              <div className="badge badge-emerald" style={{ width: 'fit-content' }}>
                {profile.availability_status || 'Open to Full-Stack Developer Roles'}
              </div>
            </div>

            <div className="glass-card contact-form-card">
              <form className="contact-form" onSubmit={handleContactSubmit} noValidate>
                <div className="form-row-2">
                  <div className="form-group">
                    <label htmlFor="contact-name" className="form-label">
                      Your Name
                    </label>
                    <input
                      id="contact-name"
                      type="text"
                      className="input-field"
                      placeholder="Recruiter / Hiring Manager"
                      value={form.name}
                      onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
                    />
                    {formErrors.name ? <span className="form-error">{formErrors.name}</span> : null}
                  </div>

                  <div className="form-group">
                    <label htmlFor="contact-email" className="form-label">
                      Email Address
                    </label>
                    <input
                      id="contact-email"
                      type="email"
                      className="input-field"
                      placeholder="you@company.com"
                      value={form.email}
                      onChange={(e) => setForm((f) => ({ ...f, email: e.target.value }))}
                    />
                    {formErrors.email ? (
                      <span className="form-error">{formErrors.email}</span>
                    ) : null}
                  </div>
                </div>

                <div className="form-group">
                  <label htmlFor="contact-subject" className="form-label">
                    Subject
                  </label>
                  <input
                    id="contact-subject"
                    type="text"
                    className="input-field"
                    placeholder="Full Stack Developer Opportunity"
                    value={form.subject}
                    onChange={(e) => setForm((f) => ({ ...f, subject: e.target.value }))}
                  />
                  {formErrors.subject ? (
                    <span className="form-error">{formErrors.subject}</span>
                  ) : null}
                </div>

                <div className="form-group">
                  <label htmlFor="contact-message" className="form-label">
                    Message
                  </label>
                  <textarea
                    id="contact-message"
                    className="input-field"
                    rows={5}
                    placeholder="Share details about the role, team, or project..."
                    value={form.message}
                    onChange={(e) => setForm((f) => ({ ...f, message: e.target.value }))}
                  />
                  {formErrors.message ? (
                    <span className="form-error">{formErrors.message}</span>
                  ) : null}
                </div>

                <button type="submit" className="btn-primary" disabled={submitting}>
                  <Send size={16} />
                  {submitting ? 'Sending...' : 'Send Message'}
                </button>
              </form>
            </div>
          </div>
        </div>
      </section>

      <Footer profile={profile} />
      <ProjectModal project={selectedProject} onClose={() => setSelectedProject(null)} />
    </>
  );
}
