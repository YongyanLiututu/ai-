/**
 * API客户端：封装fetch请求，自动处理认证token
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

// 从localStorage获取token
function getToken(): string | null {
  return localStorage.getItem('token')
}

// 设置token
export function setToken(token: string) {
  localStorage.setItem('token', token)
}

// 清除token
export function clearToken() {
  localStorage.removeItem('token')
}

// 创建fetch请求
async function fetchAPI(
  endpoint: string,
  options: RequestInit = {}
): Promise<Response> {
  const token = getToken()
  
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
    ...options.headers,
  }

  // 如果有token，添加到Authorization header
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers,
    credentials: 'include', // 支持cookie
  })

  // 如果401未授权，清除token并跳转登录
  if (response.status === 401) {
    clearToken()
    window.location.href = '/login'
    throw new Error('Unauthorized')
  }

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: '请求失败' }))
    throw new Error(error.detail || `HTTP error! status: ${response.status}`)
  }

  return response
}

// GET请求
export async function get<T>(endpoint: string): Promise<T> {
  const response = await fetchAPI(endpoint, { method: 'GET' })
  return response.json()
}

// POST请求
export async function post<T>(
  endpoint: string,
  data?: unknown
): Promise<T> {
  const response = await fetchAPI(endpoint, {
    method: 'POST',
    body: data ? JSON.stringify(data) : undefined,
  })
  return response.json()
}

// POST FormData（用于文件上传）
export async function postFormData<T>(
  endpoint: string,
  formData: FormData
): Promise<T> {
  const token = getToken()
  const headers: HeadersInit = {}
  
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    method: 'POST',
    headers,
    body: formData,
    credentials: 'include',
  })

  if (response.status === 401) {
    clearToken()
    window.location.href = '/login'
    throw new Error('Unauthorized')
  }

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: '请求失败' }))
    throw new Error(error.detail || `HTTP error! status: ${response.status}`)
  }

  return response.json()
}

// PUT请求
export async function put<T>(
  endpoint: string,
  data?: unknown
): Promise<T> {
  const response = await fetchAPI(endpoint, {
    method: 'PUT',
    body: data ? JSON.stringify(data) : undefined,
  })
  return response.json()
}

// DELETE请求
export async function del<T>(endpoint: string): Promise<T> {
  const response = await fetchAPI(endpoint, { method: 'DELETE' })
  return response.json()
}

