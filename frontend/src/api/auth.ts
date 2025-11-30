/**
 * 认证相关API
 */
import { post, get } from './client'

export interface LoginRequest {
  username: string // 后端使用OAuth2PasswordRequestForm，字段名是username
  password: string
}

export interface TokenResponse {
  access_token: string
  token_type: string
}

export interface UserInfo {
  id: string
  email: string
  role: 'admin' | 'user'
}

// 登录（使用form-data格式，符合OAuth2PasswordRequestForm）
export async function login(email: string, password: string): Promise<TokenResponse> {
  const formData = new FormData()
  formData.append('username', email) // OAuth2PasswordRequestForm使用username字段
  formData.append('password', password)

  const response = await fetch('/api/auth/login', {
    method: 'POST',
    body: formData,
    credentials: 'include',
  })

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: '登录失败' }))
    throw new Error(error.detail || '登录失败')
  }

  return response.json()
}

// 获取当前用户信息
export async function getCurrentUser(): Promise<UserInfo> {
  return get<UserInfo>('/auth/me')
}

