/**
 * 认证状态管理（Zustand）
 */
import { create } from 'zustand'
import { UserInfo } from '@/api/auth'
import { getCurrentUser } from '@/api/auth'
import { setToken, clearToken } from '@/api/client'

interface AuthState {
  user: UserInfo | null
  isAuthenticated: boolean
  isLoading: boolean
  setUser: (user: UserInfo | null) => void
  setToken: (token: string) => void
  logout: () => void
  fetchUser: () => Promise<void>
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isAuthenticated: false,
  isLoading: false,
  
  setUser: (user) => set({ user, isAuthenticated: !!user }),
  
  setToken: (token) => {
    setToken(token)
    // Token设置后，尝试获取用户信息
    set({ isLoading: true })
    getCurrentUser()
      .then((user) => set({ user, isAuthenticated: true, isLoading: false }))
      .catch(() => {
        clearToken()
        set({ user: null, isAuthenticated: false, isLoading: false })
      })
  },
  
  logout: () => {
    clearToken()
    set({ user: null, isAuthenticated: false })
  },
  
  fetchUser: async () => {
    set({ isLoading: true })
    try {
      const user = await getCurrentUser()
      set({ user, isAuthenticated: true, isLoading: false })
    } catch {
      clearToken()
      set({ user: null, isAuthenticated: false, isLoading: false })
    }
  },
}))

