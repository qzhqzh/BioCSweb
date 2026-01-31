<template>
  <div class="chat-container">
    <!-- 侧边栏：对话列表 -->
    <div class="sidebar">
      <div class="sidebar-header">
        <div class="brand">BioCS</div>
        <el-button class="data-btn" :icon="FolderOpened" @click="handleDataManagement">
          数据管理
        </el-button>
        <el-button class="new-chat" type="primary" :icon="Plus" @click="handleNewConversation">
          新建对话
        </el-button>
      </div>

      <div class="sidebar-section">
        <div class="section-title">
          <el-icon><ChatLineRound /></el-icon>
          <span>历史消息</span>
        </div>
        <div class="conversation-list">
          <div
            v-for="(conv, index) in (chatStore.conversations || []).filter(Boolean)"
            :key="conv?.id ?? index"
            class="conversation-item"
            :class="{ active: currentConversation?.id === conv?.id }"
            @click="conv?.id && handleSelectConversation(conv.id)"
          >
            <div class="conv-info">
              <div class="conv-title">{{ conv.title }}</div>
              <div class="conv-meta">
                <span>{{ conv.message_count }} 条消息</span>
                <span>{{ formatDate(conv.updated_at) }}</span>
              </div>
            </div>
            <el-button
              :icon="Delete"
              type="danger"
              text
              @click.stop="handleDeleteConversation(conv.id)"
            />
          </div>
        </div>
      </div>
      
      <div class="sidebar-footer">
        <el-dropdown @command="handleUserAction">
          <div class="user-info">
            <el-avatar :size="32">{{ authStore.user?.username?.[0] || 'U' }}</el-avatar>
            <span>{{ authStore.user?.username || 'User' }}</span>
          </div>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="data">数据管理</el-dropdown-item>
              <el-dropdown-item command="profile">个人资料</el-dropdown-item>
              <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </div>

    <!-- 主内容区：聊天界面 -->
    <div class="main-content">
      <div v-if="currentConversation" class="chat-area">
        <!-- 消息列表 -->
        <div class="messages-container" ref="messagesContainer">
          <div
            v-for="message in (currentConversation?.messages || [])"
            :key="message.id"
            class="message"
            :class="message.role"
          >
            <div class="message-content">
              <div class="message-header">
                <strong :class="{ 'user-name': message.role === 'user' }">{{ message.role === 'user' ? (authStore.user?.username || '你') : 'BioCS' }}</strong>
                <span class="message-time">{{ formatDate(message.created_at) }}</span>
              </div>
              <div
                v-if="message.role === 'assistant'"
                class="markdown-body"
                v-html="renderMarkdown(message.content)"
              />
              <div v-else class="message-text">
                {{ message.content }}
              </div>
              
              <!-- 结果文件 -->
              <div v-if="message.result_files?.length" class="result-files">
                <div class="files-header">
                  <el-icon><Document /></el-icon>
                  <span>结果文件 ({{ message.result_files.length }})</span>
                </div>
                <div class="file-list">
                  <div
                    v-for="file in message.result_files"
                    :key="file.id"
                    class="file-item"
                  >
                    <el-icon><component :is="getFileIcon(file.file_type)" /></el-icon>
                    <div class="file-info">
                      <div class="file-name">{{ file.name }}</div>
                      <div class="file-meta">
                        {{ file.file_type }} · {{ formatFileSize(file.size) }}
                      </div>
                    </div>
                    <el-button
                      :icon="Download"
                      type="primary"
                      text
                      @click="handleDownloadFile(file)"
                    >
                      下载
                    </el-button>
                  </div>
                </div>
              </div>
            </div>
          </div>
          
          <!-- 加载中提示 -->
          <div v-if="chatStore.sending" class="message assistant">
            <div class="message-content">
              <div class="message-header">
                <strong>BioCS</strong>
              </div>
              <div class="loading-indicator">
                <el-icon class="is-loading"><Loading /></el-icon>
                <span>正在思考...</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 输入区域 -->
        <div class="input-area">
          <el-input
            v-model="inputMessage"
            type="textarea"
            :rows="3"
            placeholder="输入您的问题..."
            @keydown.enter.exact.prevent="handleSendMessage"
            @keydown.enter.shift.exact="inputMessage += '\n'"
          />
          <div class="input-actions">
            <span class="input-hint">按 Enter 发送，Shift+Enter 换行</span>
            <el-button
              type="primary"
              :icon="Position"
              :loading="chatStore.sending"
              :disabled="!inputMessage.trim()"
              @click="handleSendMessage"
            >
              发送
            </el-button>
          </div>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-else class="empty-state">
        <div class="hero">
          <div class="hero-logo">BioCS</div>
          <div class="hero-title">Hi，我是Agent：欢迎交流！</div>
          <div class="hero-desc">
            您好！我是 BioCS Agent，负责生信领域的智能对话与分析，
            请选择模型或开始输入内容。
          </div>
        </div>
        <div class="empty-input">
          <el-input
            v-model="inputMessage"
            type="textarea"
            :rows="3"
            placeholder="开始输入，欢迎与我交流...（Alt+回车换行）"
            @keydown.enter.exact.prevent="handleSendMessage"
            @keydown.enter.shift.exact="inputMessage += '\n'"
          />
          <div class="input-actions">
            <span class="input-hint">按 Enter 发送，Shift+Enter 换行</span>
            <el-button
              type="primary"
              :icon="Position"
              :loading="chatStore.sending"
              :disabled="!inputMessage.trim()"
              @click="handleSendMessage"
            >
              发送
            </el-button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, nextTick, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessageBox, ElMessage } from 'element-plus'
