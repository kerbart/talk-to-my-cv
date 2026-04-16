const BASE = '/api'

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })
  if (res.status === 204) return null
  if (!res.ok) throw new Error(`API ${res.status}: ${await res.text()}`)
  return res.json()
}

export const api = {
  // Profile
  getProfile: () => request('/profile'),
  updateProfile: (data) => request('/profile', { method: 'PUT', body: JSON.stringify(data) }),

  // Skills
  getSkillCategories: () => request('/skills/categories'),
  createSkillCategory: (data) => request('/skills/categories', { method: 'POST', body: JSON.stringify(data) }),
  updateSkillCategory: (id, data) => request(`/skills/categories/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteSkillCategory: (id) => request(`/skills/categories/${id}`, { method: 'DELETE' }),
  createSkill: (catId, data) => request(`/skills/categories/${catId}/skills`, { method: 'POST', body: JSON.stringify(data) }),
  updateSkill: (id, data) => request(`/skills/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteSkill: (id) => request(`/skills/${id}`, { method: 'DELETE' }),

  // Education
  getEducation: () => request('/education'),
  createEducation: (data) => request('/education', { method: 'POST', body: JSON.stringify(data) }),
  updateEducation: (id, data) => request(`/education/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteEducation: (id) => request(`/education/${id}`, { method: 'DELETE' }),

  // Experiences
  getExperiences: () => request('/experiences'),
  getExperience: (id) => request(`/experiences/${id}`),
  createExperience: (data) => request('/experiences', { method: 'POST', body: JSON.stringify(data) }),
  updateExperience: (id, data) => request(`/experiences/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteExperience: (id) => request(`/experiences/${id}`, { method: 'DELETE' }),

  // Projects
  getProjects: () => request('/projects'),
  getProject: (id) => request(`/projects/${id}`),
  createProject: (data) => request('/projects', { method: 'POST', body: JSON.stringify(data) }),
  updateProject: (id, data) => request(`/projects/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteProject: (id) => request(`/projects/${id}`, { method: 'DELETE' }),

  // Export
  exportCV: () => request('/experiences/export/full'),

  // Chat Logs
  getChatSessions: () => request('/chat-logs/sessions'),
  getChatSession: (id) => request(`/chat-logs/sessions/${id}`),
  deleteChatSession: (id) => request(`/chat-logs/sessions/${id}`, { method: 'DELETE' }),
}
