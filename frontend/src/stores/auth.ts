  const isInitialized = ref(false)

  const isAuthenticated = computed(() => !!user.value && !!accessToken.value)
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi, type User } from '@/services/auth'
import { ElMessage } from 'element-plus'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const accessToken = ref<string | null>(null)
  const refreshToken = ref<string | null>(null)
  const isInitialized = ref(false)

  const isAuthenticated = computed(() => !!user.value && !!accessToken.value)

  // 初始化认证状态
  const initializeAuth = async () => {
    const token = localStorage.getItem('access_token')
    const refresh = localStorage.getItem('refresh_token')
    
    if (token && refresh) {
      accessToken.value = token
      refreshToken.value = refresh
      try {
        await fetchProfile()
      } catch (error) {
        clearAuth()
      }
    }
    isInitialized.value = true
  }

  // 登录
  const login = async (username: string, password: string) => {
    try {
      const response = await authApi.login({ username, password })
      const { user: userData, tokens } = response.data
      
      user.value = userData
      accessToken.value = tokens.access
      refreshToken.value = tokens.refresh
      
      localStorage.setItem('access_token', tokens.access)
      localStorage.setItem('refresh_token', tokens.refresh)
      
      isInitialized.value = true
      ElMessage.success('登录成功')
      return true
    } catch (error) {
      ElMessage.error('登录失败，请检查用户名和密码')
      return false
    }
  }

  // 注册
  const register = async (username: string, email: string) => {
    try {
      const response = await authApi.register({
        username,
        email
      })
      // 注册成功后不自动登录，让用户使用邮件中的密码登录
      ElMessage.success('注册成功！初始密码已发送到您的邮箱')
      return true
    } catch (error: any) {
      // 处理 DRF 验证错误格式
      let message = '注册失败，请检查输入信息'
      
      if (error.response?.data) {
        const data = error.response.data
        
        // 优先使用后端自定义的 error 字段
        if (data.error) {
          message = data.error
        }
        // 如果是字段验证错误 { "email": ["错误信息"], "username": ["错误信息"] }
        else if (data.email) {
          message = Array.isArray(data.email) ? data.email[0] : data.email
        } else if (data.username) {
          message = Array.isArray(data.username) ? data.username[0] : data.username
        } else if (data.message) {
          message = data.message
        } else if (data.detail) {
          message = data.detail
        } else if (typeof data === 'string') {
          message = data
        }
      }
      ElMessage.error(message)
      return false
    }
  }

  // 登出
  const logout = async () => {
    try {
      if (refreshToken.value) {
        await authApi.logout(refreshToken.value)
      }
    } catch (error) {
      console.error('Logout error:', error)
    } finally {
      clearAuth()
      ElMessage.success('已退出登录')
    }
  }

  // 获取用户信息
  const fetchProfile = async () => {
    try {
      const response = await authApi.getProfile()
      user.value = response.data
    } catch (error) {
      throw error
    }
  }

  // 更新用户信息
  const updateProfile = async (data: Partial<User>) => {
    try {
      const response = await authApi.updateProfile(data)
      user.value = response.data
      ElMessage.success('更新成功')
      return true
    } catch (error) {
      ElMessage.error('更新失败')
      return false
    }
  }

  // 清除认证信息
  const clearAuth = () => {
    user.value = null
    accessToken.value = null
    refreshToken.value = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
  }

  return {
    user,
    isAuthenticated,
    isInitialized,
    initializeAuth,
    login,
    register,
    logout,
    fetchProfile,
    updateProfile
  }
})