import { Plus, Delete, Position, Loading, Download, Document, Picture, Files, ChatLineRound, FolderOpened } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import { useChatStore } from '@/stores/chat'
import { renderMarkdown } from '@/utils/markdown'
import { formatDate, formatFileSize, getFileIcon } from '@/utils/format'

const router = useRouter()
const authStore = useAuthStore()
const chatStore = useChatStore()

const inputMessage = ref('')
const messagesContainer = ref<HTMLDivElement>()

const currentConversation = computed(() => chatStore.currentConversation)

onMounted(async () => {
  await chatStore.fetchConversations()
})

const handleNewConversation = async () => {
  chatStore.clearCurrentConversation()
  inputMessage.value = ''
}

const handleDataManagement = () => {
  router.push('/data')
}

const handleSelectConversation = async (id: number) => {
  await chatStore.fetchConversation(id)
  await nextTick()
  scrollToBottom()
}

const handleDeleteConversation = async (id: number) => {
  try {
    await ElMessageBox.confirm('确定要删除这个对话吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await chatStore.deleteConversation(id)
  } catch {
    // 用户取消删除
  }
}

const handleSendMessage = async () => {
  if (!inputMessage.value.trim() || chatStore.sending) return

  const message = inputMessage.value.trim()
  inputMessage.value = ''

  try {
    await chatStore.sendMessage(message, currentConversation.value?.id)
    await nextTick()
    scrollToBottom()
  } catch (error) {
    console.error('Send message error:', error)
  }
}

const handleDownloadFile = (file: any) => {
  // 创建下载链接
  const link = document.createElement('a')
  link.href = file.path
  link.download = file.name
  link.click()
  ElMessage.success('开始下载')
}

const handleUserAction = (command: string) => {
  if (command === 'data') {
    router.push('/data')
  } else if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'logout') {
    authStore.logout().then(() => {
      router.push('/login')
    })
  }
}

const scrollToBottom = () => {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}
</script>

<style scoped lang="scss">
.chat-container {
  display: flex;
  height: 100vh;
  background: #f7f8fa;
}

