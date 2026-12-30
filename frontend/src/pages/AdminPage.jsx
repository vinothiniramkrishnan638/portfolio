import React, { useState, useEffect, useCallback, useMemo } from 'react';
import { Link } from 'react-router-dom';
import {
  ShieldCheck,
  LogOut,
  LogIn,
  RefreshCw,
  ExternalLink,
  User,
  Folder,
  Wrench,
  Briefcase,
  GraduationCap,
  Award,
  Mail,
  MailOpen,
  Activity,
  Plus,
  Pencil,
  Trash2,
  X,
  Star,
  Sparkles,
  Loader2,
  Search,
  Eye,
  EyeOff,
  AlertCircle,
  CheckCircle2,
  Info,
  MessageSquare,
  ChevronDown,
  ChevronUp,
  Layers,
  Send,
  Copy,
  Check,
  Reply,
} from 'lucide-react';
import {
  login,
  getMe,
  setToken,
  getToken,
  clearToken,
  getPortfolio,
  getAdminStats,
  updateProfile,
  createProject,
  updateProject,
  deleteProject,
  createSkill,
  updateSkill,
  deleteSkill,
  createExperience,
  updateExperience,
  deleteExperience,
  createEducation,
  updateEducation,
  deleteEducation,
  createCertification,
  updateCertification,
  deleteCertification,
  getMessages,
  markMessageRead,
  deleteMessage,
  replyToMessage,
  draftMessageReply,
  getAILogs,
  generateProjectWithAI,
} from '../services/api.js';
import '../styles/admin.css';

const ACCENT_SWATCHES = ['#22d3ee', '#8b5cf6', '#10b981', '#f59e0b', '#f43f5e', '#3b82f6'];
const SKILL_CATEGORIES = [
  'Frontend',
  'Backend',
  'Database',
  'Tools & Deployment',
  'Tools',
  'Deployment',
  'AI',
];

const EMPTY_PROFILE = {
  full_name: '',
  headline: '',
  subheadline: '',
  bio: '',
  location: '',
  email: '',
  github_url: '',
  linkedin_url: '',
  twitter_url: '',
  resume_url: '',
  availability_status: '',
};

const EMPTY_PROJECT_FORM = {
  title: '',
  summary: '',
  description: '',
  category: 'AI',
  tech_stack: '',
  highlights: '',
  github_url: '',
  live_url: '',
  accent_color: '#22d3ee',
  featured: false,
  display_order: 0,
};

const EMPTY_SKILL_FORM = {
  name: '',
  category: 'Frontend',
  proficiency: 80,
  icon: 'code',
  display_order: 0,
};

const EMPTY_EXP_FORM = {
  role: '',
  company: '',
  period: '',
  location: '',
  description: '',
  highlights: '',
  display_order: 0,
};

const EMPTY_EDU_FORM = {
  degree: '',
  institution: '',
  period: '',
  score: '',
  highlights: '',
  display_order: 0,
};

const EMPTY_CERT_FORM = {
  title: '',
  issuer: '',
  date_label: '',
  credential_url: '',
  display_order: 0,
};

function toArray(val) {
  return Array.isArray(val) ? val : [];
}

function splitLines(text) {
  return String(text || '')
    .split('\n')
    .map((line) => line.trim())
    .filter(Boolean);
}

function splitCommaList(text) {
  return String(text || '')
    .split(',')
    .map((item) => item.trim())
    .filter(Boolean);
}

function formatDateTime(iso) {
  if (!iso) return '—';
  try {
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return String(iso);
    return new Intl.DateTimeFormat(undefined, {
      year: 'numeric',
      month: 'short',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
    }).format(d);
  } catch {
    return String(iso);
  }
}

function getInitials(name) {
  const parts = String(name || 'Admin')
    .trim()
    .split(/\s+/)
    .filter(Boolean);
  if (parts.length === 0) return 'A';
  return parts
    .slice(0, 2)
    .map((p) => p[0].toUpperCase())
    .join('');
}

