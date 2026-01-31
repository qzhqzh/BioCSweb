import { api } from './api'

export interface ResultFile {
  id: string  // UUID
  path: string
  name: string
  file_type: string
  size: number
  relative_path: string
  created_at: string
}

export interface Message {
  id: string  // UUID
  role: 'user' | 'assistant'
  content: string
  result_files: ResultFile[]
  created_at: string
}

export interface Conversation {
  id: string  // UUID
  title: string
  thread_id: string
  message_count: number
  messages?: Message[]
  created_at: string
  updated_at: string
}

export interface ConversationListItem {
  id: string  // UUID
  title: string
  thread_id: string
  message_count: number
  last_message: {
    content: string
    created_at: string
  }
  updated_at: string
}

export interface SendMessageRequest {
  question: string
  conversation_id?: string  // UUID
  attachment_ids?: string[]  // UUID 列表
}

export interface SendMessageResponse {
  conversation_id: string  // UUID
  thread_id: string
  user_message: Message
  assistant_message: Message
  success: boolean
  current_step: string
  status_message: string
}

export interface ApiConfiguration {
  id: string  // UUID
  name: string
  api_url: string
  timeout: number
  is_active: boolean
  headers: Record<string, any>
  created_at: string
  updated_at: string
}

export const chatApi = {
  // 获取对话列表
  getConversations: () => 
    api.get<ConversationListItem[]>('/chat/conversations/'),

  // 获取对话详情
  getConversation: (id: string) => 
    api.get<Conversation>(`/chat/conversations/${id}/`),

  // 创建新对话
  createConversation: (title: string = '新对话') => 
    api.post<Conversation>('/chat/conversations/', { title }),

  // 更新对话标题
  updateConversationTitle: (id: string, title: string) => 
    api.post(`/chat/conversations/${id}/update_title/`, { title }),

  // 删除对话
  deleteConversation: (id: string) => 
    api.delete(`/chat/conversations/${id}/`),

  // 发送消息
  sendMessage: (data: SendMessageRequest) => 
    api.post<SendMessageResponse>('/chat/send/', data),

  // API配置管理
  getApiConfigs: () => api.get<ApiConfiguration[]>('/chat/api-configs/'),
  createApiConfig: (data: Omit<ApiConfiguration, 'id' | 'created_at' | 'updated_at'>) =>
    api.post<ApiConfiguration>('/chat/api-configs/', data),
  updateApiConfig: (id: string, data: Partial<ApiConfiguration>) =>
    api.patch<ApiConfiguration>(`/chat/api-configs/${id}/`, data),
  deleteApiConfig: (id: string) => api.delete(`/chat/api-configs/${id}/`),
  setActiveApiConfig: (id: string) => api.post(`/chat/api-configs/${id}/set_active/`)
}
