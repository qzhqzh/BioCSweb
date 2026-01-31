import { api } from './api'

export interface User {
  id: number
  username: string
  email: string
  avatar?: string
  bio?: string
  created_at: string
}

export interface LoginRequest {
  username: string
  password: string
}

export interface RegisterRequest {
  username: string
  email: string
}

export interface RegisterResponse {
  message: string
}

export interface LoginResponse {
  user: User
  tokens: {
    access: string
    refresh: string
  }
}

export const authApi = {
  // 登录
  login: (data: LoginRequest) => 
    api.post<LoginResponse>('/auth/login/', data),

  // 注册
  register: (data: RegisterRequest) => 
    api.post<RegisterResponse>('/auth/register/', data),

  // 登出
  logout: (refreshToken: string) => 
    api.post('/auth/logout/', { refresh: refreshToken }),

  // 获取用户信息
  getProfile: () => 
    api.get<User>('/auth/profile/'),

  // 更新用户信息
  updateProfile: (data: Partial<User>) => 
    api.patch<User>('/auth/profile/', data),

  // 刷新 token
  refreshToken: (refreshToken: string) => 
    api.post<{ access: string }>('/auth/refresh/', { refresh: refreshToken }),

  // 重置密码
  resetPassword: (email: string) => 
    api.post<{ message: string }>('/auth/reset-password/', { email }),

  // 修改密码
  changePassword: (oldPassword: string, newPassword: string) => 
    api.post<{ message: string }>('/auth/change-password/', { 
      old_password: oldPassword, 
      new_password: newPassword 
    })
}