export default function AdminPage() {
  // Auth
  const [authState, setAuthState] = useState('checking'); // checking | unauthenticated | authenticated
  const [adminUser, setAdminUser] = useState(null);
  const [loginEmail, setLoginEmail] = useState('');
  const [loginPassword, setLoginPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [loginLoading, setLoginLoading] = useState(false);
  const [loginError, setLoginError] = useState('');

  // Navigation
  const [activeTab, setActiveTab] = useState('profile');
  const [dataLoading, setDataLoading] = useState(false);

  // Dashboard data
  const [stats, setStats] = useState({
    projects: 0,
    skills: 0,
    experience: 0,
    education: 0,
    certifications: 0,
    messages: 0,
    unread_messages: 0,
    ai_chats: 0,
    ai_tools: 0,
    smtp_configured: false,
  });
  const [profileForm, setProfileForm] = useState(EMPTY_PROFILE);
  const [profileSaving, setProfileSaving] = useState(false);
  const [projects, setProjects] = useState([]);
  const [skills, setSkills] = useState([]);
  const [experiences, setExperiences] = useState([]);
  const [educations, setEducations] = useState([]);
  const [certifications, setCertifications] = useState([]);
  const [messages, setMessages] = useState([]);
  const [aiLogs, setAiLogs] = useState({ chat_logs: [], tool_logs: [] });

  // Filters
  const [projectQuery, setProjectQuery] = useState('');
  const [skillCategoryFilter, setSkillCategoryFilter] = useState('All');
  const [messageFilter, setMessageFilter] = useState('all'); // all | unread | read
  const [expandedMessageId, setExpandedMessageId] = useState(null);
  const [logSubTab, setLogSubTab] = useState('chat'); // chat | tool
  const [logQuery, setLogQuery] = useState('');
  const [expandedLogIds, setExpandedLogIds] = useState({});

  // Modals
  const [projectModalOpen, setProjectModalOpen] = useState(false);
  const [editingProjectId, setEditingProjectId] = useState(null);
  const [projectForm, setProjectForm] = useState(EMPTY_PROJECT_FORM);
  const [projectSaving, setProjectSaving] = useState(false);
  const [aiNotes, setAiNotes] = useState('');
  const [aiTechHint, setAiTechHint] = useState('');
  const [aiGenLoading, setAiGenLoading] = useState(false);
  const [aiGenBadge, setAiGenBadge] = useState(null);

  const [skillModalOpen, setSkillModalOpen] = useState(false);
  const [editingSkillId, setEditingSkillId] = useState(null);
  const [skillForm, setSkillForm] = useState(EMPTY_SKILL_FORM);
  const [skillSaving, setSkillSaving] = useState(false);

  const [expModalOpen, setExpModalOpen] = useState(false);
  const [editingExpId, setEditingExpId] = useState(null);
  const [expForm, setExpForm] = useState(EMPTY_EXP_FORM);
  const [expSaving, setExpSaving] = useState(false);

  const [eduModalOpen, setEduModalOpen] = useState(false);
  const [editingEduId, setEditingEduId] = useState(null);
  const [eduForm, setEduForm] = useState(EMPTY_EDU_FORM);
  const [eduSaving, setEduSaving] = useState(false);

  const [certModalOpen, setCertModalOpen] = useState(false);
  const [editingCertId, setEditingCertId] = useState(null);
  const [certForm, setCertForm] = useState(EMPTY_CERT_FORM);
  const [certSaving, setCertSaving] = useState(false);

  // Reply Composer modal state
  const [replyTarget, setReplyTarget] = useState(null);
  const [replySubject, setReplySubject] = useState('');
  const [replyBody, setReplyBody] = useState('');
  const [replyTone, setReplyTone] = useState('professional');
  const [replyAiNotes, setReplyAiNotes] = useState('');
  const [replyAiLoading, setReplyAiLoading] = useState(false);
  const [replyAiBadge, setReplyAiBadge] = useState(null);
  const [replySending, setReplySending] = useState(false);
  const [copiedKey, setCopiedKey] = useState('');

  // Confirm delete dialog
  const [confirmTarget, setConfirmTarget] = useState(null); // { type, id, label }
  const [confirmLoading, setConfirmLoading] = useState(false);

  // Toasts
  const [toasts, setToasts] = useState([]);

  const addToast = useCallback((message, type = 'success') => {
    const id = `${Date.now()}-${Math.random().toString(36).slice(2, 6)}`;
    setToasts((prev) => [...prev, { id, message, type }]);
    window.setTimeout(() => {
      setToasts((prev) => prev.filter((t) => t.id !== id));
    }, 4200);
  }, []);

  const dismissToast = (id) => {
    setToasts((prev) => prev.filter((t) => t.id !== id));
  };

  const refreshStats = useCallback(async () => {
    try {
      const next = await getAdminStats();
      if (next) setStats(next);
    } catch {
      // Non-fatal background refresh
    }
  }, []);

  const loadAllData = useCallback(async (silent = false) => {
    if (!silent) setDataLoading(true);
    try {
      const [statsRes, portfolioRes, messagesRes, logsRes] = await Promise.all([
        getAdminStats(),
        getPortfolio(),
        getMessages(),
        getAILogs(),
      ]);
      if (statsRes) setStats(statsRes);
      if (portfolioRes) {
        setProfileForm({ ...EMPTY_PROFILE, ...(portfolioRes.profile || {}) });
        setProjects(toArray(portfolioRes.projects));
        setSkills(toArray(portfolioRes.skills));
        setExperiences(toArray(portfolioRes.experience));
        setEducations(toArray(portfolioRes.education));
        setCertifications(toArray(portfolioRes.certifications));
      }
      setMessages(toArray(messagesRes));
      setAiLogs({
        chat_logs: toArray(logsRes?.chat_logs),
        tool_logs: toArray(logsRes?.tool_logs),
      });
    } catch (err) {
      if (err?.status === 401) {
        clearToken();
        setAdminUser(null);
        setAuthState('unauthenticated');
        addToast('Your session expired. Please sign in again.', 'error');
      } else {
        addToast(err?.message || 'Failed to load dashboard data.', 'error');
      }
    } finally {
      if (!silent) setDataLoading(false);
    }
  }, [addToast]);

  // Verify existing JWT on mount
  useEffect(() => {
    let active = true;
    async function verifySession() {
      const token = getToken();
      if (!token) {
        if (active) setAuthState('unauthenticated');
        return;
      }
      try {
        const me = await getMe();
        if (!active) return;
        setAdminUser(me);
        setAuthState('authenticated');
      } catch {
        clearToken();
        if (!active) return;
        setAdminUser(null);
        setAuthState('unauthenticated');
      }
    }
    verifySession();
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (authState === 'authenticated') {
      loadAllData();
    }
  }, [authState, loadAllData]);

  // Close open modals on Escape
  useEffect(() => {
    const onKeyDown = (e) => {
      if (e.key !== 'Escape') return;
      if (confirmTarget) setConfirmTarget(null);
      else if (replyTarget && !replySending) setReplyTarget(null);
      else if (projectModalOpen) setProjectModalOpen(false);
      else if (skillModalOpen) setSkillModalOpen(false);
      else if (expModalOpen) setExpModalOpen(false);
      else if (eduModalOpen) setEduModalOpen(false);
      else if (certModalOpen) setCertModalOpen(false);
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [confirmTarget, replyTarget, replySending, projectModalOpen, skillModalOpen, expModalOpen, eduModalOpen, certModalOpen]);

  // Auth handlers
  const handleLogin = async (e) => {
    e.preventDefault();
    setLoginError('');
    if (!loginEmail.trim() || !loginPassword) {
      setLoginError('Please enter both your email address and password.');
      return;
    }

    setLoginLoading(true);
    try {
      const data = await login(loginEmail.trim(), loginPassword);
      if (data?.access_token) {
        setToken(data.access_token);
      }
      setAdminUser(data?.admin || { email: loginEmail.trim(), name: 'Admin' });
      setLoginPassword('');
      setAuthState('authenticated');
      addToast('Signed in successfully.');
    } catch (err) {
      setLoginError(err?.message || 'Invalid credentials or backend unavailable.');
    } finally {
      setLoginLoading(false);
    }
  };

  const handleLogout = () => {
    clearToken();
    setAdminUser(null);
    setAuthState('unauthenticated');
    setLoginEmail('');
    setLoginPassword('');
    setReplyTarget(null);
    setConfirmTarget(null);
    setProjectModalOpen(false);
    setSkillModalOpen(false);
    setExpModalOpen(false);
    setEduModalOpen(false);
    setCertModalOpen(false);
    addToast('Signed out.', 'info');
  };

  // Profile handler
  const handleProfileSave = async (e) => {
    e.preventDefault();
    setProfileSaving(true);
    try {
      const payload = {
        full_name: profileForm.full_name,
        headline: profileForm.headline,
        subheadline: profileForm.subheadline,
        bio: profileForm.bio,
        location: profileForm.location,
        email: profileForm.email,
        github_url: profileForm.github_url,
        linkedin_url: profileForm.linkedin_url,
        twitter_url: profileForm.twitter_url,
        resume_url: profileForm.resume_url,
        availability_status: profileForm.availability_status,
      };
      const updated = await updateProfile(payload);
      if (updated) {
        setProfileForm({ ...EMPTY_PROFILE, ...updated });
      }
      addToast('Profile saved successfully.');
    } catch (err) {
      addToast(err?.message || 'Failed to update profile.', 'error');
    } finally {
      setProfileSaving(false);
    }
  };

  // Project handlers
  const openNewProject = () => {
    setEditingProjectId(null);
    setProjectForm({ ...EMPTY_PROJECT_FORM, display_order: projects.length + 1 });
    setAiNotes('');
    setAiTechHint('');
    setAiGenBadge(null);
    setProjectModalOpen(true);
  };

  const openEditProject = (project) => {
    setEditingProjectId(project.id);
    setProjectForm({
      title: project.title || '',
      summary: project.summary || '',
      description: project.description || '',
      category: project.category || 'AI',
      tech_stack: toArray(project.tech_stack).join(', '),
      highlights: toArray(project.highlights).join('\n'),
      github_url: project.github_url || '',
      live_url: project.live_url || '',
      accent_color: project.accent_color || '#22d3ee',
      featured: Boolean(project.featured),
      display_order: Number(project.display_order) || 0,
    });
    setAiNotes('');
    setAiTechHint('');
    setAiGenBadge(null);
    setProjectModalOpen(true);
  };

  const handleGenerateProjectAI = async () => {
    if (!projectForm.title.trim()) {
      addToast('Enter a project title first before generating with AI.', 'error');
      return;
    }
    setAiGenLoading(true);
    try {
      const res = await generateProjectWithAI({
        title: projectForm.title.trim(),
        notes: aiNotes.trim(),
        tech_hint: aiTechHint.trim(),
      });
      setProjectForm((prev) => ({
        ...prev,
        summary: res?.summary || prev.summary,
        description: res?.description || prev.description,
        category: res?.category || prev.category,
        tech_stack: toArray(res?.tech_stack).length > 0 ? toArray(res.tech_stack).join(', ') : prev.tech_stack,
        highlights: toArray(res?.highlights).length > 0 ? toArray(res.highlights).join('\n') : prev.highlights,
      }));
      setAiGenBadge({
        provider: res?.provider || 'demo',
        demo_mode: Boolean(res?.demo_mode),
      });
      refreshStats();
      addToast('Project details generated with AI. Review and click Save.');
    } catch (err) {
      addToast(err?.message || 'AI project generation failed.', 'error');
    } finally {
      setAiGenLoading(false);
    }
  };

  const handleProjectSave = async (e) => {
    e.preventDefault();
    if (!projectForm.title.trim() || !projectForm.summary.trim() || !projectForm.description.trim() || !projectForm.category.trim()) {
      addToast('Title, category, summary, and description are required.', 'error');
      return;
    }
    setProjectSaving(true);
    try {
      const payload = {
        title: projectForm.title.trim(),
        summary: projectForm.summary.trim(),
        description: projectForm.description.trim(),
        category: projectForm.category.trim() || 'Full-Stack',
        tech_stack: splitCommaList(projectForm.tech_stack),
        highlights: splitLines(projectForm.highlights),
        github_url: projectForm.github_url.trim(),
        live_url: projectForm.live_url.trim(),
        accent_color: projectForm.accent_color || '#22d3ee',
        featured: Boolean(projectForm.featured),
        display_order: Number(projectForm.display_order) || 0,
      };
      if (editingProjectId) {
        const updated = await updateProject(editingProjectId, payload);
        setProjects((prev) => prev.map((p) => (p.id === editingProjectId ? updated : p)));
        addToast('Project updated.');
      } else {
        const created = await createProject(payload);
        setProjects((prev) => [...prev, created]);
        addToast('Project created.');
      }
      setProjectModalOpen(false);
      await loadAllData(true);
    } catch (err) {
      addToast(err?.message || 'Failed to save project.', 'error');
    } finally {
      setProjectSaving(false);
    }
  };

  // Skill handlers
  const openNewSkill = () => {
    setEditingSkillId(null);
    setSkillForm({ ...EMPTY_SKILL_FORM, display_order: skills.length + 1 });
    setSkillModalOpen(true);
  };

  const openEditSkill = (skill) => {
    setEditingSkillId(skill.id);
    setSkillForm({
      name: skill.name || '',
      category: skill.category || 'Frontend',
      proficiency: Number(skill.proficiency) || 50,
      icon: skill.icon || 'code',
      display_order: Number(skill.display_order) || 0,
    });
    setSkillModalOpen(true);
  };

  const handleSkillSave = async (e) => {
    e.preventDefault();
    if (!skillForm.name.trim()) {
      addToast('Skill name is required.', 'error');
      return;
    }
    setSkillSaving(true);
    try {
      const payload = {
        name: skillForm.name.trim(),
        category: skillForm.category.trim() || 'General',
        proficiency: Math.max(1, Math.min(100, Number(skillForm.proficiency) || 50)),
        icon: skillForm.icon.trim() || 'code',
        display_order: Number(skillForm.display_order) || 0,
      };
      if (editingSkillId) {
        const updated = await updateSkill(editingSkillId, payload);
        setSkills((prev) => prev.map((s) => (s.id === editingSkillId ? updated : s)));
        addToast('Skill updated.');
      } else {
        const created = await createSkill(payload);
        setSkills((prev) => [...prev, created]);
        addToast('Skill created.');
      }
      setSkillModalOpen(false);
      await loadAllData(true);
    } catch (err) {
      addToast(err?.message || 'Failed to save skill.', 'error');
    } finally {
      setSkillSaving(false);
    }
  };

  // Experience handlers
  const openNewExp = () => {
    setEditingExpId(null);
    setExpForm({ ...EMPTY_EXP_FORM, display_order: experiences.length + 1 });
    setExpModalOpen(true);
  };

  const openEditExp = (exp) => {
    setEditingExpId(exp.id);
    setExpForm({
      role: exp.role || '',
      company: exp.company || '',
      period: exp.period || '',
      location: exp.location || '',
      description: exp.description || '',
      highlights: toArray(exp.highlights).join('\n'),
      display_order: Number(exp.display_order) || 0,
    });
    setExpModalOpen(true);
  };

  const handleExpSave = async (e) => {
    e.preventDefault();
    if (!expForm.role.trim() || !expForm.company.trim() || !expForm.period.trim() || !expForm.description.trim()) {
      addToast('Role, company, period, and description are required.', 'error');
      return;
    }
    setExpSaving(true);
    try {
      const payload = {
        role: expForm.role.trim(),
        company: expForm.company.trim(),
        period: expForm.period.trim(),
        location: expForm.location.trim(),
        description: expForm.description.trim(),
        highlights: splitLines(expForm.highlights),
        display_order: Number(expForm.display_order) || 0,
      };
      if (editingExpId) {
        const updated = await updateExperience(editingExpId, payload);
        setExperiences((prev) => prev.map((x) => (x.id === editingExpId ? updated : x)));
        addToast('Experience entry updated.');
      } else {
        const created = await createExperience(payload);
        setExperiences((prev) => [...prev, created]);
        addToast('Experience entry created.');
      }
      setExpModalOpen(false);
      await loadAllData(true);
    } catch (err) {
      addToast(err?.message || 'Failed to save experience entry.', 'error');
    } finally {
      setExpSaving(false);
    }
  };

  // Education handlers
  const openNewEdu = () => {
    setEditingEduId(null);
    setEduForm({ ...EMPTY_EDU_FORM, display_order: educations.length + 1 });
    setEduModalOpen(true);
  };

  const openEditEdu = (edu) => {
    setEditingEduId(edu.id);
    setEduForm({
      degree: edu.degree || '',
      institution: edu.institution || '',
      period: edu.period || '',
      score: edu.score || '',
      highlights: toArray(edu.highlights).join('\n'),
      display_order: Number(edu.display_order) || 0,
    });
    setEduModalOpen(true);
  };

  const handleEduSave = async (e) => {
    e.preventDefault();
    if (!eduForm.degree.trim() || !eduForm.institution.trim() || !eduForm.period.trim()) {
      addToast('Degree, institution, and period are required.', 'error');
      return;
    }
    setEduSaving(true);
    try {
      const payload = {
        degree: eduForm.degree.trim(),
        institution: eduForm.institution.trim(),
        period: eduForm.period.trim(),
        score: eduForm.score.trim(),
        highlights: splitLines(eduForm.highlights),
        display_order: Number(eduForm.display_order) || 0,
      };
      if (editingEduId) {
        const updated = await updateEducation(editingEduId, payload);
        setEducations((prev) => prev.map((x) => (x.id === editingEduId ? updated : x)));
        addToast('Education entry updated.');
      } else {
        const created = await createEducation(payload);
        setEducations((prev) => [...prev, created]);
        addToast('Education entry created.');
      }
      setEduModalOpen(false);
      await loadAllData(true);
    } catch (err) {
      addToast(err?.message || 'Failed to save education entry.', 'error');
    } finally {
      setEduSaving(false);
    }
  };

  // Certification handlers
  const openNewCert = () => {
    setEditingCertId(null);
    setCertForm({ ...EMPTY_CERT_FORM, display_order: certifications.length + 1 });
    setCertModalOpen(true);
  };

  const openEditCert = (cert) => {
    setEditingCertId(cert.id);
    setCertForm({
      title: cert.title || '',
      issuer: cert.issuer || '',
      date_label: cert.date_label || '',
      credential_url: cert.credential_url || '',
      display_order: Number(cert.display_order) || 0,
    });
    setCertModalOpen(true);
  };

  const handleCertSave = async (e) => {
    e.preventDefault();
    if (!certForm.title.trim() || !certForm.issuer.trim()) {
      addToast('Title and issuer are required.', 'error');
      return;
    }
    setCertSaving(true);
    try {
      const payload = {
        title: certForm.title.trim(),
        issuer: certForm.issuer.trim(),
        date_label: certForm.date_label.trim(),
        credential_url: certForm.credential_url.trim(),
        display_order: Number(certForm.display_order) || 0,
      };
      if (editingCertId) {
        const updated = await updateCertification(editingCertId, payload);
        setCertifications((prev) => prev.map((x) => (x.id === editingCertId ? updated : x)));
        addToast('Certification updated.');
      } else {
        const created = await createCertification(payload);
        setCertifications((prev) => [...prev, created]);
        addToast('Certification created.');
      }
      setCertModalOpen(false);
      await loadAllData(true);
    } catch (err) {
      addToast(err?.message || 'Failed to save certification.', 'error');
    } finally {
      setCertSaving(false);
    }
  };

  // Message handlers
  const handleToggleMessageRead = async (msg) => {
    try {
      const nextRead = !msg.is_read;
      await markMessageRead(msg.id, nextRead);
      setMessages((prev) => prev.map((m) => (m.id === msg.id ? { ...m, is_read: nextRead } : m)));
      refreshStats();
      addToast(nextRead ? 'Marked as read.' : 'Marked as unread.', 'info');
    } catch (err) {
      if (err?.status === 401) {
        clearToken();
        setAdminUser(null);
        setAuthState('unauthenticated');
        addToast('Your session expired. Please sign in again.', 'error');
      } else {
        addToast(err?.message || 'Failed to update message status.', 'error');
      }
    }
  };

  const handleCopyText = async (text, key, successLabel) => {
    const value = String(text ?? '');
    if (!value) {
      addToast('Nothing to copy yet.', 'info');
      return;
    }
    try {
      if (navigator?.clipboard?.writeText) {
        await navigator.clipboard.writeText(value);
      } else {
        const el = document.createElement('textarea');
        el.value = value;
        el.setAttribute('readonly', '');
        el.style.position = 'fixed';
        el.style.opacity = '0';
        document.body.appendChild(el);
        el.select();
        document.execCommand('copy');
        document.body.removeChild(el);
      }
      setCopiedKey(key);
      window.setTimeout(() => {
        setCopiedKey((curr) => (curr === key ? '' : curr));
      }, 1800);
      addToast(successLabel || 'Copied to clipboard.', 'info');
    } catch {
      addToast('Clipboard copy was blocked by the browser.', 'error');
    }
  };

  const openReplyComposer = (msg) => {
    const defaultSubject = msg.reply_subject || `Re: ${msg.subject || 'Portfolio Inquiry'}`;
    setReplyTarget(msg);
    setReplySubject(defaultSubject);
    setReplyBody(msg.reply_body || '');
    setReplyTone('professional');
    setReplyAiNotes('');
    setReplyAiBadge(null);
    setCopiedKey('');
  };

  const handleDraftReplyAI = async () => {
    if (!replyTarget) return;
    setReplyAiLoading(true);
    try {
      const res = await draftMessageReply({
        message_id: replyTarget.id,
        sender_name: replyTarget.name || 'there',
        subject: replyTarget.subject || '',
        original_message: replyTarget.message || '',
        tone: replyTone,
        notes: replyAiNotes.trim(),
      });
      if (res?.subject) setReplySubject(res.subject);
      if (res?.body) setReplyBody(res.body);
      setReplyAiBadge({
        provider: res?.provider || 'demo',
        model: res?.model || '',
        demo_mode: Boolean(res?.demo_mode),
      });
      refreshStats();
      addToast('AI reply draft ready. Review and edit before saving or sending.');
    } catch (err) {
      if (err?.status === 401) {
        clearToken();
        setAdminUser(null);
        setAuthState('unauthenticated');
        setReplyTarget(null);
        addToast('Your session expired. Please sign in again.', 'error');
      } else {
        addToast(err?.message || 'Failed to draft reply with AI.', 'error');
      }
    } finally {
      setReplyAiLoading(false);
    }
  };

  const handleReplySubmit = async (e) => {
    e.preventDefault();
    if (!replyTarget) return;
    const cleanSubject = replySubject.trim();
    const cleanBody = replyBody.trim();
    if (!cleanSubject || !cleanBody) {
      addToast('Both reply subject and message body are required.', 'error');
      return;
    }
    setReplySending(true);
    try {
      const res = await replyToMessage(replyTarget.id, {
        subject: cleanSubject,
        body: cleanBody,
        send_email: true,
      });
      const updated = res?.message;
      if (updated) {
        setMessages((prev) => prev.map((m) => (m.id === updated.id ? updated : m)));
        setExpandedMessageId(updated.id);
      }
      refreshStats();
      setReplyTarget(null);
      addToast(
        res?.notice || (res?.email_sent ? 'Reply sent and saved!' : 'Reply saved in inbox.'),
        res?.email_sent ? 'success' : 'info',
      );
    } catch (err) {
      if (err?.status === 401) {
        clearToken();
        setAdminUser(null);
        setAuthState('unauthenticated');
        setReplyTarget(null);
        addToast('Your session expired. Please sign in again.', 'error');
      } else {
        addToast(err?.message || 'Failed to save or send reply.', 'error');
      }
    } finally {
      setReplySending(false);
    }
  };

  // Unified delete confirm handler
  const handleConfirmDelete = async () => {
    if (!confirmTarget) return;
    setConfirmLoading(true);
    try {
      if (confirmTarget.type === 'project') {
        await deleteProject(confirmTarget.id);
        setProjects((prev) => prev.filter((p) => p.id !== confirmTarget.id));
        addToast('Project deleted.');
      } else if (confirmTarget.type === 'skill') {
        await deleteSkill(confirmTarget.id);
        setSkills((prev) => prev.filter((s) => s.id !== confirmTarget.id));
        addToast('Skill deleted.');
      } else if (confirmTarget.type === 'experience') {
        await deleteExperience(confirmTarget.id);
        setExperiences((prev) => prev.filter((x) => x.id !== confirmTarget.id));
        addToast('Experience entry deleted.');
      } else if (confirmTarget.type === 'education') {
        await deleteEducation(confirmTarget.id);
        setEducations((prev) => prev.filter((x) => x.id !== confirmTarget.id));
        addToast('Education entry deleted.');
      } else if (confirmTarget.type === 'certification') {
        await deleteCertification(confirmTarget.id);
        setCertifications((prev) => prev.filter((x) => x.id !== confirmTarget.id));
        addToast('Certification deleted.');
      } else if (confirmTarget.type === 'message') {
        await deleteMessage(confirmTarget.id);
        setMessages((prev) => prev.filter((m) => m.id !== confirmTarget.id));
        if (expandedMessageId === confirmTarget.id) setExpandedMessageId(null);
        if (replyTarget?.id === confirmTarget.id) setReplyTarget(null);
        addToast('Message deleted.');
      }
      setConfirmTarget(null);
      refreshStats();
    } catch (err) {
      addToast(err?.message || 'Delete failed.', 'error');
    } finally {
      setConfirmLoading(false);
    }
  };

  // Derived lists
  const sortedProjects = useMemo(() => {
    const q = projectQuery.trim().toLowerCase();
    return [...projects]
      .sort((a, b) => (a.display_order ?? 0) - (b.display_order ?? 0))
      .filter((p) => {
        if (!q) return true;
        return (
          String(p.title || '').toLowerCase().includes(q) ||
          String(p.category || '').toLowerCase().includes(q) ||
          toArray(p.tech_stack).join(' ').toLowerCase().includes(q)
        );
      });
  }, [projects, projectQuery]);

  const skillCategories = useMemo(() => {
    const set = new Set(skills.map((s) => s.category || 'General'));
    return ['All', ...Array.from(set)];
  }, [skills]);

  const filteredSkills = useMemo(() => {
    return [...skills]
      .sort((a, b) => (a.display_order ?? 0) - (b.display_order ?? 0))
      .filter((s) => skillCategoryFilter === 'All' || s.category === skillCategoryFilter);
  }, [skills, skillCategoryFilter]);

  const sortedExperiences = useMemo(() => {
    return [...experiences].sort((a, b) => (a.display_order ?? 0) - (b.display_order ?? 0));
  }, [experiences]);

  const sortedEducations = useMemo(() => {
    return [...educations].sort((a, b) => (a.display_order ?? 0) - (b.display_order ?? 0));
  }, [educations]);

  const sortedCertifications = useMemo(() => {
    return [...certifications].sort((a, b) => (a.display_order ?? 0) - (b.display_order ?? 0));
  }, [certifications]);

  const filteredMessages = useMemo(() => {
    return messages.filter((m) => {
      if (messageFilter === 'unread') return !m.is_read;
      if (messageFilter === 'read') return Boolean(m.is_read);
      return true;
    });
  }, [messages, messageFilter]);

  const unreadCount = useMemo(
    () => messages.filter((m) => !m.is_read).length,
    [messages],
  );

  const filteredChatLogs = useMemo(() => {
    const q = logQuery.trim().toLowerCase();
    if (!q) return aiLogs.chat_logs;
    return aiLogs.chat_logs.filter((row) =>
      [row.user_message, row.assistant_reply, row.provider, row.model, row.session_id]
        .join(' ')
        .toLowerCase()
        .includes(q),
    );
  }, [aiLogs.chat_logs, logQuery]);

  const filteredToolLogs = useMemo(() => {
    const q = logQuery.trim().toLowerCase();
    if (!q) return aiLogs.tool_logs;
    return aiLogs.tool_logs.filter((row) =>
      [row.tool_name, row.input_preview, row.output_preview, row.provider, row.model]
        .join(' ')
        .toLowerCase()
        .includes(q),
    );
  }, [aiLogs.tool_logs, logQuery]);

  const toggleLogExpand = (key) => {
    setExpandedLogIds((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  const navItems = [
    { id: 'profile', label: 'Profile', icon: User },
    { id: 'projects', label: 'Projects', icon: Folder, count: projects.length },
    { id: 'skills', label: 'Skills', icon: Wrench, count: skills.length },
    { id: 'experience', label: 'Experience', icon: Briefcase, count: experiences.length },
    { id: 'education', label: 'Education', icon: GraduationCap, count: educations.length },
    { id: 'certifications', label: 'Certifications', icon: Award, count: certifications.length },
    { id: 'messages', label: 'Messages', icon: Mail, unread: unreadCount, count: messages.length },
    { id: 'logs', label: 'AI Logs', icon: Activity, count: aiLogs.chat_logs.length + aiLogs.tool_logs.length },
  ];

  // Checking session
  if (authState === 'checking') {
    return (
      <div className="admin-page">
        <div className="admin-ambient" aria-hidden="true" />
        <div className="section-container admin-auth-shell">
          <div className="admin-loading">
            <Loader2 size={26} className="admin-spin" style={{ color: 'var(--accent-cyan)' }} />
            <span>Verifying admin session…</span>
          </div>
        </div>
      </div>
    );
  }

  // Login Gate
  if (authState === 'unauthenticated') {
    return (
      <div className="admin-page">
        <div className="admin-ambient" aria-hidden="true" />
        <div className="section-container admin-auth-shell">
          <div className="glass-card admin-login-card">
            <div className="admin-login-brand">
              <div className="admin-login-icon">
                <ShieldCheck size={26} />
              </div>
              <h1 className="admin-login-title">
                Portfolio <span className="gradient-text">Admin</span>
              </h1>
              <p className="admin-login-sub">
                Sign in with your administrator JWT account to manage profile details, projects,
                skills, messages, and AI logs.
              </p>
            </div>

            <form className="admin-login-form" onSubmit={handleLogin} noValidate>
              <label className="admin-field">
                <span className="admin-label">Admin Email</span>
                <input
                  type="email"
                  className="input-field"
                  value={loginEmail}
                  onChange={(e) => setLoginEmail(e.target.value)}
                  placeholder="you@domain.com"
                  autoComplete="username"
                  required
                />
              </label>

              <div className="admin-field">
                <label className="admin-label" htmlFor="admin-password-input">
                  Password
                </label>
                <div className="admin-password-wrap">
                  <input
                    id="admin-password-input"
                    type={showPassword ? 'text' : 'password'}
                    className="input-field"
                    value={loginPassword}
                    onChange={(e) => setLoginPassword(e.target.value)}
                    placeholder="Enter admin password"
                    autoComplete="current-password"
                    required
                  />
                  <button
                    type="button"
                    className="admin-password-toggle"
                    onClick={() => setShowPassword((prev) => !prev)}
                    aria-label={showPassword ? 'Hide password' : 'Show password'}
                  >
                    {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                  </button>
                </div>
              </div>

              {loginError && (
                <div className="admin-error-banner" role="alert">
                  <AlertCircle size={16} />
                  <span>{loginError}</span>
                </div>
              )}

              <button
                type="submit"
                className="btn-primary"
                disabled={loginLoading}
                style={{ display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem', width: '100%' }}
              >
                {loginLoading ? <Loader2 size={16} className="admin-spin" /> : <LogIn size={16} />}
                <span>{loginLoading ? 'Signing in…' : 'Sign In'}</span>
              </button>
            </form>

            <div className="admin-dev-hint" role="note">
              <Info size={16} />
              <span>
                <strong>Local dev note:</strong> Admin credentials are configured via the{' '}
                <code>ADMIN_EMAIL</code> and <code>ADMIN_PASSWORD</code> environment variables on
                the backend server. Always use strong secrets in production.
              </span>
            </div>

            <Link to="/" className="admin-back-link">
              ← Back to Portfolio
            </Link>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="admin-page">
      <div className="admin-ambient" aria-hidden="true" />
      <div className="section-container">
        {/* Top Dashboard Header */}
        <header className="glass-card admin-header">
          <div className="admin-header-info">
            <div className="admin-avatar">{getInitials(adminUser?.name || adminUser?.email)}</div>
            <div>
              <h1 className="admin-header-title">
                Welcome back, {adminUser?.name || 'Admin'}
              </h1>
              <p className="admin-header-meta">
                {adminUser?.email} · Portfolio CMS &amp; AI Operations
              </p>
            </div>
          </div>

          <div className="admin-header-actions">
            <button
              type="button"
              className="btn-secondary"
              style={{ display: 'inline-flex', alignItems: 'center', gap: '0.45rem' }}
              onClick={() => loadAllData()}
              disabled={dataLoading}
            >
              <RefreshCw size={15} className={dataLoading ? 'admin-spin' : ''} />
              <span>Refresh</span>
            </button>
            <Link
              to="/ai-lab"
              className="btn-secondary"
              style={{ display: 'inline-flex', alignItems: 'center', gap: '0.45rem', textDecoration: 'none' }}
            >
              <Sparkles size={15} />
              <span>AI Lab</span>
            </Link>
            <Link
              to="/"
              className="btn-secondary"
              style={{ display: 'inline-flex', alignItems: 'center', gap: '0.45rem', textDecoration: 'none' }}
            >
              <ExternalLink size={15} />
              <span>View Site</span>
            </Link>
            <button
              type="button"
              className="btn-danger"
              style={{ display: 'inline-flex', alignItems: 'center', gap: '0.45rem' }}
              onClick={handleLogout}
            >
              <LogOut size={15} />
              <span>Logout</span>
            </button>
          </div>
        </header>

        {/* Live Stats */}
        <section className="admin-stats-grid" aria-label="Dashboard statistics">
          <div className="glass-card admin-stat-card">
            <div className="admin-stat-top">
              <span className="admin-stat-label">Projects</span>
              <Folder size={17} className="admin-stat-icon" />
            </div>
            <div className="admin-stat-value">{stats.projects ?? projects.length}</div>
            <div className="admin-stat-sub">
              {projects.filter((p) => p.featured).length} featured
            </div>
          </div>

          <div className="glass-card admin-stat-card">
            <div className="admin-stat-top">
              <span className="admin-stat-label">Skills</span>
              <Wrench size={17} className="admin-stat-icon admin-stat-icon--violet" />
            </div>
            <div className="admin-stat-value">{stats.skills ?? skills.length}</div>
            <div className="admin-stat-sub">
              {Math.max(0, skillCategories.length - 1)} categories
            </div>
          </div>

          <div className="glass-card admin-stat-card">
            <div className="admin-stat-top">
              <span className="admin-stat-label">Experience</span>
              <Briefcase size={17} className="admin-stat-icon admin-stat-icon--emerald" />
            </div>
            <div className="admin-stat-value">{stats.experience ?? experiences.length}</div>
            <div className="admin-stat-sub">Timeline roles</div>
          </div>

          <div className="glass-card admin-stat-card">
            <div className="admin-stat-top">
              <span className="admin-stat-label">Education</span>
              <GraduationCap size={17} className="admin-stat-icon" />
            </div>
            <div className="admin-stat-value">{stats.education ?? educations.length}</div>
            <div className="admin-stat-sub">Degrees</div>
          </div>

          <div className="glass-card admin-stat-card">
            <div className="admin-stat-top">
              <span className="admin-stat-label">Certifications</span>
              <Award size={17} className="admin-stat-icon admin-stat-icon--amber" />
            </div>
            <div className="admin-stat-value">{stats.certifications ?? certifications.length}</div>
            <div className="admin-stat-sub">Credentials</div>
          </div>

          <div className="glass-card admin-stat-card">
            <div className="admin-stat-top">
              <span className="admin-stat-label">Unread Mail</span>
              <Mail
                size={17}
                className={`admin-stat-icon ${
                  (stats.unread_messages ?? unreadCount) > 0
                    ? 'admin-stat-icon--rose'
                    : 'admin-stat-icon--amber'
                }`}
              />
            </div>
            <div className="admin-stat-value">{stats.unread_messages ?? unreadCount}</div>
            <div className="admin-stat-sub">{stats.messages ?? messages.length} total</div>
          </div>

          <div className="glass-card admin-stat-card">
            <div className="admin-stat-top">
              <span className="admin-stat-label">AI Chats</span>
              <MessageSquare size={17} className="admin-stat-icon" />
            </div>
            <div className="admin-stat-value">{stats.ai_chats ?? aiLogs.chat_logs.length}</div>
            <div className="admin-stat-sub">Logged turns</div>
          </div>

          <div className="glass-card admin-stat-card">
            <div className="admin-stat-top">
              <span className="admin-stat-label">AI Tool Runs</span>
              <Layers size={17} className="admin-stat-icon admin-stat-icon--violet" />
            </div>
            <div className="admin-stat-value">{stats.ai_tools ?? aiLogs.tool_logs.length}</div>
            <div className="admin-stat-sub">Lab &amp; generator</div>
          </div>
        </section>

        {/* Main Workspace */}
        <div className="admin-layout">
          <nav className="glass-card admin-sidebar" aria-label="Admin sections">
            {navItems.map((item) => {
              const Icon = item.icon;
              const active = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  className={`admin-nav-btn ${active ? 'is-active' : ''}`}
                  onClick={() => setActiveTab(item.id)}
                  aria-current={active ? 'page' : undefined}
                >
                  <span className="admin-nav-left">
                    <Icon size={17} />
                    <span>{item.label}</span>
                  </span>
                  {item.unread > 0 ? (
                    <span className="admin-nav-badge">{item.unread}</span>
                  ) : item.count !== undefined ? (
                    <span className="admin-nav-count">{item.count}</span>
                  ) : null}
                </button>
              );
            })}
          </nav>

          <section className="glass-card admin-content">
            {dataLoading && projects.length === 0 && skills.length === 0 ? (
              <div className="admin-loading">
                <Loader2 size={24} className="admin-spin" style={{ color: 'var(--accent-cyan)' }} />
                <span>Loading portfolio records…</span>
              </div>
            ) : (
              <>
                {/* Tab: Profile */}
                {activeTab === 'profile' && (
                  <form onSubmit={handleProfileSave}>
                    <div className="admin-section-head">
                      <div>
                        <h2 className="admin-section-title">Profile Settings</h2>
                        <p className="admin-section-desc">
                          Updates the public hero, bio, contact details, and AI chat grounding context.
                        </p>
                      </div>
                    </div>

                    <div className="admin-form-grid">
                      <label className="admin-field">
                        <span className="admin-label">Full Name</span>
                        <input
                          className="input-field"
                          value={profileForm.full_name}
                          onChange={(e) => setProfileForm({ ...profileForm, full_name: e.target.value })}
                        />
                      </label>

                      <label className="admin-field">
                        <span className="admin-label">Availability Status</span>
                        <input
                          className="input-field"
                          value={profileForm.availability_status}
                          onChange={(e) =>
                            setProfileForm({ ...profileForm, availability_status: e.target.value })
                          }
                          placeholder="Open to Full-Stack Developer Roles"
                        />
                      </label>

                      <label className="admin-field is-full">
                        <span className="admin-label">Headline</span>
                        <input
                          className="input-field"
                          value={profileForm.headline}
                          onChange={(e) => setProfileForm({ ...profileForm, headline: e.target.value })}
                        />
                      </label>

                      <label className="admin-field is-full">
                        <span className="admin-label">Subheadline</span>
                        <input
                          className="input-field"
                          value={profileForm.subheadline}
                          onChange={(e) =>
                            setProfileForm({ ...profileForm, subheadline: e.target.value })
                          }
                        />
                      </label>

                      <label className="admin-field is-full">
                        <span className="admin-label">Bio</span>
                        <textarea
                          className="input-field admin-textarea admin-textarea--tall"
                          value={profileForm.bio}
                          onChange={(e) => setProfileForm({ ...profileForm, bio: e.target.value })}
                        />
                      </label>

                      <label className="admin-field">
                        <span className="admin-label">Location</span>
                        <input
                          className="input-field"
                          value={profileForm.location}
                          onChange={(e) => setProfileForm({ ...profileForm, location: e.target.value })}
                        />
                      </label>

                      <label className="admin-field">
                        <span className="admin-label">Public Contact Email</span>
                        <input
                          type="email"
                          className="input-field"
                          value={profileForm.email}
                          onChange={(e) => setProfileForm({ ...profileForm, email: e.target.value })}
                        />
                      </label>

                      <label className="admin-field">
                        <span className="admin-label">GitHub URL</span>
                        <input
                          className="input-field"
                          value={profileForm.github_url}
                          onChange={(e) =>
                            setProfileForm({ ...profileForm, github_url: e.target.value })
                          }
                          placeholder="https://github.com/..."
                        />
                      </label>

                      <label className="admin-field">
                        <span className="admin-label">LinkedIn URL</span>
                        <input
                          className="input-field"
                          value={profileForm.linkedin_url}
                          onChange={(e) =>
                            setProfileForm({ ...profileForm, linkedin_url: e.target.value })
                          }
                          placeholder="https://linkedin.com/in/..."
                        />
                      </label>

                      <label className="admin-field">
                        <span className="admin-label">Twitter / X URL</span>
                        <input
                          className="input-field"
                          value={profileForm.twitter_url}
                          onChange={(e) =>
                            setProfileForm({ ...profileForm, twitter_url: e.target.value })
                          }
                          placeholder="https://x.com/..."
                        />
                      </label>

                      <label className="admin-field">
                        <span className="admin-label">Resume URL</span>
                        <input
                          className="input-field"
                          value={profileForm.resume_url}
                          onChange={(e) =>
                            setProfileForm({ ...profileForm, resume_url: e.target.value })
                          }
                          placeholder="https://..."
                        />
                      </label>
                    </div>

                    <div className="admin-form-footer">
                      <button
                        type="submit"
                        className="btn-primary"
                        disabled={profileSaving}
                        style={{ display: 'inline-flex', alignItems: 'center', gap: '0.45rem' }}
                      >
                        {profileSaving ? <Loader2 size={16} className="admin-spin" /> : <CheckCircle2 size={16} />}
                        <span>{profileSaving ? 'Saving…' : 'Save Profile'}</span>
                      </button>
                    </div>
                  </form>
                )}

                {/* Tab: Projects */}
                {activeTab === 'projects' && (
                  <div>
                    <div className="admin-section-head">
                      <div>
                        <h2 className="admin-section-title">Projects ({projects.length})</h2>
                        <p className="admin-section-desc">
                          Manage portfolio builds or use One-Click AI generation to draft descriptions and highlights.
                        </p>
                      </div>
                      <div className="admin-toolbar">
                        <div className="admin-search-wrap">
                          <Search size={15} />
                          <input
                            className="input-field"
                            placeholder="Filter projects…"
                            value={projectQuery}
                            onChange={(e) => setProjectQuery(e.target.value)}
                          />
                        </div>
                        <button
                          type="button"
                          className="btn-primary"
                          onClick={openNewProject}
                          style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem' }}
                        >
                          <Plus size={16} />
                          <span>New Project</span>
                        </button>
                      </div>
                    </div>

                    {sortedProjects.length === 0 ? (
                      <div className="admin-empty">
                        No projects match your view. Click &ldquo;New Project&rdquo; to create one.
                      </div>
                    ) : (
                      <div className="admin-item-list">
                        {sortedProjects.map((project) => (
                          <article key={project.id} className="admin-project-card">
                            <span
                              className="admin-project-accent"
                              style={{ background: project.accent_color || 'var(--accent-cyan)' }}
                            />
                            <div className="admin-project-body">
                              <div className="admin-project-title-row">
                                <h3 className="admin-project-title">{project.title}</h3>
                                <span className="badge">{project.category || 'General'}</span>
                                {project.featured && (
                                  <span className="admin-featured-pill">
                                    <Star size={12} fill="currentColor" />
                                    Featured
                                  </span>
                                )}
                                <span className="admin-order-pill">#{project.display_order ?? 0}</span>
                              </div>
                              <p className="admin-project-summary">{project.summary}</p>
                              <div className="admin-tag-row">
                                {toArray(project.tech_stack).map((tech, i) => (
                                  <span key={i} className="admin-tag">
                                    {tech}
                                  </span>
                                ))}
                              </div>
                            </div>
                            <div className="admin-row-actions">
                              <button
                                type="button"
                                className="admin-icon-btn"
                                onClick={() => openEditProject(project)}
                              >
                                <Pencil size={14} />
                                <span>Edit</span>
                              </button>
                              <button
                                type="button"
                                className="admin-icon-btn admin-icon-btn--danger"
                                onClick={() =>
                                  setConfirmTarget({
                                    type: 'project',
                                    id: project.id,
                                    label: project.title,
                                  })
                                }
                              >
                                <Trash2 size={14} />
                                <span>Delete</span>
                              </button>
                            </div>
                          </article>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {/* Tab: Skills */}
                {activeTab === 'skills' && (
                  <div>
                    <div className="admin-section-head">
                      <div>
                        <h2 className="admin-section-title">Skills Matrix ({skills.length})</h2>
                        <p className="admin-section-desc">
                          Track technical categories, icons, and proficiency scores (1–100).
                        </p>
                      </div>
                      <button
                        type="button"
                        className="btn-primary"
                        onClick={openNewSkill}
                        style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem' }}
                      >
                        <Plus size={16} />
                        <span>New Skill</span>
                      </button>
                    </div>

                    <div className="admin-pills">
                      {skillCategories.map((cat) => (
                        <button
                          key={cat}
                          type="button"
                          className={`admin-pill ${skillCategoryFilter === cat ? 'is-active' : ''}`}
                          onClick={() => setSkillCategoryFilter(cat)}
                        >
                          {cat}
                        </button>
                      ))}
                    </div>

                    {filteredSkills.length === 0 ? (
                      <div className="admin-empty">No skills found in this category.</div>
                    ) : (
                      <div className="admin-table-wrap">
                        <table className="admin-table">
                          <thead>
                            <tr>
                              <th>Skill</th>
                              <th>Category</th>
                              <th>Proficiency</th>
                              <th>Icon</th>
                              <th>Order</th>
                              <th>Actions</th>
                            </tr>
                          </thead>
                          <tbody>
                            {filteredSkills.map((skill) => (
                              <tr key={skill.id}>
                                <td>
                                  <strong>{skill.name}</strong>
                                </td>
                                <td>
                                  <span className="badge">{skill.category}</span>
                                </td>
                                <td>
                                  <div className="admin-prof-cell">
                                    <div className="admin-prof-bar">
                                      <div
                                        className="admin-prof-fill"
                                        style={{ width: `${Math.max(0, Math.min(100, Number(skill.proficiency) || 0))}%` }}
                                      />
                                    </div>
                                    <span className="admin-prof-num">{skill.proficiency}%</span>
                                  </div>
                                </td>
                                <td>
                                  <span className="admin-mono">{skill.icon || '—'}</span>
                                </td>
                                <td>
                                  <span className="admin-mono">{skill.display_order ?? 0}</span>
                                </td>
                                <td>
                                  <div className="admin-row-actions">
                                    <button
                                      type="button"
                                      className="admin-icon-btn"
                                      onClick={() => openEditSkill(skill)}
                                      aria-label={`Edit ${skill.name}`}
                                    >
                                      <Pencil size={13} />
                                    </button>
                                    <button
                                      type="button"
                                      className="admin-icon-btn admin-icon-btn--danger"
                                      onClick={() =>
                                        setConfirmTarget({
                                          type: 'skill',
                                          id: skill.id,
                                          label: skill.name,
                                        })
                                      }
                                      aria-label={`Delete ${skill.name}`}
                                    >
                                      <Trash2 size={13} />
                                    </button>
                                  </div>
                                </td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    )}
                  </div>
                )}

                {/* Tab: Experience */}
                {activeTab === 'experience' && (
                  <div>
                    <div className="admin-section-head">
                      <div>
                        <h2 className="admin-section-title">Experience ({experiences.length})</h2>
                        <p className="admin-section-desc">
                          Maintain your career timeline and impact highlights.
                        </p>
                      </div>
                      <button
                        type="button"
                        className="btn-primary"
                        onClick={openNewExp}
                        style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem' }}
                      >
                        <Plus size={16} />
                        <span>New Experience</span>
                      </button>
                    </div>

                    {sortedExperiences.length === 0 ? (
                      <div className="admin-empty">
                        No experience entries yet. Add your first role above.
                      </div>
                    ) : (
                      <div className="admin-item-list">
                        {sortedExperiences.map((exp) => (
                          <article key={exp.id} className="admin-exp-card">
                            <div className="admin-exp-top">
                              <div>
                                <h3 className="admin-exp-role">{exp.role}</h3>
                                <p className="admin-exp-company">{exp.company}</p>
                                <p className="admin-exp-meta">
                                  {exp.period}
                                  {exp.location ? ` · ${exp.location}` : ''} · Order #{exp.display_order ?? 0}
                                </p>
                              </div>
                              <div className="admin-row-actions">
                                <button
                                  type="button"
                                  className="admin-icon-btn"
                                  onClick={() => openEditExp(exp)}
                                >
                                  <Pencil size={14} />
                                  <span>Edit</span>
                                </button>
                                <button
                                  type="button"
                                  className="admin-icon-btn admin-icon-btn--danger"
                                  onClick={() =>
                                    setConfirmTarget({
                                      type: 'experience',
                                      id: exp.id,
                                      label: `${exp.role} at ${exp.company}`,
                                    })
                                  }
                                >
                                  <Trash2 size={14} />
                                  <span>Delete</span>
                                </button>
                              </div>
                            </div>
                            {exp.description && <p className="admin-exp-desc">{exp.description}</p>}
                            {toArray(exp.highlights).length > 0 && (
                              <ul className="admin-exp-highlights">
                                {toArray(exp.highlights).map((line, i) => (
                                  <li key={i}>{line}</li>
                                ))}
                              </ul>
                            )}
                          </article>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {/* Tab: Education */}
                {activeTab === 'education' && (
                  <div>
                    <div className="admin-section-head">
                      <div>
                        <h2 className="admin-section-title">Education ({educations.length})</h2>
                        <p className="admin-section-desc">
                          Manage academic degrees, scores, and coursework highlights.
                        </p>
                      </div>
                      <button
                        type="button"
                        className="btn-primary"
                        onClick={openNewEdu}
                        style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem' }}
                      >
                        <Plus size={16} />
                        <span>New Education</span>
                      </button>
                    </div>

                    {sortedEducations.length === 0 ? (
                      <div className="admin-empty">
                        No education entries yet. Add your first degree above.
                      </div>
                    ) : (
                      <div className="admin-item-list">
                        {sortedEducations.map((edu) => (
                          <article key={edu.id} className="admin-exp-card">
                            <div className="admin-exp-top">
                              <div>
                                <div className="admin-project-title-row">
                                  <h3 className="admin-exp-role">{edu.degree}</h3>
                                  {edu.score && (
                                    <span className="admin-score-pill">{edu.score}</span>
                                  )}
                                  <span className="admin-order-pill">#{edu.display_order ?? 0}</span>
                                </div>
                                <p className="admin-exp-company">{edu.institution}</p>
                                <p className="admin-exp-meta">{edu.period}</p>
                              </div>
                              <div className="admin-row-actions">
                                <button
                                  type="button"
                                  className="admin-icon-btn"
                                  onClick={() => openEditEdu(edu)}
                                >
                                  <Pencil size={14} />
                                  <span>Edit</span>
                                </button>
                                <button
                                  type="button"
                                  className="admin-icon-btn admin-icon-btn--danger"
                                  onClick={() =>
                                    setConfirmTarget({
                                      type: 'education',
                                      id: edu.id,
                                      label: `${edu.degree} — ${edu.institution}`,
                                    })
                                  }
                                >
                                  <Trash2 size={14} />
                                  <span>Delete</span>
                                </button>
                              </div>
                            </div>
                            {toArray(edu.highlights).length > 0 && (
                              <ul className="admin-exp-highlights">
                                {toArray(edu.highlights).map((line, i) => (
                                  <li key={i}>{line}</li>
                                ))}
                              </ul>
                            )}
                          </article>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {/* Tab: Certifications */}
                {activeTab === 'certifications' && (
                  <div>
                    <div className="admin-section-head">
                      <div>
                        <h2 className="admin-section-title">
                          Certifications ({certifications.length})
                        </h2>
                        <p className="admin-section-desc">
                          Track verified courses, technical certifications, and credential links.
                        </p>
                      </div>
                      <button
                        type="button"
                        className="btn-primary"
                        onClick={openNewCert}
                        style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem' }}
                      >
                        <Plus size={16} />
                        <span>New Certification</span>
                      </button>
                    </div>

                    {sortedCertifications.length === 0 ? (
                      <div className="admin-empty">
                        No certifications yet. Add your first credential above.
                      </div>
                    ) : (
                      <div className="admin-item-list">
                        {sortedCertifications.map((cert) => (
                          <article key={cert.id} className="admin-exp-card">
                            <div className="admin-exp-top">
                              <div>
                                <div className="admin-project-title-row">
                                  <h3 className="admin-exp-role">{cert.title}</h3>
                                  {cert.date_label && (
                                    <span className="badge">{cert.date_label}</span>
                                  )}
                                  <span className="admin-order-pill">#{cert.display_order ?? 0}</span>
                                </div>
                                <p className="admin-exp-company">{cert.issuer}</p>
                                {cert.credential_url && (
                                  <a
                                    href={cert.credential_url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="admin-cert-link"
                                  >
                                    <ExternalLink size={13} />
                                    <span>View Credential</span>
                                  </a>
                                )}
                              </div>
                              <div className="admin-row-actions">
                                <button
                                  type="button"
                                  className="admin-icon-btn"
                                  onClick={() => openEditCert(cert)}
                                >
                                  <Pencil size={14} />
                                  <span>Edit</span>
                                </button>
                                <button
                                  type="button"
                                  className="admin-icon-btn admin-icon-btn--danger"
                                  onClick={() =>
                                    setConfirmTarget({
                                      type: 'certification',
                                      id: cert.id,
                                      label: cert.title,
                                    })
                                  }
                                >
                                  <Trash2 size={14} />
                                  <span>Delete</span>
                                </button>
                              </div>
                            </div>
                          </article>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {/* Tab: Messages */}
                {activeTab === 'messages' && (
                  <div>
                    <div className="admin-section-head">
                      <div>
                        <h2 className="admin-section-title">
                          Contact Inbox ({messages.length})
                        </h2>
                        <p className="admin-section-desc">
                          Review inquiries submitted through the portfolio contact form.
                        </p>
                      </div>
                    </div>

                    <div className="admin-pills">
                      {[
                        { id: 'all', label: `All (${messages.length})` },
                        { id: 'unread', label: `Unread (${unreadCount})` },
                        { id: 'read', label: `Read (${messages.length - unreadCount})` },
                      ].map((tab) => (
                        <button
                          key={tab.id}
                          type="button"
                          className={`admin-pill ${messageFilter === tab.id ? 'is-active' : ''}`}
                          onClick={() => setMessageFilter(tab.id)}
                        >
                          {tab.label}
                        </button>
                      ))}
                    </div>

                    {filteredMessages.length === 0 ? (
                      <div className="admin-empty">No messages in this inbox view.</div>
                    ) : (
                      <div className="admin-item-list">
                        {filteredMessages.map((msg) => {
                          const expanded = expandedMessageId === msg.id;
                          return (
                            <article
                              key={msg.id}
                              className={`admin-msg-card ${!msg.is_read ? 'is-unread' : ''}`}
                            >
                              <button
                                type="button"
                                className="admin-msg-head"
                                onClick={() => setExpandedMessageId(expanded ? null : msg.id)}
                                aria-expanded={expanded}
                              >
                                <div className="admin-msg-sender">
                                  {!msg.is_read && <span className="admin-unread-dot" aria-label="Unread" />}
                                  <div>
                                    <div className="admin-msg-subject">
                                      {msg.subject || '(No subject)'}
                                    </div>
                                    <div className="admin-msg-from">
                                      {msg.name} &lt;{msg.email}&gt;
                                    </div>
                                  </div>
                                </div>
                                <div className="admin-msg-right">
                                  {msg.replied_at && (
                                    <span className="admin-replied-badge">
                                      <CheckCircle2 size={12} />
                                      Replied
                                    </span>
                                  )}
                                  <span>{formatDateTime(msg.created_at)}</span>
                                  {expanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
                                </div>
                              </button>

                              {expanded && (
                                <div className="admin-msg-body">
                                  <p className="admin-msg-text">{msg.message}</p>

                                  {(msg.replied_at || msg.reply_body) && (
                                    <div className="admin-reply-history">
                                      <div className="admin-reply-history-head">
                                        <span
                                          className={`admin-reply-delivery ${
                                            msg.reply_delivery === 'smtp' ? 'is-smtp' : 'is-saved'
                                          }`}
                                        >
                                          {msg.reply_delivery === 'smtp' ? 'Email Sent' : 'Saved in Inbox'}
                                        </span>
                                        <span className="admin-mono">
                                          {formatDateTime(msg.replied_at)}
                                        </span>
                                      </div>
                                      {msg.reply_subject && (
                                        <div className="admin-reply-subject">{msg.reply_subject}</div>
                                      )}
                                      <p className="admin-reply-body-text">{msg.reply_body}</p>
                                    </div>
                                  )}

                                  <div className="admin-msg-actions">
                                    <button
                                      type="button"
                                      className="admin-icon-btn"
                                      onClick={() => openReplyComposer(msg)}
                                    >
                                      <Reply size={14} />
                                      <span>{msg.replied_at ? 'Update Reply' : 'Reply'}</span>
                                    </button>
                                    <button
                                      type="button"
                                      className="admin-icon-btn"
                                      onClick={() => handleToggleMessageRead(msg)}
                                    >
                                      {msg.is_read ? <Mail size={14} /> : <MailOpen size={14} />}
                                      <span>{msg.is_read ? 'Mark Unread' : 'Mark Read'}</span>
                                    </button>
                                    <button
                                      type="button"
                                      className="admin-icon-btn admin-icon-btn--danger"
                                      onClick={() =>
                                        setConfirmTarget({
                                          type: 'message',
                                          id: msg.id,
                                          label: `message from ${msg.name}`,
                                        })
                                      }
                                    >
                                      <Trash2 size={14} />
                                      <span>Delete</span>
                                    </button>
                                  </div>
                                </div>
                              )}
                            </article>
                          );
                        })}
                      </div>
                    )}
                  </div>
                )}

                {/* Tab: AI Logs */}
                {activeTab === 'logs' && (
                  <div>
                    <div className="admin-section-head">
                      <div>
                        <h2 className="admin-section-title">AI Telemetry Logs</h2>
                        <p className="admin-section-desc">
                          Audit chat turns and AI tool invocations with provider, model, and demo flags.
                        </p>
                      </div>
                      <div className="admin-search-wrap">
                        <Search size={15} />
                        <input
                          className="input-field"
                          placeholder="Search logs…"
                          value={logQuery}
                          onChange={(e) => setLogQuery(e.target.value)}
                        />
                      </div>
                    </div>

                    <div className="admin-pills">
                      <button
                        type="button"
                        className={`admin-pill ${logSubTab === 'chat' ? 'is-active' : ''}`}
                        onClick={() => setLogSubTab('chat')}
                      >
                        <MessageSquare size={14} />
                        <span>Chat Logs ({aiLogs.chat_logs.length})</span>
                      </button>
                      <button
                        type="button"
                        className={`admin-pill ${logSubTab === 'tool' ? 'is-active' : ''}`}
                        onClick={() => setLogSubTab('tool')}
                      >
                        <Sparkles size={14} />
                        <span>Tool Logs ({aiLogs.tool_logs.length})</span>
                      </button>
                    </div>

                    {logSubTab === 'chat' ? (
                      filteredChatLogs.length === 0 ? (
                        <div className="admin-empty">No chat logs recorded yet.</div>
                      ) : (
                        <div className="admin-table-wrap">
                          <table className="admin-table">
                            <thead>
                              <tr>
                                <th>Time</th>
                                <th>Session</th>
                                <th>User Message</th>
                                <th>Assistant Reply</th>
                                <th>Provider / Model</th>
                                <th>Mode</th>
                              </tr>
                            </thead>
                            <tbody>
                              {filteredChatLogs.map((log) => {
                                const expandKey = `chat-${log.id}`;
                                const isExpanded = Boolean(expandedLogIds[expandKey]);
                                const reply = String(log.assistant_reply || '');
                                const isLong = reply.length > 140;
                                return (
                                  <tr key={log.id}>
                                    <td style={{ whiteSpace: 'nowrap' }}>
                                      <span className="admin-mono">{formatDateTime(log.created_at)}</span>
                                    </td>
                                    <td>
                                      <span className="admin-mono">
                                        {String(log.session_id || '—').slice(0, 12)}
                                      </span>
                                    </td>
                                    <td>
                                      <div className="admin-log-preview">{log.user_message}</div>
                                    </td>
                                    <td>
                                      <div className="admin-log-preview">
                                        {isLong && !isExpanded ? `${reply.slice(0, 140)}…` : reply}
                                      </div>
                                      {isLong && (
                                        <button
                                          type="button"
                                          className="admin-log-expand-btn"
                                          onClick={() => toggleLogExpand(expandKey)}
                                        >
                                          {isExpanded ? 'Show less' : 'Show more'}
                                        </button>
                                      )}
                                    </td>
                                    <td>
                                      <div>
                                        <span className="badge">{String(log.provider || '—').toUpperCase()}</span>
                                      </div>
                                      <div className="admin-mono" style={{ marginTop: '0.25rem' }}>
                                        {log.model || '—'}
                                      </div>
                                    </td>
                                    <td>
                                      <span
                                        className={`admin-badge-demo ${
                                          log.demo_mode ? 'is-demo' : 'is-live'
                                        }`}
                                      >
                                        {log.demo_mode ? 'Demo' : 'Live'}
                                      </span>
                                    </td>
                                  </tr>
                                );
                              })}
                            </tbody>
                          </table>
                        </div>
                      )
                    ) : filteredToolLogs.length === 0 ? (
                      <div className="admin-empty">No tool runs recorded yet.</div>
                    ) : (
                      <div className="admin-table-wrap">
                        <table className="admin-table">
                          <thead>
                            <tr>
                              <th>Time</th>
                              <th>Tool</th>
                              <th>Input Preview</th>
                              <th>Output Preview</th>
                              <th>Provider / Model</th>
                              <th>Mode</th>
                            </tr>
                          </thead>
                          <tbody>
                            {filteredToolLogs.map((log) => {
                              const expandKey = `tool-${log.id}`;
                              const isExpanded = Boolean(expandedLogIds[expandKey]);
                              const out = String(log.output_preview || '');
                              const isLong = out.length > 140;
                              return (
                                <tr key={log.id}>
                                  <td style={{ whiteSpace: 'nowrap' }}>
                                    <span className="admin-mono">{formatDateTime(log.created_at)}</span>
                                  </td>
                                  <td>
                                    <span className="badge">{log.tool_name}</span>
                                  </td>
                                  <td>
                                    <div className="admin-log-preview">{log.input_preview}</div>
                                  </td>
                                  <td>
                                    <div className="admin-log-preview">
                                      {isLong && !isExpanded ? `${out.slice(0, 140)}…` : out}
                                    </div>
                                    {isLong && (
                                      <button
                                        type="button"
                                        className="admin-log-expand-btn"
                                        onClick={() => toggleLogExpand(expandKey)}
                                      >
                                        {isExpanded ? 'Show less' : 'Show more'}
                                      </button>
                                    )}
                                  </td>
                                  <td>
                                    <div>
                                      <span className="badge">{String(log.provider || '—').toUpperCase()}</span>
                                    </div>
                                    <div className="admin-mono" style={{ marginTop: '0.25rem' }}>
                                      {log.model || '—'}
                                    </div>
                                  </td>
                                  <td>
                                    <span
                                      className={`admin-badge-demo ${
                                        log.demo_mode ? 'is-demo' : 'is-live'
                                      }`}
                                    >
                                      {log.demo_mode ? 'Demo' : 'Live'}
                                    </span>
                                  </td>
                                </tr>
                              );
                            })}
                          </tbody>
                        </table>
                      </div>
                    )}
                  </div>
                )}
              </>
            )}
          </section>
        </div>
      </div>

      {/* Modal: Create / Edit Project */}
      {projectModalOpen && (
        <div
          className="admin-modal-backdrop"
          role="dialog"
          aria-modal="true"
          aria-labelledby="project-modal-title"
          onClick={(e) => {
            if (e.target === e.currentTarget) setProjectModalOpen(false);
          }}
        >
          <div className="admin-modal">
            <div className="admin-modal-head">
              <h2 id="project-modal-title" className="admin-modal-title">
                {editingProjectId ? 'Edit Project' : 'Create Project'}
              </h2>
              <button
                type="button"
                className="admin-modal-close"
                onClick={() => setProjectModalOpen(false)}
                aria-label="Close modal"
              >
                <X size={18} />
              </button>
            </div>

            {/* One-Click AI Generator */}
            <div className="admin-ai-box">
              <div className="admin-ai-box-head">
                <span className="admin-ai-box-title">
                  <Sparkles size={16} />
                  One-Click AI Project Assistant
                </span>
                {aiGenBadge && (
                  <span
                    className={`admin-badge-demo ${aiGenBadge.demo_mode ? 'is-demo' : 'is-live'}`}
                  >
                    {String(aiGenBadge.provider).toUpperCase()} · {aiGenBadge.demo_mode ? 'Demo' : 'Live'}
                  </span>
                )}
              </div>
              <div className="admin-form-grid">
                <label className="admin-field">
                  <span className="admin-label">Notes (optional)</span>
                  <input
                    className="input-field"
                    value={aiNotes}
                    onChange={(e) => setAiNotes(e.target.value)}
                    placeholder="Key problem solved, scale, or features…"
                  />
                </label>
                <label className="admin-field">
                  <span className="admin-label">Tech Hint (optional)</span>
                  <input
                    className="input-field"
                    value={aiTechHint}
                    onChange={(e) => setAiTechHint(e.target.value)}
                    placeholder="React, FastAPI, MySQL, JWT"
                  />
                </label>
              </div>
              <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
                <button
                  type="button"
                  className="btn-secondary"
                  disabled={aiGenLoading}
                  onClick={handleGenerateProjectAI}
                  style={{ display: 'inline-flex', alignItems: 'center', gap: '0.45rem' }}
                >
                  {aiGenLoading ? <Loader2 size={15} className="admin-spin" /> : <Sparkles size={15} />}
                  <span>{aiGenLoading ? 'Generating…' : 'Generate with AI'}</span>
                </button>
              </div>
            </div>

            <form onSubmit={handleProjectSave}>
              <div className="admin-form-grid">
                <label className="admin-field">
                  <span className="admin-label">Title *</span>
                  <input
                    className="input-field"
                    value={projectForm.title}
                    onChange={(e) => setProjectForm({ ...projectForm, title: e.target.value })}
                    placeholder="Enter title first to unlock AI assist"
                    required
                  />
                </label>

                <label className="admin-field">
                  <span className="admin-label">Category *</span>
                  <input
                    className="input-field"
                    value={projectForm.category}
                    onChange={(e) => setProjectForm({ ...projectForm, category: e.target.value })}
                    placeholder="AI / Full-Stack / 3D / DevOps"
                    required
                  />
                </label>

                <label className="admin-field is-full">
                  <span className="admin-label">Summary *</span>
                  <input
                    className="input-field"
                    value={projectForm.summary}
                    onChange={(e) => setProjectForm({ ...projectForm, summary: e.target.value })}
                    placeholder="Crisp one-sentence elevator pitch"
                    required
                  />
                </label>

                <label className="admin-field is-full">
                  <span className="admin-label">Description *</span>
                  <textarea
                    className="input-field admin-textarea admin-textarea--tall"
                    value={projectForm.description}
                    onChange={(e) => setProjectForm({ ...projectForm, description: e.target.value })}
                    placeholder="Full architecture and impact narrative…"
                    required
                  />
                </label>

                <label className="admin-field is-full">
                  <span className="admin-label">Tech Stack (comma-separated)</span>
                  <input
                    className="input-field"
                    value={projectForm.tech_stack}
                    onChange={(e) => setProjectForm({ ...projectForm, tech_stack: e.target.value })}
                    placeholder="React, FastAPI, MySQL, Three.js"
                  />
                </label>

                <label className="admin-field is-full">
                  <span className="admin-label">Highlights (one per line)</span>
                  <textarea
                    className="input-field admin-textarea"
                    value={projectForm.highlights}
                    onChange={(e) => setProjectForm({ ...projectForm, highlights: e.target.value })}
                    placeholder="Sub-50ms query latency&#10;Automated CI/CD deployment"
                  />
                </label>

                <label className="admin-field">
                  <span className="admin-label">GitHub URL</span>
                  <input
                    className="input-field"
                    value={projectForm.github_url}
                    onChange={(e) => setProjectForm({ ...projectForm, github_url: e.target.value })}
                    placeholder="https://github.com/..."
                  />
                </label>

                <label className="admin-field">
                  <span className="admin-label">Live Demo URL</span>
                  <input
                    className="input-field"
                    value={projectForm.live_url}
                    onChange={(e) => setProjectForm({ ...projectForm, live_url: e.target.value })}
                    placeholder="https://..."
                  />
                </label>

                <div className="admin-field">
                  <span className="admin-label">Accent Color</span>
                  <div className="admin-color-row">
                    <input
                      type="color"
                      className="admin-color-input"
                      value={projectForm.accent_color || '#22d3ee'}
                      onChange={(e) =>
                        setProjectForm({ ...projectForm, accent_color: e.target.value })
                      }
                      aria-label="Pick project accent color"
                    />
                    <input
                      className="input-field"
                      style={{ maxWidth: '120px' }}
                      value={projectForm.accent_color}
                      onChange={(e) =>
                        setProjectForm({ ...projectForm, accent_color: e.target.value })
                      }
                    />
                    {ACCENT_SWATCHES.map((swatch) => (
                      <button
                        key={swatch}
                        type="button"
                        className={`admin-swatch ${
                          projectForm.accent_color === swatch ? 'is-active' : ''
                        }`}
                        style={{ background: swatch }}
                        onClick={() => setProjectForm({ ...projectForm, accent_color: swatch })}
                        aria-label={`Set color ${swatch}`}
                      />
                    ))}
                  </div>
                </div>

                <label className="admin-field">
                  <span className="admin-label">Display Order</span>
                  <input
                    type="number"
                    className="input-field"
                    value={projectForm.display_order}
                    onChange={(e) =>
                      setProjectForm({ ...projectForm, display_order: e.target.value })
                    }
                  />
                </label>

                <label className="admin-checkbox-row is-full">
                  <input
                    type="checkbox"
                    checked={projectForm.featured}
                    onChange={(e) => setProjectForm({ ...projectForm, featured: e.target.checked })}
                  />
                  <span>Featured project (highlighted in portfolio showcase)</span>
                </label>
              </div>

              <div className="admin-form-footer">
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => setProjectModalOpen(false)}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn-primary"
                  disabled={projectSaving}
                  style={{ display: 'inline-flex', alignItems: 'center', gap: '0.45rem' }}
                >
                  {projectSaving && <Loader2 size={15} className="admin-spin" />}
                  <span>{editingProjectId ? 'Update Project' : 'Create Project'}</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal: Create / Edit Skill */}
      {skillModalOpen && (
        <div
          className="admin-modal-backdrop"
          role="dialog"
          aria-modal="true"
          aria-labelledby="skill-modal-title"
          onClick={(e) => {
            if (e.target === e.currentTarget) setSkillModalOpen(false);
          }}
        >
          <div className="admin-modal admin-modal--sm">
            <div className="admin-modal-head">
              <h2 id="skill-modal-title" className="admin-modal-title">
                {editingSkillId ? 'Edit Skill' : 'Add Skill'}
              </h2>
              <button
                type="button"
                className="admin-modal-close"
                onClick={() => setSkillModalOpen(false)}
                aria-label="Close modal"
              >
                <X size={18} />
              </button>
            </div>

            <form onSubmit={handleSkillSave}>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                <label className="admin-field">
                  <span className="admin-label">Skill Name *</span>
                  <input
                    className="input-field"
                    value={skillForm.name}
                    onChange={(e) => setSkillForm({ ...skillForm, name: e.target.value })}
                    placeholder="e.g. FastAPI"
                    required
                  />
                </label>

                <label className="admin-field">
                  <span className="admin-label">Category</span>
                  <select
                    className="input-field"
                    value={skillForm.category}
                    onChange={(e) => setSkillForm({ ...skillForm, category: e.target.value })}
                  >
                    {Array.from(
                      new Set([...SKILL_CATEGORIES, skillForm.category].filter(Boolean)),
                    ).map((cat) => (
                      <option key={cat} value={cat}>
                        {cat}
                      </option>
                    ))}
                  </select>
                </label>

                <label className="admin-field">
                  <span className="admin-label">Proficiency (1–100)</span>
                  <div className="admin-range-row">
                    <input
                      type="range"
                      min="1"
                      max="100"
                      value={skillForm.proficiency}
                      onChange={(e) =>
                        setSkillForm({ ...skillForm, proficiency: Number(e.target.value) })
                      }
                    />
                    <span className="admin-range-value">{skillForm.proficiency}%</span>
                  </div>
                </label>

                <div className="admin-form-grid">
                  <label className="admin-field">
                    <span className="admin-label">Icon Key</span>
                    <input
                      className="input-field"
                      value={skillForm.icon}
                      onChange={(e) => setSkillForm({ ...skillForm, icon: e.target.value })}
                      placeholder="code / server / database"
                    />
                  </label>
                  <label className="admin-field">
                    <span className="admin-label">Display Order</span>
                    <input
                      type="number"
                      className="input-field"
                      value={skillForm.display_order}
                      onChange={(e) =>
                        setSkillForm({ ...skillForm, display_order: e.target.value })
                      }
                    />
                  </label>
                </div>
              </div>

              <div className="admin-form-footer">
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => setSkillModalOpen(false)}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn-primary"
                  disabled={skillSaving}
                  style={{ display: 'inline-flex', alignItems: 'center', gap: '0.45rem' }}
                >
                  {skillSaving && <Loader2 size={15} className="admin-spin" />}
                  <span>{editingSkillId ? 'Update Skill' : 'Add Skill'}</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal: Create / Edit Experience */}
      {expModalOpen && (
        <div
          className="admin-modal-backdrop"
          role="dialog"
          aria-modal="true"
          aria-labelledby="exp-modal-title"
          onClick={(e) => {
            if (e.target === e.currentTarget) setExpModalOpen(false);
          }}
        >
          <div className="admin-modal">
            <div className="admin-modal-head">
              <h2 id="exp-modal-title" className="admin-modal-title">
                {editingExpId ? 'Edit Experience' : 'Add Experience'}
              </h2>
              <button
                type="button"
                className="admin-modal-close"
                onClick={() => setExpModalOpen(false)}
                aria-label="Close modal"
              >
                <X size={18} />
              </button>
            </div>

            <form onSubmit={handleExpSave}>
              <div className="admin-form-grid">
                <label className="admin-field">
                  <span className="admin-label">Role *</span>
                  <input
                    className="input-field"
                    value={expForm.role}
                    onChange={(e) => setExpForm({ ...expForm, role: e.target.value })}
                    placeholder="Full Stack Developer"
                    required
                  />
                </label>

                <label className="admin-field">
                  <span className="admin-label">Company *</span>
                  <input
                    className="input-field"
                    value={expForm.company}
                    onChange={(e) => setExpForm({ ...expForm, company: e.target.value })}
                    placeholder="Company name"
                    required
                  />
                </label>

                <label className="admin-field">
                  <span className="admin-label">Period *</span>
                  <input
                    className="input-field"
                    value={expForm.period}
                    onChange={(e) => setExpForm({ ...expForm, period: e.target.value })}
                    placeholder="Aug 2024 – Oct 2024"
                    required
                  />
                </label>

                <label className="admin-field">
                  <span className="admin-label">Location</span>
                  <input
                    className="input-field"
                    value={expForm.location}
                    onChange={(e) => setExpForm({ ...expForm, location: e.target.value })}
                    placeholder="Erode, Tamil Nadu"
                  />
                </label>

                <label className="admin-field is-full">
                  <span className="admin-label">Description *</span>
                  <textarea
                    className="input-field admin-textarea"
                    value={expForm.description}
                    onChange={(e) => setExpForm({ ...expForm, description: e.target.value })}
                    placeholder="Overview of your responsibilities and ownership…"
                    required
                  />
                </label>

                <label className="admin-field is-full">
                  <span className="admin-label">Highlights (one per line)</span>
                  <textarea
                    className="input-field admin-textarea admin-textarea--tall"
                    value={expForm.highlights}
                    onChange={(e) => setExpForm({ ...expForm, highlights: e.target.value })}
                    placeholder="Cut API latency by 60%&#10;Shipped AI assistant used by 20k+ users"
                  />
                </label>

                <label className="admin-field">
                  <span className="admin-label">Display Order</span>
                  <input
                    type="number"
                    className="input-field"
                    value={expForm.display_order}
                    onChange={(e) => setExpForm({ ...expForm, display_order: e.target.value })}
                  />
                </label>
              </div>

              <div className="admin-form-footer">
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => setExpModalOpen(false)}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn-primary"
                  disabled={expSaving}
                  style={{ display: 'inline-flex', alignItems: 'center', gap: '0.45rem' }}
                >
                  {expSaving && <Loader2 size={15} className="admin-spin" />}
                  <span>{editingExpId ? 'Update Experience' : 'Add Experience'}</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal: Create / Edit Education */}
      {eduModalOpen && (
        <div
          className="admin-modal-backdrop"
          role="dialog"
          aria-modal="true"
          aria-labelledby="edu-modal-title"
          onClick={(e) => {
            if (e.target === e.currentTarget) setEduModalOpen(false);
          }}
        >
          <div className="admin-modal">
            <div className="admin-modal-head">
              <h2 id="edu-modal-title" className="admin-modal-title">
                {editingEduId ? 'Edit Education' : 'Add Education'}
              </h2>
              <button
                type="button"
                className="admin-modal-close"
                onClick={() => setEduModalOpen(false)}
                aria-label="Close modal"
              >
                <X size={18} />
              </button>
            </div>

            <form onSubmit={handleEduSave}>
              <div className="admin-form-grid">
                <label className="admin-field is-full">
                  <span className="admin-label">Degree *</span>
                  <input
                    className="input-field"
                    value={eduForm.degree}
                    onChange={(e) => setEduForm({ ...eduForm, degree: e.target.value })}
                    placeholder="MCA (Master of Computer Application)"
                    required
                  />
                </label>

                <label className="admin-field is-full">
                  <span className="admin-label">Institution *</span>
                  <input
                    className="input-field"
                    value={eduForm.institution}
                    onChange={(e) => setEduForm({ ...eduForm, institution: e.target.value })}
                    placeholder="College / University name"
                    required
                  />
                </label>

                <label className="admin-field">
                  <span className="admin-label">Period *</span>
                  <input
                    className="input-field"
                    value={eduForm.period}
                    onChange={(e) => setEduForm({ ...eduForm, period: e.target.value })}
                    placeholder="2021–2023"
                    required
                  />
                </label>

                <label className="admin-field">
                  <span className="admin-label">Score / CGPA</span>
                  <input
                    className="input-field"
                    value={eduForm.score}
                    onChange={(e) => setEduForm({ ...eduForm, score: e.target.value })}
                    placeholder="80.10%"
                  />
                </label>

                <label className="admin-field is-full">
                  <span className="admin-label">Highlights (one per line)</span>
                  <textarea
                    className="input-field admin-textarea"
                    value={eduForm.highlights}
                    onChange={(e) => setEduForm({ ...eduForm, highlights: e.target.value })}
                    placeholder="Relevant coursework, honors, or capstone notes…"
                  />
                </label>

                <label className="admin-field">
                  <span className="admin-label">Display Order</span>
                  <input
                    type="number"
                    className="input-field"
                    value={eduForm.display_order}
                    onChange={(e) => setEduForm({ ...eduForm, display_order: e.target.value })}
                  />
                </label>
              </div>

              <div className="admin-form-footer">
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => setEduModalOpen(false)}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn-primary"
                  disabled={eduSaving}
                  style={{ display: 'inline-flex', alignItems: 'center', gap: '0.45rem' }}
                >
                  {eduSaving && <Loader2 size={15} className="admin-spin" />}
                  <span>{editingEduId ? 'Update Education' : 'Add Education'}</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal: Create / Edit Certification */}
      {certModalOpen && (
        <div
          className="admin-modal-backdrop"
          role="dialog"
          aria-modal="true"
          aria-labelledby="cert-modal-title"
          onClick={(e) => {
            if (e.target === e.currentTarget) setCertModalOpen(false);
          }}
        >
          <div className="admin-modal admin-modal--sm">
            <div className="admin-modal-head">
              <h2 id="cert-modal-title" className="admin-modal-title">
                {editingCertId ? 'Edit Certification' : 'Add Certification'}
              </h2>
              <button
                type="button"
                className="admin-modal-close"
                onClick={() => setCertModalOpen(false)}
                aria-label="Close modal"
              >
                <X size={18} />
              </button>
            </div>

            <form onSubmit={handleCertSave}>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                <label className="admin-field">
                  <span className="admin-label">Title *</span>
                  <input
                    className="input-field"
                    value={certForm.title}
                    onChange={(e) => setCertForm({ ...certForm, title: e.target.value })}
                    placeholder="Certification title"
                    required
                  />
                </label>

                <label className="admin-field">
                  <span className="admin-label">Issuer *</span>
                  <input
                    className="input-field"
                    value={certForm.issuer}
                    onChange={(e) => setCertForm({ ...certForm, issuer: e.target.value })}
                    placeholder="e.g. GUVI"
                    required
                  />
                </label>

                <div className="admin-form-grid">
                  <label className="admin-field">
                    <span className="admin-label">Date / Period</span>
                    <input
                      className="input-field"
                      value={certForm.date_label}
                      onChange={(e) => setCertForm({ ...certForm, date_label: e.target.value })}
                      placeholder="Mar–Jun 2025"
                    />
                  </label>
                  <label className="admin-field">
                    <span className="admin-label">Display Order</span>
                    <input
                      type="number"
                      className="input-field"
                      value={certForm.display_order}
                      onChange={(e) =>
                        setCertForm({ ...certForm, display_order: e.target.value })
                      }
                    />
                  </label>
                </div>

                <label className="admin-field">
                  <span className="admin-label">Credential URL (optional)</span>
                  <input
                    className="input-field"
                    value={certForm.credential_url}
                    onChange={(e) => setCertForm({ ...certForm, credential_url: e.target.value })}
                    placeholder="https://..."
                  />
                </label>
              </div>

              <div className="admin-form-footer">
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => setCertModalOpen(false)}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn-primary"
                  disabled={certSaving}
                  style={{ display: 'inline-flex', alignItems: 'center', gap: '0.45rem' }}
                >
                  {certSaving && <Loader2 size={15} className="admin-spin" />}
                  <span>{editingCertId ? 'Update Certification' : 'Add Certification'}</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal: In-App Reply Composer */}
      {replyTarget && (
        <div
          className="admin-modal-backdrop"
          role="dialog"
          aria-modal="true"
          aria-labelledby="reply-modal-title"
          onClick={(e) => {
            if (e.target === e.currentTarget && !replySending) setReplyTarget(null);
          }}
        >
          <div className="admin-modal">
            <div className="admin-modal-head">
              <h2 id="reply-modal-title" className="admin-modal-title">
                Reply to {replyTarget.name}
              </h2>
              <button
                type="button"
                className="admin-modal-close"
                disabled={replySending}
                onClick={() => setReplyTarget(null)}
                aria-label="Close reply composer"
              >
                <X size={18} />
              </button>
            </div>

            <div className="admin-reply-meta-bar">
              <div className="admin-reply-recipient">
                <strong>{replyTarget.name}</strong>
                <span>
                  {replyTarget.email} · {replyTarget.subject || '(No subject)'}
                </span>
              </div>
              <span
                className={`admin-smtp-pill ${
                  stats.smtp_configured ? 'is-ready' : 'is-save-only'
                }`}
              >
                {stats.smtp_configured
                  ? 'SMTP Ready'
                  : 'Save-Only · Gmail & Copy available'}
              </span>
            </div>

            <blockquote className="admin-reply-quote">
              <span className="admin-reply-quote-label">Original message</span>
              {replyTarget.message}
            </blockquote>

            {/* Draft with AI bar */}
            <div className="admin-ai-box">
              <div className="admin-ai-box-head">
                <span className="admin-ai-box-title">
                  <Sparkles size={16} />
                  Draft with AI
                </span>
                {replyAiBadge && (
                  <span
                    className={`admin-badge-demo ${
                      replyAiBadge.demo_mode ? 'is-demo' : 'is-live'
                    }`}
                  >
                    {String(replyAiBadge.provider).toUpperCase()} ·{' '}
                    {replyAiBadge.demo_mode ? 'Demo' : 'Live'}
                  </span>
                )}
              </div>
              <div className="admin-form-grid">
                <label className="admin-field">
                  <span className="admin-label">Tone</span>
                  <select
                    className="input-field"
                    value={replyTone}
                    onChange={(e) => setReplyTone(e.target.value)}
                  >
                    <option value="professional">Professional</option>
                    <option value="friendly">Friendly</option>
                    <option value="concise">Concise</option>
                  </select>
                </label>
                <label className="admin-field">
                  <span className="admin-label">Key Points / Notes (optional)</span>
                  <input
                    className="input-field"
                    value={replyAiNotes}
                    onChange={(e) => setReplyAiNotes(e.target.value)}
                    placeholder="e.g. Available for a call this week"
                  />
                </label>
              </div>
              <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
                <button
                  type="button"
                  className="btn-secondary"
                  disabled={replyAiLoading}
                  onClick={handleDraftReplyAI}
                  style={{ display: 'inline-flex', alignItems: 'center', gap: '0.45rem' }}
                >
                  {replyAiLoading ? (
                    <Loader2 size={15} className="admin-spin" />
                  ) : (
                    <Sparkles size={15} />
                  )}
                  <span>{replyAiLoading ? 'Drafting…' : 'Draft with AI'}</span>
                </button>
              </div>
            </div>

            <form onSubmit={handleReplySubmit}>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                <label className="admin-field">
                  <span className="admin-label">Reply Subject *</span>
                  <input
                    className="input-field"
                    value={replySubject}
                    onChange={(e) => setReplySubject(e.target.value)}
                    placeholder="Re: Portfolio Inquiry"
                    required
                  />
                </label>

                <label className="admin-field">
                  <span className="admin-label">Reply Body *</span>
                  <textarea
                    className="input-field admin-textarea admin-textarea--tall"
                    style={{ minHeight: '165px' }}
                    value={replyBody}
                    onChange={(e) => setReplyBody(e.target.value)}
                    placeholder="Write your reply here or click Draft with AI above…"
                    required
                  />
                </label>
              </div>

              <div className="admin-form-footer">
                <div className="admin-reply-utilities">
                  <button
                    type="button"
                    className="admin-icon-btn"
                    onClick={() => handleCopyText(replyTarget.email, 'reply-email', 'Email copied.')}
                  >
                    {copiedKey === 'reply-email' ? <Check size={13} /> : <Copy size={13} />}
                    <span>Copy Email</span>
                  </button>
                  <button
                    type="button"
                    className="admin-icon-btn"
                    onClick={() =>
                      handleCopyText(
                        replyBody.trim() ? `Subject: ${replySubject}\n\n${replyBody}` : '',
                        'reply-body',
                        'Reply copied.',
                      )
                    }
                  >
                    {copiedKey === 'reply-body' ? <Check size={13} /> : <Copy size={13} />}
                    <span>Copy Reply</span>
                  </button>
                  {replyTarget.email && (
                    <>
                      <a
                        href={`https://mail.google.com/mail/?view=cm&fs=1&to=${encodeURIComponent(
                          replyTarget.email,
                        )}&su=${encodeURIComponent(replySubject)}&body=${encodeURIComponent(
                          replyBody,
                        )}`}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="admin-icon-btn"
                        style={{ textDecoration: 'none' }}
                      >
                        <ExternalLink size={13} />
                        <span>Open in Gmail</span>
                      </a>
                      <a
                        href={`mailto:${replyTarget.email.trim()}?subject=${encodeURIComponent(
                          replySubject,
                        )}&body=${encodeURIComponent(replyBody)}`}
                        className="admin-icon-btn"
                        style={{ textDecoration: 'none' }}
                      >
                        <Mail size={13} />
                        <span>Mail App</span>
                      </a>
                    </>
                  )}
                </div>

                <button
                  type="button"
                  className="btn-secondary"
                  disabled={replySending}
                  onClick={() => setReplyTarget(null)}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn-primary"
                  disabled={replySending}
                  style={{ display: 'inline-flex', alignItems: 'center', gap: '0.45rem' }}
                >
                  {replySending ? <Loader2 size={15} className="admin-spin" /> : <Send size={15} />}
                  <span>{replySending ? 'Saving…' : 'Send & Save Reply'}</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal: Confirm Delete */}
      {confirmTarget && (
        <div
          className="admin-modal-backdrop"
          role="alertdialog"
          aria-modal="true"
          aria-labelledby="confirm-delete-title"
          onClick={(e) => {
            if (e.target === e.currentTarget && !confirmLoading) setConfirmTarget(null);
          }}
        >
          <div className="admin-modal admin-modal--sm">
            <div className="admin-modal-head">
              <h2 id="confirm-delete-title" className="admin-modal-title">
                Confirm Deletion
              </h2>
              <button
                type="button"
                className="admin-modal-close"
                disabled={confirmLoading}
                onClick={() => setConfirmTarget(null)}
                aria-label="Cancel deletion"
              >
                <X size={18} />
              </button>
            </div>
            <p style={{ margin: 0, color: 'var(--text-secondary)', lineHeight: 1.55, fontSize: '0.93rem' }}>
              Are you sure you want to permanently delete{' '}
              <strong style={{ color: 'var(--text-primary)' }}>{confirmTarget.label}</strong>? This
              action cannot be undone.
            </p>
            <div className="admin-form-footer">
              <button
                type="button"
                className="btn-secondary"
                disabled={confirmLoading}
                onClick={() => setConfirmTarget(null)}
              >
                Cancel
              </button>
              <button
                type="button"
                className="btn-danger"
                disabled={confirmLoading}
                onClick={handleConfirmDelete}
                style={{ display: 'inline-flex', alignItems: 'center', gap: '0.45rem' }}
              >
                {confirmLoading ? <Loader2 size={15} className="admin-spin" /> : <Trash2 size={15} />}
                <span>{confirmLoading ? 'Deleting…' : 'Delete'}</span>
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Toast Notifications */}
      {toasts.length > 0 && (
        <div className="admin-toast-stack" role="status" aria-live="polite">
          {toasts.map((toast) => (
            <div key={toast.id} className={`admin-toast admin-toast--${toast.type}`}>
              {toast.type === 'error' ? (
                <AlertCircle size={17} />
              ) : toast.type === 'info' ? (
                <Info size={17} />
              ) : (
                <CheckCircle2 size={17} />
              )}
              <span className="admin-toast-msg">{toast.message}</span>
              <button
                type="button"
                className="admin-toast-close"
                onClick={() => dismissToast(toast.id)}
                aria-label="Dismiss notification"
              >
                <X size={15} />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
