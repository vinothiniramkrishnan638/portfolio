import React, { useState, useEffect, useCallback, useRef } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  Sparkles,
  Code2,
  FileText,
  Wand2,
  Copy,
  Check,
  AlertCircle,
  Loader2,
  RefreshCw,
  Trash2,
  Clock,
  Cpu,
  Zap,
  Info,
  Layers,
  CheckCircle2,
  AlertTriangle,
} from 'lucide-react';
import {
  getAIStatus,
  explainCode,
  matchResume,
  enhancePrompt,
} from '../services/api.js';
import '../styles/ai-lab.css';

const HISTORY_STORAGE_KEY = 'ai_lab_recent_history_v1';
const MAX_HISTORY_ITEMS = 12;
const MAX_CODE_CHARS = 20000;

const TOOL_PARAM_MAP = {
  code: 'code',
  'code-explain': 'code',
  resume: 'resume',
  'resume-match': 'resume',
  prompt: 'prompt',
  'prompt-enhance': 'prompt',
};

function resolveToolParam(value) {
  if (!value) return 'code';
  return TOOL_PARAM_MAP[String(value).trim().toLowerCase()] || 'code';
}

const TABS = [
  {
    id: 'code',
    label: 'Code Explainer',
    desc: 'Breakdown, complexity & refactoring tips',
    icon: Code2,
  },
  {
    id: 'resume',
    label: 'Resume / JD Matcher',
    desc: 'Score overlap, gaps & tailored bullets',
    icon: FileText,
  },
  {
    id: 'prompt',
    label: 'Prompt Enhancer',
    desc: 'Structured system prompts & variations',
    icon: Wand2,
  },
];

const CODE_LANGUAGES = [
  { value: 'auto', label: 'Auto Detect' },
  { value: 'python', label: 'Python' },
  { value: 'javascript', label: 'JavaScript' },
  { value: 'typescript', label: 'TypeScript' },
  { value: 'sql', label: 'SQL' },
  { value: 'java', label: 'Java' },
  { value: 'cpp', label: 'C++' },
];

const CODE_SAMPLES = [
  {
    label: 'FastAPI Paginated Orders',
    language: 'python',
    code: `from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

router = APIRouter(prefix="/api/orders", tags=["Orders"])

@router.get("")
def list_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str | None = None,
    db: Session = Depends(get_db),
):
    stmt = select(Order.id, Order.customer_name, Order.status, Order.total_amount, Order.created_at)
    if status:
        stmt = stmt.where(Order.status == status)
    stmt = stmt.order_by(Order.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    rows = db.execute(stmt).mappings().all()
    return {"page": page, "page_size": page_size, "items": rows}`,
  },
  {
    label: 'React Debounce Hook',
    language: 'javascript',
    code: `import { useEffect, useState } from 'react';

export function useDebouncedValue(value, delayMs = 300) {
  const [debounced, setDebounced] = useState(value);

  useEffect(() => {
    const id = setTimeout(() => setDebounced(value), delayMs);
    return () => clearTimeout(id);
  }, [value, delayMs]);

  return debounced;
}`,
  },
  {
    label: 'MySQL Indexed Order Query',
    language: 'sql',
    code: `CREATE INDEX idx_orders_status_created
  ON orders (status, created_at DESC);

SELECT
  o.id,
  o.customer_name,
  o.status,
  o.total_amount,
  o.created_at
FROM orders AS o
WHERE o.status = 'delivered'
ORDER BY o.created_at DESC
LIMIT 20 OFFSET 0;`,
  },
];

const SAMPLE_RESUME = `Vinothini R — Full Stack Developer
Location: Erode, Tamil Nadu | Email: vinothiniramkrishnan638@gmail.com | Portfolio: https://vinothini-3d-portfolio.vercel.app
Summary: Full Stack Developer building multi-module web applications with React JS (Vite), Python FastAPI, MySQL, SQLAlchemy 2.0, and Pydantic v2. Shipped a live three-role delivery platform featuring separate JWT authentication, role-based access control, and cloud deployment on Vercel, Render, and Aiven. Experienced optimizing high-traffic APIs via pagination, MySQL indexing, separate list/detail endpoints, and skeleton loading, and independently turning written specifications into debugged, tested modules.

Skills: React JS (Vite), React Hooks & Router, Redux Toolkit, Tailwind CSS, HTML5 & CSS3, JavaScript (ES6+), Python, FastAPI, REST API & CRUD, Pydantic v2, JWT Auth & RBAC, Node.js & Express, MySQL, SQLAlchemy 2.0 (DeclarativeBase), MongoDB, VS Code & Git / GitHub, Postman / Thunder Client / MongoDB Compass, Vercel / Render / Netlify / Aiven

Experience:
- Full Stack Developer Intern, Stackly (Jan 2026 – Oct 2026) — India
  * Developed full-stack modules (React JS, Python FastAPI, MySQL) from requirements through implementation and testing.
  * Completed and deployed a multi-role farm delivery platform across eight development modules.
  * Resolved defects and independently verified each module against written specifications.
- BI Developer, Sentient Scripts Pvt. Ltd. (Aug 2024 – Oct 2024) — India
  * Supported reporting and data analysis initiatives.

Projects:
- Village Fresh — Farm Products Delivery Platform: Engineered an end-to-end platform across eight modules with three independent JWT auth systems (Customer, Admin, Delivery Partner), RBAC dashboards, catalog/cart/checkout/address CRUD, and order tracking deployed live on Vercel, Render, and Aiven.
- BIXOO — Order List Performance Optimization: Optimized a high-traffic order list backend with bounded pagination, indexed MySQL queries, slim list-view payloads, separate list/detail endpoints, and frontend skeleton loading states.
- Admin Operations Portal: Built a shared dashboard layout with nested, protected, and dynamic React Router routes, Admin/Staff RBAC, lazy loading, route-level error handling, 404 catch-all, and unsaved-changes protection.
- Shopping Cart Management (Redux Toolkit): Developed centralized cart state (configureStore, createSlice, useSelector, useDispatch) with add/quantity/remove/clear actions and live summary totals.

Education & Certifications:
- MCA, Government Arts & Science College (2021–2023) — 80.10%
- B.Sc. Computer Science, Gobi Arts and Science College (2018–2021) — 68.11%
- IIT-M Pravartak Certified Full Stack Development with AI Tools, GUVI (Mar–Jun 2025)`;

