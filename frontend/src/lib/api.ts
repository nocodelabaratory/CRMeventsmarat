const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1'

interface APIResponse<T> {
  success: boolean
  data?: T
  message?: string
}

async function fetchAPI<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<APIResponse<T>> {
  const token = localStorage.getItem('token')
  
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
    ...options.headers,
  }

  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }

  const response = await fetch(`${API_URL}${endpoint}`, {
    ...options,
    headers,
  })

  const data = await response.json()
  return data as APIResponse<T>
}

export const api = {
  // Auth
  login: async (email: string, password: string) => {
    const formData = new URLSearchParams()
    formData.append('username', email)
    formData.append('password', password)

    const response = await fetch(`${API_URL}/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
      body: formData,
    })
    return response.json()
  },

  getMe: async () => fetchAPI('/auth/me'),

  // Leads
  getLeads: async (statusFilter?: string) => {
    const params = statusFilter ? `?status_filter=${statusFilter}` : ''
    return fetchAPI(`/leads${params}`)
  },

  getLead: async (id: number) => fetchAPI(`/leads/${id}`),

  createLead: async (data: { client_name: string; contact_info?: Record<string, any>; source?: string }) =>
    fetchAPI('/leads', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  updateLead: async (id: number, data: Record<string, any>) =>
    fetchAPI(`/leads/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),

  deleteLead: async (id: number) =>
    fetchAPI(`/leads/${id}`, { method: 'DELETE' }),

  // Projects
  getProjects: async (statusFilter?: string) => {
    const params = statusFilter ? `?status_filter=${statusFilter}` : ''
    return fetchAPI(`/projects${params}`)
  },

  getProject: async (id: number) => fetchAPI(`/projects/${id}`),

  createProject: async (data: Record<string, any>) =>
    fetchAPI('/projects', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  updateProject: async (id: number, data: Record<string, any>) =>
    fetchAPI(`/projects/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),

  deleteProject: async (id: number) =>
    fetchAPI(`/projects/${id}`, { method: 'DELETE' }),

  // Tasks
  getTasks: async (projectId: number) => fetchAPI(`/projects/${projectId}/tasks`),

  createTask: async (projectId: number, data: Record<string, any>) =>
    fetchAPI(`/projects/${projectId}/tasks`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  updateTask: async (projectId: number, taskId: number, data: Record<string, any>) =>
    fetchAPI(`/projects/${projectId}/tasks/${taskId}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),

  deleteTask: async (projectId: number, taskId: number) =>
    fetchAPI(`/projects/${projectId}/tasks/${taskId}`, { method: 'DELETE' }),

  // Inventory
  getInventory: async (itemType?: string, search?: string) => {
    const params = new URLSearchParams()
    if (itemType) params.append('item_type', itemType)
    if (search) params.append('search', search)
    return fetchAPI(`/inventory/items?${params}`)
  },

  checkAvailability: async (itemId: number, dateStart: string, dateEnd: string, quantity: number) =>
    fetchAPI('/inventory/check-availability', {
      method: 'POST',
      body: JSON.stringify({ item_id: itemId, date_start: dateStart, date_end: dateEnd, quantity }),
    }),

  // Estimates
  getEstimates: async (projectId: number) => fetchAPI(`/inventory/projects/${projectId}/estimates`),

  createEstimate: async (data: Record<string, any>) =>
    fetchAPI('/inventory/estimates', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  // Dashboard
  getDashboard: async (startDate?: string, endDate?: string) => {
    const params = new URLSearchParams()
    if (startDate) params.append('start_date', startDate)
    if (endDate) params.append('end_date', endDate)
    return fetchAPI(`/dashboard/overview?${params}`)
  },

  getOverdueTasks: async () => fetchAPI('/dashboard/tasks-overdue'),

  getUpcomingTasks: async (days: number = 7) => fetchAPI(`/dashboard/tasks-upcoming?days=${days}`),
}
