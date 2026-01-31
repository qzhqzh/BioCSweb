import { defineStore } from 'pinia'
import { ref } from 'vue'
import { chatApi, type Conversation, type ConversationListItem, type Message } from '@/services/chat'
import { ElMessage } from 'element-plus'

export const useChatStore = defineStore('chat', () => {
  const conversations = ref<ConversationListItem[]>([])
  const currentConversation = ref<Conversation | null>(null)
  const loading = ref(false)
  const sending = ref(false)

  // 获取对话列表
  const fetchConversations = async () => {
    try {
      loading.value = true
      const response = await chatApi.getConversations()
      const data = response.data as any
      if (Array.isArray(data)) {
        conversations.value = data
      } else if (data?.results && Array.isArray(data.results)) {
        conversations.value = data.results
      } else {
        conversations.value = []
      }
    } catch (error) {
      ElMessage.error('获取对话列表失败')
    } finally {
      loading.value = false
    }
  }

  // 获取对话详情
  const fetchConversation = async (id: number) => {
    try {
      loading.value = true
      const response = await chatApi.getConversation(id)
      currentConversation.value = response.data
    } catch (error) {
      ElMessage.error('获取对话详情失败')
    } finally {
      loading.value = false
    }
  }

  // 创建新对话
  const createConversation = async (title: string = '新对话') => {
    try {
      const response = await chatApi.createConversation(title)
      conversations.value.unshift(response.data)
      currentConversation.value = response.data
      return response.data
    } catch (error) {
      ElMessage.error('创建对话失败')
      return null
    }
  }

  // 更新对话标题
  const updateConversationTitle = async (id: number, title: string) => {
    try {
      await chatApi.updateConversationTitle(id, title)
      const index = conversations.value.findIndex(c => c.id === id)
      if (index !== -1) {
        conversations.value[index].title = title
      }
      if (currentConversation.value?.id === id) {
        currentConversation.value.title = title
      }
      ElMessage.success('标题更新成功')
    } catch (error) {
      ElMessage.error('标题更新失败')
    }
  }

  // 删除对话
  const deleteConversation = async (id: number) => {
    try {
      await chatApi.deleteConversation(id)
      conversations.value = conversations.value.filter(c => c.id !== id)
      if (currentConversation.value?.id === id) {
        currentConversation.value = null
      }
      ElMessage.success('对话已删除')
    } catch (error) {
      ElMessage.error('删除对话失败')
    }
  }

  // 发送消息
  const sendMessage = async (question: string, conversationId?: number, attachmentIds: number[] = []) => {
    try {
      sending.value = true
      const response = await chatApi.sendMessage({
        question,
        conversation_id: conversationId,
        attachment_ids: attachmentIds.length > 0 ? attachmentIds : undefined
      })
      
      const { conversation_id, user_message, assistant_message } = response.data
      
      // 如果是新对话，更新对话列表
      if (!conversationId) {
        await fetchConversations()
      }
      
      // 更新当前对话
      if (currentConversation.value?.id === conversation_id) {
        currentConversation.value.messages = [
          ...(currentConversation.value.messages || []),
          user_message,
          assistant_message
        ]
      } else {
        // 加载新对话
        await fetchConversation(conversation_id)
      }
      
      return response.data
    } catch (error) {
      ElMessage.error('发送消息失败')
      throw error
    } finally {
      sending.value = false
    }
  }

  // 清空当前对话
  const clearCurrentConversation = () => {
    currentConversation.value = null
  }

  return {
    conversations,
    currentConversation,
    loading,
    sending,
    fetchConversations,
    fetchConversation,
    createConversation,
    updateConversationTitle,
    deleteConversation,
    sendMessage,
    clearCurrentConversation
  }
})