const SAMPLE_JD = `Full Stack Developer (React + FastAPI + MySQL)
We are hiring a Full Stack Developer to build, optimize, and maintain responsive multi-role web applications.

Requirements:
- Strong hands-on skills in React JS (Vite), React Router, Hooks, and Redux Toolkit
- Solid backend development experience with Python, FastAPI, SQLAlchemy 2.0, and Pydantic v2
- Experience designing MySQL schemas, indexes, and paginated REST API endpoints
- Practical knowledge of JWT authentication, RBAC, and cloud deployment (Vercel, Render, Aiven)
- Familiarity with Docker, automated testing (pytest), and CI/CD pipelines (GitHub Actions)
- Clear communication and ability to translate specifications into shipped modules independently`;

const PROMPT_SAMPLES = [
  'Design bounded cursor/offset pagination and MySQL indexing for a FastAPI orders API.',
  'Plan nested protected React Router routes with Admin and Staff RBAC guards.',
  'Review a 3-role JWT auth design (Customer, Admin, Delivery Partner) for security gaps.',
];

const TARGET_USES = [
  { value: 'coding', label: 'Coding' },
  { value: 'architecture', label: 'Architecture' },
  { value: 'writing', label: 'Writing' },
  { value: 'research', label: 'Research' },
  { value: 'agent', label: 'AI Agent' },
];

const TONES = [
  { value: 'technical', label: 'Technical' },
  { value: 'concise', label: 'Concise' },
  { value: 'creative', label: 'Creative' },
  { value: 'executive', label: 'Executive' },
];

