const BASE_URL = (import.meta.env.VITE_API_URL || '').replace(/\/+$/, '');
const TOKEN_KEY = 'portfolio_admin_token';

export function getToken() {
  try {
    return window.localStorage.getItem(TOKEN_KEY) || '';
  } catch {
    return '';
  }
}

export function setToken(token) {
  try {
    if (token) {
      window.localStorage.setItem(TOKEN_KEY, token);
    } else {
      window.localStorage.removeItem(TOKEN_KEY);
    }
  } catch {
    // Ignore storage quota/privacy mode failures
  }
}

export function clearToken() {
  setToken('');
}

function extractErrorMessage(payload, fallback) {
  if (!payload) return fallback;
  if (typeof payload === 'string') return payload;
  if (typeof payload.detail === 'string') return payload.detail;
  if (Array.isArray(payload.detail) && payload.detail.length > 0) {
    return payload.detail
      .map((item) => {
        const loc = Array.isArray(item.loc) ? item.loc.slice(1).join('.') : '';
        return loc ? `${loc}: ${item.msg}` : item.msg;
      })
      .join('; ');
  }
  if (typeof payload.message === 'string') return payload.message;
  return fallback;
}

async function request(path, { method = 'GET', body, auth = false, signal } = {}) {
  const headers = {
    Accept: 'application/json',
  };

  if (body !== undefined) {
    headers['Content-Type'] = 'application/json';
  }

  if (auth) {
    const token = getToken();
    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }
  }

  const response = await fetch(`${BASE_URL}${path}`, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
    signal,
  });

  const contentType = response.headers.get('content-type') || '';
  let data = null;
  if (contentType.includes('application/json')) {
    data = await response.json().catch(() => null);
  } else {
    const text = await response.text().catch(() => '');
    data = text || null;
  }

  if (!response.ok) {
    const error = new Error(
      extractErrorMessage(data, `Request failed with status ${response.status}`)
    );
    error.status = response.status;
    error.data = data;
    throw error;
  }

  return data;
}

// Public endpoints
export function getHealth() {
  return request('/health');
}

export function getPortfolio() {
  return request('/api/portfolio');
}

export function submitContact(data) {
  return request('/api/contact', { method: 'POST', body: data });
}

// Auth endpoints
export function login(email, password) {
  return request('/api/auth/login', {
    method: 'POST',
    body: { email, password },
  });
}

export function getMe() {
  return request('/api/auth/me', { auth: true });
}

// Admin endpoints (JWT Bearer)
export function getAdminStats() {
  return request('/api/admin/stats', { auth: true });
}

export function updateProfile(data) {
  return request('/api/admin/profile', { method: 'PUT', body: data, auth: true });
}

export function createProject(data) {
  return request('/api/admin/projects', { method: 'POST', body: data, auth: true });
}

export function updateProject(id, data) {
  return request(`/api/admin/projects/${id}`, { method: 'PUT', body: data, auth: true });
}

export function deleteProject(id) {
  return request(`/api/admin/projects/${id}`, { method: 'DELETE', auth: true });
}

export function createSkill(data) {
  return request('/api/admin/skills', { method: 'POST', body: data, auth: true });
}

export function updateSkill(id, data) {
  return request(`/api/admin/skills/${id}`, { method: 'PUT', body: data, auth: true });
}

export function deleteSkill(id) {
  return request(`/api/admin/skills/${id}`, { method: 'DELETE', auth: true });
}

export function createExperience(data) {
  return request('/api/admin/experience', { method: 'POST', body: data, auth: true });
}

export function updateExperience(id, data) {
  return request(`/api/admin/experience/${id}`, { method: 'PUT', body: data, auth: true });
}

export function deleteExperience(id) {
  return request(`/api/admin/experience/${id}`, { method: 'DELETE', auth: true });
}

export function createEducation(data) {
  return request('/api/admin/education', { method: 'POST', body: data, auth: true });
}

export function updateEducation(id, data) {
  return request(`/api/admin/education/${id}`, { method: 'PUT', body: data, auth: true });
}

export function deleteEducation(id) {
  return request(`/api/admin/education/${id}`, { method: 'DELETE', auth: true });
}

export function createCertification(data) {
  return request('/api/admin/certifications', { method: 'POST', body: data, auth: true });
}

export function updateCertification(id, data) {
  return request(`/api/admin/certifications/${id}`, { method: 'PUT', body: data, auth: true });
}

export function deleteCertification(id) {
  return request(`/api/admin/certifications/${id}`, { method: 'DELETE', auth: true });
}

export function getMessages() {
  return request('/api/admin/messages', { auth: true });
}

export function markMessageRead(id, is_read) {
  return request(`/api/admin/messages/${id}`, {
    method: 'PATCH',
    body: { is_read },
    auth: true,
  });
}

export function deleteMessage(id) {
  return request(`/api/admin/messages/${id}`, { method: 'DELETE', auth: true });
}

export function replyToMessage(id, payload) {
  return request(`/api/admin/messages/${id}/reply`, {
    method: 'POST',
    body: payload,
    auth: true,
  });
}

export function getAILogs() {
  return request('/api/admin/ai-logs', { auth: true });
}

// AI endpoints
export function getAIStatus() {
  return request('/api/ai/status');
}

export function sendChatMessage(payload) {
  return request('/api/ai/chat', { method: 'POST', body: payload });
}

export function explainCode(payload) {
  return request('/api/ai/tools/code-explain', { method: 'POST', body: payload });
}

export function matchResume(payload) {
  return request('/api/ai/tools/resume-match', { method: 'POST', body: payload });
}

export function enhancePrompt(payload) {
  return request('/api/ai/tools/prompt-enhance', { method: 'POST', body: payload });
}

export function generateProjectWithAI(payload) {
  return request('/api/admin/ai/generate-project', {
    method: 'POST',
    body: payload,
    auth: true,
  });
}

export function draftMessageReply(payload) {
  return request('/api/admin/ai/draft-reply', {
    method: 'POST',
    body: payload,
    auth: true,
  });
}