.sidebar {
  width: 240px;
  background: #ffffff;
  border-right: 1px solid #eef0f3;
  display: flex;
  flex-direction: column;

  .sidebar-header {
    padding: 16px 16px 12px;
    border-bottom: 1px solid #eef0f3;

    .brand {
      font-size: 18px;
      font-weight: 600;
      color: #0b8f7a;
      margin-bottom: 12px;
    }

    .data-btn {
      width: 100%;
      justify-content: flex-start;
      margin-bottom: 8px;
    }

    .new-chat {
      width: 100%;
      justify-content: flex-start;
    }
  }

  .sidebar-section {
    flex: 1;
    display: flex;
    flex-direction: column;
    padding: 8px 0;

    .section-title {
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 8px 16px;
      font-size: 12px;
      color: #6b7280;
    }
  }

  .conversation-list {
    flex: 1;
    overflow-y: auto;
    padding: 4px 8px 8px;

    .conversation-item {
      display: flex;
      align-items: center;
      padding: 10px 12px;
      margin: 4px 8px;
      border-radius: 10px;
      cursor: pointer;
      transition: background 0.2s, color 0.2s;

      &:hover {
        background: #f4f6f8;
      }

      &.active {
        background: #e9f6f3;
      }

      .conv-info {
        flex: 1;
        min-width: 0;

        .conv-title {
          font-weight: 500;
          margin-bottom: 4px;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }

        .conv-meta {
          font-size: 12px;
          color: #999;
          display: flex;
          gap: 8px;
        }
      }
    }
  }

  .sidebar-footer {
    padding: 12px 12px 16px;
    border-top: 1px solid #eef0f3;

    .user-info {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 8px;
      border-radius: 8px;
      cursor: pointer;
      transition: background 0.2s;

      &:hover {
        background: #f5f5f5;
      }
    }
  }
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #ffffff;
}

.chat-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: white;
  min-height: 0;
  overflow: hidden;

  .messages-container {
    flex: 1;
    overflow-y: auto;
    overflow-x: hidden;
    padding: 20px;
    scroll-behavior: smooth;

    .message {
      margin-bottom: 20px;

      .message-content {
        max-width: 80%;
        padding: 16px;
        border-radius: 12px;

        .message-header {
          display: flex;
          justify-content: space-between;
          margin-bottom: 8px;
          font-size: 14px;

          .user-name {
            color: #f59e0b;
            font-weight: 600;
          }

          .message-time {
            color: #999;
            font-size: 12px;
          }
        }

        .message-text {
          line-height: 1.6;
          white-space: pre-wrap;
        }

        .result-files {
          margin-top: 16px;
          padding-top: 16px;
          border-top: 1px solid #eee;

          .files-header {
            display: flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 12px;
            font-weight: 500;
            color: #666;
          }

          .file-list {
            display: flex;
            flex-direction: column;
            gap: 8px;

            .file-item {
              display: flex;
              align-items: center;
              gap: 12px;
              padding: 12px;
              background: #f9f9f9;
              border-radius: 8px;
              transition: background 0.2s;

              &:hover {
                background: #f0f0f0;
              }

              .file-info {
                flex: 1;
                min-width: 0;

                .file-name {
                  font-weight: 500;
                  margin-bottom: 4px;
                  overflow: hidden;
                  text-overflow: ellipsis;
                  white-space: nowrap;
                }

                .file-meta {
                  font-size: 12px;
                  color: #999;
                }
              }
            }
          }
        }
      }

      &.user .message-content {
        margin-left: auto;
        background: #667eea;
        color: white;

        .message-header {
          strong {
            color: white;
          }

          .user-name {
            color: #fcd34d;
          }

          .message-time {
            color: rgba(255, 255, 255, 0.85);
            font-weight: 500;
          }
        }
      }

      &.assistant .message-content {
        background: #f5f5f5;
      }
    }

    .loading-indicator {
      display: flex;
      align-items: center;
      gap: 8px;
      color: #666;
    }
  }

  .input-area {
    flex-shrink: 0;
    padding: 20px;
    border-top: 1px solid #e0e0e0;
    background: white;

    .input-actions {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-top: 12px;

      .input-hint {
        font-size: 12px;
        color: #999;
      }
    }
  }
}

.empty-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 24px;
  padding: 40px 24px;
  background: #ffffff;

  .hero {
    text-align: center;
    max-width: 640px;

    .hero-logo {
      font-size: 40px;
      font-weight: 700;
      color: #0b8f7a;
      margin-bottom: 8px;
    }

    .hero-title {
      font-size: 18px;
      font-weight: 600;
      color: #111827;
      margin-bottom: 6px;
    }

    .hero-desc {
      font-size: 14px;
      color: #6b7280;
      line-height: 1.6;
    }
  }

  .empty-input {
    width: 100%;
    max-width: 640px;
    background: #ffffff;
    border: 1px solid #eef0f3;
    border-radius: 14px;
    padding: 16px;
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);

    :deep(textarea) {
      border: none;
      box-shadow: none;
      resize: none;
    }

    .input-actions {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      margin-top: 10px;

      .input-hint {
        font-size: 12px;
        color: #9ca3af;
      }
    }
  }
}
</style>
