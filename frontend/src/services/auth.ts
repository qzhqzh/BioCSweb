import { api } from './api'

export interface User {
  id: number
  username: string
  email: string
  is_active?: boolean
  is_superuser?: boolean
  is_staff?: boolean
  avatar?: string
  bio?: string
  date_joined: string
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
    }),

  // 管理员：用户管理
  adminListUsers: (search?: string) => {
    console.log('adminListUsers called with search:', search)
    const params = search ? { search } : {}
    console.log('Request params:', params)
    return api.get<User[]>('/auth/admin/users/', { params })
  },
  adminCreateUser: (data: { username: string; email: string }) =>
    api.post<User>('/auth/admin/users/', data),
  adminUpdateUser: (id: number, data: Partial<User>) =>
    api.patch<User>(`/auth/admin/users/${id}/`, data),
  adminToggleUser: (id: number, isActive: boolean) =>
    api.post(`/auth/admin/users/${id}/disable/`, { is_active: isActive }),
  adminResetPassword: (id: number) =>
    api.post(`/auth/admin/users/${id}/reset-password/`)
}