function loadHistory() {
  try {
    const raw = window.sessionStorage.getItem(HISTORY_STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function saveHistory(items) {
  try {
    window.sessionStorage.setItem(HISTORY_STORAGE_KEY, JSON.stringify(items));
  } catch {
    // Ignore sessionStorage quota or privacy mode errors
  }
}

function formatTime(iso) {
  try {
    const date = new Date(iso);
    if (Number.isNaN(date.getTime())) return '';
    return new Intl.DateTimeFormat(undefined, {
      hour: '2-digit',
      minute: '2-digit',
    }).format(date);
  } catch {
    return '';
  }
}

function toStringArray(value) {
  if (!Array.isArray(value)) return [];
  return value.map((item) => {
    if (typeof item === 'string') return item;
    if (item && typeof item === 'object') {
      return item.description || item.title || JSON.stringify(item);
    }
    return String(item);
  });
}

function getScoreColor(score) {
  if (score >= 75) return 'var(--accent-emerald)';
  if (score >= 50) return 'var(--accent-amber)';
  return 'var(--accent-rose)';
}

function CopyButton({ text, label = 'Copy', copiedKey, id, onCopy }) {
  const isCopied = copiedKey === id;
  return (
    <button
      type="button"
      className={`ai-copy-btn ${isCopied ? 'is-copied' : ''}`}
      onClick={() => onCopy(text, id)}
      aria-label={`${label} to clipboard`}
    >
      {isCopied ? <Check size={13} /> : <Copy size={13} />}
      <span>{isCopied ? 'Copied' : label}</span>
    </button>
  );
}

function MatchScoreGauge({ score }) {
  const clamped = Math.max(0, Math.min(100, Number(score) || 0));
  const [animatedScore, setAnimatedScore] = useState(0);

  useEffect(() => {
    const frame = window.requestAnimationFrame(() => {
      setAnimatedScore(clamped);
    });
    return () => window.cancelAnimationFrame(frame);
  }, [clamped]);

  const radius = 56;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (animatedScore / 100) * circumference;
  const strokeColor = getScoreColor(clamped);

  return (
    <div className="ai-gauge-wrap" role="img" aria-label={`Match score ${clamped} out of 100`}>
      <svg className="ai-gauge-svg" viewBox="0 0 138 138">
        <circle className="ai-gauge-track" cx="69" cy="69" r={radius} />
        <circle
          className="ai-gauge-progress"
          cx="69"
          cy="69"
          r={radius}
          stroke={strokeColor}
          strokeDasharray={circumference}
          strokeDashoffset={offset}
        />
      </svg>
      <div className="ai-gauge-center">
        <span className="ai-gauge-score">{clamped}</span>
        <span className="ai-gauge-caption">Match %</span>
      </div>
    </div>
  );
}

function ProviderBadgeRow({ provider, model, demoMode }) {
  const label = provider ? String(provider).toUpperCase() : 'AI';
  return (
    <div className="ai-status-meta">
      <span className="lab-pill lab-pill--cyan">{label}</span>
      {model ? <span className="ai-status-model">{model}</span> : null}
      <span className={`lab-pill ${demoMode ? 'lab-pill--amber' : 'lab-pill--emerald'}`}>
        {demoMode ? 'Demo Mode' : 'Live LLM'}
      </span>
    </div>
  );
}

export default function AILabPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [activeTab, setActiveTab] = useState(() => resolveToolParam(searchParams.get('tool')));

  useEffect(() => {
    const param = searchParams.get('tool');
    if (param) {
      setActiveTab(resolveToolParam(param));
    }
  }, [searchParams]);

  const selectTab = useCallback(
    (tabId) => {
      const resolved = resolveToolParam(tabId);
      setActiveTab(resolved);
      setSearchParams({ tool: resolved }, { replace: true });
    },
    [setSearchParams],
  );

  // Backend AI status
  const [aiStatus, setAiStatus] = useState(null);
  const [statusLoading, setStatusLoading] = useState(true);
  const [statusError, setStatusError] = useState('');

  // Clipboard state
  const [copiedKey, setCopiedKey] = useState('');
  const copyTimerRef = useRef(null);

  // Recent history
  const [history, setHistory] = useState(() => loadHistory());

  // Tool 1: Code Explainer state
  const [codeInput, setCodeInput] = useState(CODE_SAMPLES[0].code);
  const [codeLanguage, setCodeLanguage] = useState('auto');
  const [detailLevel, setDetailLevel] = useState('detailed');
  const [codeLoading, setCodeLoading] = useState(false);
  const [codeError, setCodeError] = useState('');
  const [codeResult, setCodeResult] = useState(null);

  // Tool 2: Resume / JD Matcher state
  const [resumeText, setResumeText] = useState('');
  const [jobDescription, setJobDescription] = useState('');
  const [resumeLoading, setResumeLoading] = useState(false);
  const [resumeError, setResumeError] = useState('');
  const [resumeResult, setResumeResult] = useState(null);

  // Tool 3: Idea / Prompt Enhancer state
  const [ideaText, setIdeaText] = useState('');
  const [targetUse, setTargetUse] = useState('coding');
  const [tone, setTone] = useState('technical');
  const [promptLoading, setPromptLoading] = useState(false);
  const [promptError, setPromptError] = useState('');
  const [promptResult, setPromptResult] = useState(null);

  const tabRefs = useRef({});

  const fetchStatus = useCallback(async () => {
    setStatusLoading(true);
    setStatusError('');
    try {
      const data = await getAIStatus();
      setAiStatus(data);
    } catch (err) {
      setStatusError(err?.message || 'AI backend is currently unreachable.');
      setAiStatus(null);
    } finally {
      setStatusLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchStatus();
    return () => {
      if (copyTimerRef.current) window.clearTimeout(copyTimerRef.current);
    };
  }, [fetchStatus]);

  const handleCopy = useCallback(async (text, key) => {
    const value = String(text ?? '');
    if (!value) return;
    try {
      if (navigator?.clipboard?.writeText) {
        await navigator.clipboard.writeText(value);
      } else {
        const el = document.createElement('textarea');
        el.value = value;
        el.style.position = 'fixed';
        el.style.opacity = '0';
        document.body.appendChild(el);
        el.select();
        document.execCommand('copy');
        document.body.removeChild(el);
      }
      setCopiedKey(key);
      if (copyTimerRef.current) window.clearTimeout(copyTimerRef.current);
      copyTimerRef.current = window.setTimeout(() => setCopiedKey(''), 1800);
    } catch {
      // Clipboard blocked silently
    }
  }, []);

  const pushHistory = useCallback((entry) => {
    setHistory((prev) => {
      const next = [
        {
          id: `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
          timestamp: new Date().toISOString(),
          ...entry,
        },
        ...prev,
      ].slice(0, MAX_HISTORY_ITEMS);
      saveHistory(next);
      return next;
    });
  }, []);

  const clearHistory = () => {
    setHistory([]);
    saveHistory([]);
  };

  const restoreHistory = (item) => {
    if (!item) return;
    selectTab(item.tool);
    if (item.tool === 'code') {
      setCodeInput(item.inputs?.code || '');
      setCodeLanguage(item.inputs?.language || 'auto');
      setDetailLevel(item.inputs?.detail_level || 'detailed');
      setCodeResult(item.result || null);
      setCodeError('');
    } else if (item.tool === 'resume') {
      setResumeText(item.inputs?.resume_text || '');
      setJobDescription(item.inputs?.job_description || '');
      setResumeResult(item.result || null);
      setResumeError('');
    } else if (item.tool === 'prompt') {
      setIdeaText(item.inputs?.idea || '');
      setTargetUse(item.inputs?.target_use || 'coding');
      setTone(item.inputs?.tone || 'technical');
      setPromptResult(item.result || null);
      setPromptError('');
    }
  };

  const handleTabKeyDown = (event, index) => {
    if (event.key !== 'ArrowRight' && event.key !== 'ArrowLeft' && event.key !== 'Home' && event.key !== 'End') {
      return;
    }
    event.preventDefault();
    let nextIndex = index;
    if (event.key === 'ArrowRight') nextIndex = (index + 1) % TABS.length;
    if (event.key === 'ArrowLeft') nextIndex = (index - 1 + TABS.length) % TABS.length;
    if (event.key === 'Home') nextIndex = 0;
    if (event.key === 'End') nextIndex = TABS.length - 1;
    const nextTab = TABS[nextIndex];
    selectTab(nextTab.id);
    tabRefs.current[nextTab.id]?.focus();
  };

  // Submit: Code Explainer
  const handleExplainSubmit = async (e) => {
    e.preventDefault();
    setCodeError('');
    const trimmed = codeInput.trim();
    if (!trimmed) {
      setCodeError('Please paste a code snippet or select one of the sample buttons.');
      return;
    }
    if (codeInput.length > MAX_CODE_CHARS) {
      setCodeError(`Code input exceeds the ${MAX_CODE_CHARS.toLocaleString()} character limit.`);
      return;
    }

    setCodeLoading(true);
    try {
      const payload = { code: codeInput, language: codeLanguage, detail_level: detailLevel };
      const data = await explainCode(payload);
      setCodeResult(data);
      pushHistory({
        tool: 'code',
        label: `Code (${codeLanguage})`,
        preview: trimmed.split('\n')[0].slice(0, 90),
        provider: data?.provider || 'demo',
        demo_mode: Boolean(data?.demo_mode),
        inputs: payload,
        result: data,
      });
    } catch (err) {
      setCodeError(err?.message || 'Failed to explain code. Please ensure the backend API is running.');
    } finally {
      setCodeLoading(false);
    }
  };

  // Submit: Resume Matcher
  const handleResumeSubmit = async (e) => {
    e.preventDefault();
    setResumeError('');
    if (!resumeText.trim() || !jobDescription.trim()) {
      setResumeError('Both Resume text and Job Description are required to compute a match.');
      return;
    }

    setResumeLoading(true);
    try {
      const payload = { resume_text: resumeText, job_description: jobDescription };
      const data = await matchResume(payload);
      setResumeResult(data);
      pushHistory({
        tool: 'resume',
        label: `Match ${data?.match_score ?? 0}%`,
        preview: jobDescription.trim().split('\n')[0].slice(0, 90),
        provider: data?.provider || 'demo',
        demo_mode: Boolean(data?.demo_mode),
        inputs: payload,
        result: data,
      });
    } catch (err) {
      setResumeError(err?.message || 'Failed to analyze resume match. Please try again.');
    } finally {
      setResumeLoading(false);
    }
  };

  // Submit: Prompt Enhancer
  const handlePromptSubmit = async (e) => {
    e.preventDefault();
    setPromptError('');
    const trimmed = ideaText.trim();
    if (!trimmed) {
      setPromptError('Enter a rough idea or draft prompt to enhance.');
      return;
    }

    setPromptLoading(true);
    try {
      const payload = { idea: ideaText, target_use: targetUse, tone };
      const data = await enhancePrompt(payload);
      setPromptResult(data);
      pushHistory({
        tool: 'prompt',
        label: `Prompt (${targetUse})`,
        preview: trimmed.slice(0, 90),
        provider: data?.provider || 'demo',
        demo_mode: Boolean(data?.demo_mode),
        inputs: payload,
        result: data,
      });
    } catch (err) {
      setPromptError(err?.message || 'Failed to enhance prompt. Please try again.');
    } finally {
      setPromptLoading(false);
    }
  };

  const isDemo = Boolean(aiStatus?.demo_mode);
  const dotClass = statusError
    ? 'is-error'
    : aiStatus
      ? isDemo
        ? 'is-demo'
        : 'is-live'
      : '';

  const toolLabelMap = {
    code: 'Code Explainer',
    resume: 'Resume Matcher',
    prompt: 'Prompt Enhancer',
  };

  return (
    <div className="ai-lab-page">
      <div className="ai-lab-ambient" aria-hidden="true" />
      <div className="section-container">
        {/* Hero */}
        <header className="ai-lab-hero">
          <div className="ai-lab-hero-top">
            <div className="ai-lab-hero-copy">
              <div className="ai-lab-eyebrow">
                <Sparkles size={14} />
                <span>Interactive AI Playground</span>
              </div>
              <h1 className="ai-lab-title">
                AI Engineering <span className="gradient-text">Lab</span>
              </h1>
              <p className="ai-lab-subtitle">
                Three practical developer utilities backed by a pluggable multi-provider AI API.
                Runs out of the box in smart deterministic demo mode — and upgrades seamlessly to
                Gemini, OpenAI, Groq, or local Ollama when configured.
              </p>
            </div>

            <aside className="glass-card ai-status-card" aria-live="polite">
              <div className="ai-status-header">
                <span className="ai-status-label">
                  <span className={`lab-status-dot ${dotClass}`} />
                  {statusLoading ? 'Checking AI Backend…' : statusError ? 'Backend Offline' : 'AI Backend Status'}
                </span>
                <button
                  type="button"
                  className="ai-status-refresh"
                  onClick={fetchStatus}
                  disabled={statusLoading}
                  title="Refresh AI provider status"
                  aria-label="Refresh AI provider status"
                >
                  <RefreshCw size={14} className={statusLoading ? 'ai-spin' : ''} />
                </button>
              </div>

              {statusError ? (
                <p className="ai-status-model" style={{ color: '#fda4af', margin: 0 }}>
                  {statusError}
                </p>
              ) : aiStatus ? (
                <>
                  <ProviderBadgeRow
                    provider={aiStatus.active_provider}
                    model={aiStatus.model}
                    demoMode={aiStatus.demo_mode}
                  />
                  {Array.isArray(aiStatus.configured_providers) && aiStatus.configured_providers.length > 0 ? (
                    <div className="ai-status-model">
                      Configured: {aiStatus.configured_providers.join(', ')}
                    </div>
                  ) : null}
                </>
              ) : (
                <div className="ai-status-model">Resolving active provider…</div>
              )}
            </aside>
          </div>

          {(isDemo || statusError) && (
            <div className="ai-demo-banner" role="note">
              <Info size={18} />
              <div>
                <strong>{isDemo ? 'Demo mode active.' : 'Live AI keys optional.'}</strong>{' '}
                All three tools still return rich structured outputs right now. To enable live LLM
                responses, add <code>GEMINI_API_KEY</code>, <code>OPENAI_API_KEY</code>,{' '}
                <code>GROQ_API_KEY</code>, or configure <code>OLLAMA_BASE_URL</code> in{' '}
                <code>backend/.env</code> and restart the API.
              </div>
            </div>
          )}
        </header>

        {/* Accessible Tabs */}
        <div className="ai-lab-tabs" role="tablist" aria-label="AI Lab Tools">
          {TABS.map((tab, index) => {
            const Icon = tab.icon;
            const active = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                ref={(el) => {
                  tabRefs.current[tab.id] = el;
                }}
                type="button"
                role="tab"
                id={`tab-${tab.id}`}
                aria-selected={active}
                aria-controls={`panel-${tab.id}`}
                tabIndex={active ? 0 : -1}
                className={`ai-lab-tab ${active ? 'is-active' : ''}`}
                onClick={() => selectTab(tab.id)}
                onKeyDown={(e) => handleTabKeyDown(e, index)}
              >
                <span className="ai-lab-tab-icon">
                  <Icon size={20} />
                </span>
                <span className="ai-lab-tab-text">
                  <span className="ai-lab-tab-title">{tab.label}</span>
                  <span className="ai-lab-tab-desc">{tab.desc}</span>
                </span>
              </button>
            );
          })}
        </div>

        {/* Panel 1: Code Explainer */}
        {activeTab === 'code' && (
          <section
            id="panel-code"
            role="tabpanel"
            aria-labelledby="tab-code"
            className="ai-lab-workspace"
          >
            <form className="glass-card ai-lab-panel" onSubmit={handleExplainSubmit} noValidate>
              <div className="ai-panel-header">
                <h2 className="ai-panel-title">
                  <Code2 size={18} />
                  Input Code
                </h2>
                <button
                  type="button"
                  className="ai-copy-btn"
                  onClick={() => {
                    setCodeInput('');
                    setCodeResult(null);
                    setCodeError('');
                  }}
                >
                  Clear
                </button>
              </div>

              <div className="ai-sample-row">
                <span className="ai-sample-label">Samples:</span>
                {CODE_SAMPLES.map((sample) => (
                  <button
                    key={sample.label}
                    type="button"
                    className="ai-chip-btn"
                    onClick={() => {
                      setCodeInput(sample.code);
                      setCodeLanguage(sample.language);
                      setCodeError('');
                    }}
                  >
                    {sample.label}
                  </button>
                ))}
              </div>

              <div className="ai-control-row">
                <label className="ai-field">
                  <span className="ai-field-label">Language</span>
                  <select
                    className="input-field"
                    value={codeLanguage}
                    onChange={(e) => setCodeLanguage(e.target.value)}
                  >
                    {CODE_LANGUAGES.map((lang) => (
                      <option key={lang.value} value={lang.value}>
                        {lang.label}
                      </option>
                    ))}
                  </select>
                </label>

                <div className="ai-field">
                  <span className="ai-field-label">Detail Level</span>
                  <div className="ai-toggle-group" role="group" aria-label="Explanation detail level">
                    {['concise', 'detailed'].map((lvl) => (
                      <button
                        key={lvl}
                        type="button"
                        aria-pressed={detailLevel === lvl}
                        className={`ai-toggle-btn ${detailLevel === lvl ? 'is-active' : ''}`}
                        onClick={() => setDetailLevel(lvl)}
                      >
                        {lvl === 'concise' ? 'Concise' : 'Detailed'}
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              <label className="ai-field">
                <span className="ai-field-label-row">
                  <span className="ai-field-label">Source Snippet</span>
                  <span
                    className={`ai-char-count ${codeInput.length > MAX_CODE_CHARS ? 'is-over' : ''}`}
                  >
                    {codeInput.length.toLocaleString()} / {MAX_CODE_CHARS.toLocaleString()}
                  </span>
                </span>
                <textarea
                  className="input-field ai-textarea ai-code-textarea"
                  value={codeInput}
                  onChange={(e) => setCodeInput(e.target.value)}
                  placeholder="Paste any Python, JS, TS, SQL, Java, or C++ code here..."
                  spellCheck={false}
                />
              </label>

              {codeError && (
                <div className="ai-error-box" role="alert">
                  <AlertCircle size={16} />
                  <span>{codeError}</span>
                </div>
              )}

              <div className="ai-action-row">
                <span className="ai-status-model">POST /api/ai/tools/code-explain</span>
                <button
                  type="submit"
                  className="btn-primary ai-submit-btn"
                  disabled={codeLoading}
                >
                  {codeLoading ? <Loader2 size={16} className="ai-spin" /> : <Sparkles size={16} />}
                  <span>{codeLoading ? 'Analyzing…' : 'Explain Code'}</span>
                </button>
              </div>
            </form>

            <div className="glass-card ai-lab-panel" aria-live="polite">
              <div className="ai-panel-header">
                <h2 className="ai-panel-title">
                  <Layers size={18} />
                  Explanation Output
                </h2>
                {codeResult && (
                  <ProviderBadgeRow
                    provider={codeResult.provider}
                    demoMode={codeResult.demo_mode}
                  />
                )}
              </div>

              {codeLoading ? (
                <div className="ai-loading-state">
                  <Loader2 size={28} className="ai-spin" style={{ color: 'var(--accent-cyan)' }} />
                  <span>Tracing control flow, complexity, and edge cases…</span>
                </div>
              ) : !codeResult ? (
                <div className="ai-empty-state">
                  <span className="ai-empty-icon">
                    <Code2 size={24} />
                  </span>
                  <h3>Ready to dissect your code</h3>
                  <p>
                    Click &ldquo;Explain Code&rdquo; to generate a concise summary, step-by-step
                    execution walkthrough, complexity estimate, and actionable improvements.
                  </p>
                </div>
              ) : (
                <div className="ai-result-stack">
                  <div className="ai-result-card">
                    <div className="ai-result-card-head">
                      <h3 className="ai-result-heading">Summary</h3>
                      <CopyButton
                        text={codeResult.summary}
                        id="code-summary"
                        copiedKey={copiedKey}
                        onCopy={handleCopy}
                      />
                    </div>
                    <p className="ai-result-body">{codeResult.summary}</p>
                  </div>

                  {codeResult.complexity && (
                    <div className="ai-result-card">
                      <div className="ai-result-card-head">
                        <h3 className="ai-result-heading">
                          <Cpu size={14} />
                          Complexity
                        </h3>
                        <span className="lab-pill lab-pill--violet">
                          {codeResult.complexity}
                        </span>
                      </div>
                    </div>
                  )}

                  {toStringArray(codeResult.breakdown).length > 0 && (
                    <div className="ai-result-card">
                      <h3 className="ai-result-heading">Step-by-Step Breakdown</h3>
                      <ol className="ai-step-list">
                        {toStringArray(codeResult.breakdown).map((step, i) => (
                          <li key={i} className="ai-step-item">
                            <span className="ai-step-num">{i + 1}</span>
                            <span>{step}</span>
                          </li>
                        ))}
                      </ol>
                    </div>
                  )}

                  {toStringArray(codeResult.improvements).length > 0 && (
                    <div className="ai-result-card">
                      <h3 className="ai-result-heading">Suggested Improvements</h3>
                      <div className="ai-improvement-grid">
                        {toStringArray(codeResult.improvements).map((tip, i) => (
                          <div key={i} className="ai-improvement-card">
                            <Zap size={16} />
                            <span>{tip}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          </section>
        )}

        {/* Panel 2: Resume / JD Matcher */}
        {activeTab === 'resume' && (
          <section
            id="panel-resume"
            role="tabpanel"
            aria-labelledby="tab-resume"
            className="ai-lab-workspace"
          >
            <form className="glass-card ai-lab-panel" onSubmit={handleResumeSubmit} noValidate>
              <div className="ai-panel-header">
                <h2 className="ai-panel-title">
                  <FileText size={18} />
                  Resume &amp; Job Description
                </h2>
                <div className="ai-action-group">
                  <button
                    type="button"
                    className="ai-chip-btn"
                    onClick={() => {
                      setResumeText(SAMPLE_RESUME);
                      setJobDescription(SAMPLE_JD);
                      setResumeError('');
                    }}
                  >
                    <Sparkles size={13} />
                    <span>Load Sample</span>
                  </button>
                  <button
                    type="button"
                    className="ai-copy-btn"
                    onClick={() => {
                      setResumeText('');
                      setJobDescription('');
                      setResumeResult(null);
                      setResumeError('');
                    }}
                  >
                    Clear
                  </button>
                </div>
              </div>

              <div className="ai-dual-inputs">
                <label className="ai-field">
                  <span className="ai-field-label">Your Resume / Skills</span>
                  <textarea
                    className="input-field ai-textarea"
                    value={resumeText}
                    onChange={(e) => setResumeText(e.target.value)}
                    placeholder="Paste your resume summary, skills, and recent achievements..."
                  />
                </label>

                <label className="ai-field">
                  <span className="ai-field-label">Target Job Description</span>
                  <textarea
                    className="input-field ai-textarea"
                    value={jobDescription}
                    onChange={(e) => setJobDescription(e.target.value)}
                    placeholder="Paste the job description requirements and responsibilities..."
                  />
                </label>
              </div>

              {resumeError && (
                <div className="ai-error-box" role="alert">
                  <AlertCircle size={16} />
                  <span>{resumeError}</span>
                </div>
              )}

              <div className="ai-action-row">
                <span className="ai-status-model">POST /api/ai/tools/resume-match</span>
                <button
                  type="submit"
                  className="btn-primary ai-submit-btn"
                  disabled={resumeLoading}
                >
                  {resumeLoading ? <Loader2 size={16} className="ai-spin" /> : <Sparkles size={16} />}
                  <span>{resumeLoading ? 'Scoring…' : 'Analyze Match'}</span>
                </button>
              </div>
            </form>

            <div className="glass-card ai-lab-panel" aria-live="polite">
              <div className="ai-panel-header">
                <h2 className="ai-panel-title">
                  <CheckCircle2 size={18} />
                  Match Report
                </h2>
                {resumeResult && (
                  <ProviderBadgeRow
                    provider={resumeResult.provider}
                    demoMode={resumeResult.demo_mode}
                  />
                )}
              </div>

              {resumeLoading ? (
                <div className="ai-loading-state">
                  <Loader2 size={28} className="ai-spin" style={{ color: 'var(--accent-cyan)' }} />
                  <span>Comparing skill overlap and crafting tailored bullets…</span>
                </div>
              ) : !resumeResult ? (
                <div className="ai-empty-state">
                  <span className="ai-empty-icon">
                    <FileText size={24} />
                  </span>
                  <h3>Measure your role fit</h3>
                  <p>
                    Use &ldquo;Load Sample&rdquo; or paste your own text to get a match score gauge,
                    matching vs. missing skill chips, and tailored resume bullet points.
                  </p>
                </div>
              ) : (
                <div className="ai-result-stack">
                  <div className="ai-result-card">
                    <div className="ai-gauge-layout">
                      <MatchScoreGauge score={resumeResult.match_score} />
                      <div className="ai-gauge-summary">
                        <h3 className="ai-result-heading">Fit Summary</h3>
                        <p className="ai-result-body">{resumeResult.summary}</p>
                      </div>
                    </div>
                  </div>

                  <div className="ai-result-card">
                    <h3 className="ai-result-heading">
                      <CheckCircle2 size={14} style={{ color: 'var(--accent-emerald)' }} />
                      Matching Skills ({toStringArray(resumeResult.matching_skills).length})
                    </h3>
                    {toStringArray(resumeResult.matching_skills).length > 0 ? (
                      <div className="ai-skill-chip-group">
                        {toStringArray(resumeResult.matching_skills).map((skill, i) => (
                          <span key={i} className="ai-skill-chip ai-skill-chip--match">
                            {skill}
                          </span>
                        ))}
                      </div>
                    ) : (
                      <p className="ai-history-empty">No direct keyword matches detected.</p>
                    )}
                  </div>

                  <div className="ai-result-card">
                    <h3 className="ai-result-heading">
                      <AlertTriangle size={14} style={{ color: 'var(--accent-amber)' }} />
                      Missing / Gap Skills ({toStringArray(resumeResult.missing_skills).length})
                    </h3>
                    {toStringArray(resumeResult.missing_skills).length > 0 ? (
                      <div className="ai-skill-chip-group">
                        {toStringArray(resumeResult.missing_skills).map((skill, i) => (
                          <span key={i} className="ai-skill-chip ai-skill-chip--missing">
                            {skill}
                          </span>
                        ))}
                      </div>
                    ) : (
                      <p className="ai-history-empty">Great coverage — no major gaps flagged.</p>
                    )}
                  </div>

                  {toStringArray(resumeResult.tailored_bullets).length > 0 && (
                    <div className="ai-result-card">
                      <div className="ai-result-card-head">
                        <h3 className="ai-result-heading">Tailored Bullet Points</h3>
                        <CopyButton
                          text={toStringArray(resumeResult.tailored_bullets)
                            .map((b) => `• ${b}`)
                            .join('\n')}
                          label="Copy All"
                          id="resume-bullets-all"
                          copiedKey={copiedKey}
                          onCopy={handleCopy}
                        />
                      </div>
                      <div className="ai-bullet-list">
                        {toStringArray(resumeResult.tailored_bullets).map((bullet, i) => (
                          <div key={i} className="ai-bullet-row">
                            <span>{bullet}</span>
                            <CopyButton
                              text={bullet}
                              id={`resume-bullet-${i}`}
                              copiedKey={copiedKey}
                              onCopy={handleCopy}
                            />
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          </section>
        )}

        {/* Panel 3: Idea / Prompt Enhancer */}
        {activeTab === 'prompt' && (
          <section
            id="panel-prompt"
            role="tabpanel"
            aria-labelledby="tab-prompt"
            className="ai-lab-workspace"
          >
            <form className="glass-card ai-lab-panel" onSubmit={handlePromptSubmit} noValidate>
              <div className="ai-panel-header">
                <h2 className="ai-panel-title">
                  <Wand2 size={18} />
                  Rough Idea or Draft
                </h2>
                <button
                  type="button"
                  className="ai-copy-btn"
                  onClick={() => {
                    setIdeaText('');
                    setPromptResult(null);
                    setPromptError('');
                  }}
                >
                  Clear
                </button>
              </div>

              <div className="ai-sample-row">
                <span className="ai-sample-label">Try:</span>
                {PROMPT_SAMPLES.map((sample, idx) => (
                  <button
                    key={idx}
                    type="button"
                    className="ai-chip-btn"
                    onClick={() => {
                      setIdeaText(sample);
                      setPromptError('');
                    }}
                  >
                    Idea #{idx + 1}
                  </button>
                ))}
              </div>

              <div className="ai-control-row">
                <label className="ai-field">
                  <span className="ai-field-label">Target Use</span>
                  <select
                    className="input-field"
                    value={targetUse}
                    onChange={(e) => setTargetUse(e.target.value)}
                  >
                    {TARGET_USES.map((opt) => (
                      <option key={opt.value} value={opt.value}>
                        {opt.label}
                      </option>
                    ))}
                  </select>
                </label>

                <label className="ai-field">
                  <span className="ai-field-label">Tone</span>
                  <select
                    className="input-field"
                    value={tone}
                    onChange={(e) => setTone(e.target.value)}
                  >
                    {TONES.map((opt) => (
                      <option key={opt.value} value={opt.value}>
                        {opt.label}
                      </option>
                    ))}
                  </select>
                </label>
              </div>

              <label className="ai-field">
                <span className="ai-field-label">Raw Idea / Prompt</span>
                <textarea
                  className="input-field ai-textarea"
                  style={{ minHeight: '220px' }}
                  value={ideaText}
                  onChange={(e) => setIdeaText(e.target.value)}
                  placeholder="Describe what you want an LLM or AI agent to accomplish..."
                />
              </label>

              {promptError && (
                <div className="ai-error-box" role="alert">
                  <AlertCircle size={16} />
                  <span>{promptError}</span>
                </div>
              )}

              <div className="ai-action-row">
                <span className="ai-status-model">POST /api/ai/tools/prompt-enhance</span>
                <button
                  type="submit"
                  className="btn-primary ai-submit-btn"
                  disabled={promptLoading}
                >
                  {promptLoading ? <Loader2 size={16} className="ai-spin" /> : <Wand2 size={16} />}
                  <span>{promptLoading ? 'Enhancing…' : 'Enhance Prompt'}</span>
                </button>
              </div>
            </form>

            <div className="glass-card ai-lab-panel" aria-live="polite">
              <div className="ai-panel-header">
                <h2 className="ai-panel-title">
                  <Sparkles size={18} />
                  Engineered Prompt
                </h2>
                {promptResult && (
                  <ProviderBadgeRow
                    provider={promptResult.provider}
                    demoMode={promptResult.demo_mode}
                  />
                )}
              </div>

              {promptLoading ? (
                <div className="ai-loading-state">
                  <Loader2 size={28} className="ai-spin" style={{ color: 'var(--accent-cyan)' }} />
                  <span>Structuring role, constraints, and output format…</span>
                </div>
              ) : !promptResult ? (
                <div className="ai-empty-state">
                  <span className="ai-empty-icon">
                    <Wand2 size={24} />
                  </span>
                  <h3>Upgrade rough prompts</h3>
                  <p>
                    Transform a one-line idea into a production-ready prompt with system
                    instructions, quality guardrails, and alternative variations.
                  </p>
                </div>
              ) : (
                <div className="ai-result-stack">
                  <div className="ai-result-card">
                    <div className="ai-result-card-head">
                      <h3 className="ai-result-heading">Enhanced Prompt</h3>
                      <CopyButton
                        text={promptResult.enhanced_prompt}
                        id="enhanced-prompt"
                        copiedKey={copiedKey}
                        onCopy={handleCopy}
                      />
                    </div>
                    <pre className="ai-mono-output">{promptResult.enhanced_prompt}</pre>
                  </div>

                  {promptResult.system_prompt && (
                    <div className="ai-result-card">
                      <div className="ai-result-card-head">
                        <h3 className="ai-result-heading">System Prompt</h3>
                        <CopyButton
                          text={promptResult.system_prompt}
                          id="system-prompt"
                          copiedKey={copiedKey}
                          onCopy={handleCopy}
                        />
                      </div>
                      <pre className="ai-mono-output">{promptResult.system_prompt}</pre>
                    </div>
                  )}

                  {toStringArray(promptResult.key_improvements).length > 0 && (
                    <div className="ai-result-card">
                      <h3 className="ai-result-heading">Key Improvements</h3>
                      <div className="ai-improvement-grid">
                        {toStringArray(promptResult.key_improvements).map((item, i) => (
                          <div key={i} className="ai-improvement-card">
                            <Zap size={16} />
                            <span>{item}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {toStringArray(promptResult.variations).length > 0 && (
                    <div className="ai-result-card">
                      <h3 className="ai-result-heading">Alternative Variations</h3>
                      <div className="ai-improvement-grid">
                        {toStringArray(promptResult.variations).map((variant, i) => (
                          <div key={i} className="ai-variation-card">
                            <div className="ai-result-card-head">
                              <span className="lab-pill lab-pill--violet">
                                Variation {i + 1}
                              </span>
                              <CopyButton
                                text={variant}
                                id={`variation-${i}`}
                                copiedKey={copiedKey}
                                onCopy={handleCopy}
                              />
                            </div>
                            <p className="ai-variation-text">{variant}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          </section>
        )}

        {/* Recent History (sessionStorage) */}
        <section className="glass-card ai-history-section" aria-label="Recent AI Lab runs">
          <div className="ai-history-head">
            <h2 className="ai-panel-title">
              <Clock size={18} />
              Recent Runs ({history.length})
            </h2>
            {history.length > 0 && (
              <button
                type="button"
                className="btn-secondary"
                style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem', padding: '0.42rem 0.85rem', fontSize: '0.82rem' }}
                onClick={clearHistory}
              >
                <Trash2 size={14} />
                <span>Clear History</span>
              </button>
            )}
          </div>

          {history.length === 0 ? (
            <p className="ai-history-empty">
              Your recent runs from this browser session appear here so you can jump back to
              previous explanations, match reports, and engineered prompts instantly.
            </p>
          ) : (
            <div className="ai-history-grid">
              {history.map((item) => (
                <button
                  key={item.id}
                  type="button"
                  className="ai-history-item"
                  onClick={() => restoreHistory(item)}
                >
                  <div className="ai-history-item-top">
                    <span className="lab-pill lab-pill--cyan">
                      {item.label || toolLabelMap[item.tool] || item.tool}
                    </span>
                    <span>{formatTime(item.timestamp)}</span>
                  </div>
                  <div className="ai-history-item-preview">{item.preview}</div>
                  <div className="ai-history-item-top">
                    <span>{String(item.provider || 'demo').toUpperCase()}</span>
                    <span>{item.demo_mode ? 'Demo' : 'Live'}</span>
                  </div>
                </button>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
