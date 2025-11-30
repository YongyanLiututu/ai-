import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from '@/store/auth-store'
import { useEffect } from 'react'

// Layouts
import MainLayout from '@/layouts/MainLayout'

// Pages
import LoginPage from '@/pages/login/LoginPage'
import UserUploadPage from '@/pages/user/upload/UserUploadPage'
import UserProgressPage from '@/pages/user/progress/UserProgressPage'
import UserReportPage from '@/pages/user/report/UserReportPage'
import UserHistoryPage from '@/pages/user/history/UserHistoryPage'
import AdminKBPage from '@/pages/admin/kb/AdminKBPage'
import AdminRulesPage from '@/pages/admin/rules/AdminRulesPage'

// 受保护的路由组件
function ProtectedRoute({ children, requireAdmin = false }: { children: React.ReactNode; requireAdmin?: boolean }) {
  const { user, isAuthenticated, isLoading, fetchUser } = useAuthStore()

  useEffect(() => {
    if (!isAuthenticated && !isLoading) {
      fetchUser()
    }
  }, [isAuthenticated, isLoading, fetchUser])

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto"></div>
          <p className="mt-4 text-muted-foreground">加载中...</p>
        </div>
      </div>
    )
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  if (requireAdmin && user?.role !== 'admin') {
    return <Navigate to="/user/upload" replace />
  }

  return <>{children}</>
}

function App() {
  return (
    <Routes>
      {/* 登录页 */}
      <Route path="/login" element={<LoginPage />} />

      {/* 用户路由 */}
      <Route
        path="/user"
        element={
          <ProtectedRoute>
            <MainLayout />
          </ProtectedRoute>
        }
      >
        <Route path="upload" element={<UserUploadPage />} />
        <Route path="progress/:taskId" element={<UserProgressPage />} />
        <Route path="report/:docId" element={<UserReportPage />} />
        <Route path="history" element={<UserHistoryPage />} />
      </Route>

      {/* 管理员路由 */}
      <Route
        path="/admin"
        element={
          <ProtectedRoute requireAdmin>
            <MainLayout />
          </ProtectedRoute>
        }
      >
        <Route path="kb" element={<AdminKBPage />} />
        <Route path="rules" element={<AdminRulesPage />} />
      </Route>

      {/* 默认重定向 */}
      <Route path="/" element={<Navigate to="/login" replace />} />
      <Route path="*" element={<Navigate to="/login" replace />} />
    </Routes>
  )
}

export default App

