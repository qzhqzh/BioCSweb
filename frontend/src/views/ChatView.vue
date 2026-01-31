<template>
  <div class="chat-container">
    <!-- 侧边栏：对话列表 -->
    <div class="sidebar">
      <div class="sidebar-header">
        <div class="brand">BioCS</div>
        <div class="header-buttons">
          <el-row>
            <el-button class="data-btn" :icon="FolderOpened" @click="handleDataManagement">
              数据管理
            </el-button>
          </el-row>
          <el-row>
            <el-button class="new-chat" type="primary" :icon="Plus" @click="handleNewConversation">
              新建对话
            </el-button>
          </el-row>
        </div>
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
          <!-- 附件预览 -->
          <div v-if="attachments.length > 0" class="attachments-preview">
            <div
              v-for="attachment in attachments"
              :key="attachment.id"
              class="attachment-item"
            >
              <div v-if="attachment.type === 'image' || attachment.type === 'screenshot'" class="attachment-image">
                <img v-if="attachment.preview" :src="attachment.preview" :alt="attachment.name" />
                <el-icon v-else><Picture /></el-icon>
              </div>
              <div v-else class="attachment-file">
                <el-icon><Document /></el-icon>
              </div>
              <div class="attachment-info">
                <div class="attachment-name">{{ attachment.name }}</div>
                <div class="attachment-size">{{ formatAttachmentSize(attachment.size) }}</div>
              </div>
              <el-button
                :icon="Close"
                text
                type="danger"
                size="small"
                @click="handleRemoveAttachment(attachment.id)"
              />
            </div>
          </div>

          <div style="position: relative;">
            <el-input
              ref="inputRef"
              v-model="inputMessage"
              type="textarea"
              :rows="3"
              placeholder="输入您的问题，输入 @ 可引用文件，Ctrl+V 粘贴图片..."
              @keydown.enter.exact.prevent="handleSendMessage"
              @keydown.enter.shift.exact="inputMessage += '\n'"
              @input="handleInputChange"
              @blur="handleInputBlur"
              @paste="handlePaste"
            />
            
            <!-- @ 提及下拉菜单 -->
            <div v-if="mentionDropdownVisible && matchedFiles.length > 0" class="mention-dropdown">
              <div class="mention-header">引用文件</div>
              <div
                v-for="file in matchedFiles"
                :key="file.id"
                class="mention-item"
                @click="handleSelectMentionFile(file)"
              >
                <el-icon><Document /></el-icon>
                <span class="mention-filename">{{ file.filename }}</span>
                <span class="mention-path">{{ file.filepath }}</span>
              </div>
            </div>
          </div>
          
          <div class="input-actions">
            <div class="action-buttons">
              <el-button
                :icon="Paperclip"
                text
                @click="handleAttachmentClick"
                title="上传附件"
              />
              <span class="input-hint">按 Enter 发送，Shift+Enter 换行，@ 引用文件</span>
            </div>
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

          <!-- 隐藏的文件输入 -->
          <input
            ref="fileInputRef"
            type="file"
            multiple
            style="display: none"
            @change="handleFileSelect"
          />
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
          <!-- 附件预览 -->
          <div v-if="attachments.length > 0" class="attachments-preview">
            <div
              v-for="attachment in attachments"
              :key="attachment.id"
              class="attachment-item"
            >
              <div v-if="attachment.type === 'image' || attachment.type === 'screenshot'" class="attachment-image">
                <img v-if="attachment.preview" :src="attachment.preview" :alt="attachment.name" />
                <el-icon v-else><Picture /></el-icon>
              </div>
              <div v-else class="attachment-file">
                <el-icon><Document /></el-icon>
              </div>
              <div class="attachment-info">
                <div class="attachment-name">{{ attachment.name }}</div>
                <div class="attachment-size">{{ formatAttachmentSize(attachment.size) }}</div>
              </div>
              <el-button
                :icon="Close"
                text
                type="danger"
                size="small"
                @click="handleRemoveAttachment(attachment.id)"
              />
            </div>
          </div>

          <el-input
            v-model="inputMessage"
            type="textarea"
            :rows="3"
            placeholder="输入您的问题，输入 @ 可引用文件，Ctrl+V 粘贴图片..."
            @keydown.enter.exact.prevent="handleSendMessage"
            @keydown.enter.shift.exact="inputMessage += '\n'"
            @paste="handlePaste"
          />
          <div class="input-actions">
            <div class="action-buttons">
              <el-button
                :icon="Paperclip"
                text
                @click="handleAttachmentClick"
                title="上传附件"
              />
              <span class="input-hint">按 Enter 发送，Shift+Enter 换行，@ 引用文件</span>
            </div>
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

          <!-- 隐藏的文件输入 -->
          <input
            ref="fileInputRef"
            type="file"
            multiple
            style="display: none"
            @change="handleFileSelect"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, nextTick, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessageBox, ElMessage } from 'element-plus'
import { Plus, Delete, Position, Loading, Download, Document, Picture, Files, ChatLineRound, FolderOpened, Paperclip, Close } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import { useChatStore } from '@/stores/chat'
import { renderMarkdown } from '@/utils/markdown'
import { formatDate, formatFileSize, getFileIcon } from '@/utils/format'
import { getAllUserFiles, getMatchedFiles, detectMentionAtCursor, insertMentionAtCursor, type ParsedMessage } from '@/services/mention'
import { createAttachment, formatAttachmentSize, type MessageAttachment } from '@/services/attachment'
import type { UserFile } from '@/services/dataManagement'

const router = useRouter()
const authStore = useAuthStore()
const chatStore = useChatStore()

const inputMessage = ref('')
const messagesContainer = ref<HTMLDivElement>()
const inputRef = ref<any>(null)
const fileInputRef = ref<HTMLInputElement | null>(null)

// @ 提及相关状态
const allFiles = ref<UserFile[]>([])
const mentionDropdownVisible = ref(false)
const mentionDropdownPosition = ref({ top: 0, left: 0 })
const matchedFiles = ref<UserFile[]>([])
const mentionStartPos = ref(-1)

// 附件相关状态
const attachments = ref<MessageAttachment[]>([])
const uploadingAttachments = ref(false)

const currentConversation = computed(() => chatStore.currentConversation)

onMounted(async () => {
  await chatStore.fetchConversations()
  // 加载所有用户文件
  allFiles.value = await getAllUserFiles()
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

const handleInputChange = () => {
  if (!inputRef.value) return

  const textarea = inputRef.value.$refs.textarea
  const cursorPosition = textarea?.selectionStart || inputMessage.value.length

  const mention = detectMentionAtCursor(inputMessage.value, cursorPosition)

  if (mention.isActive && mention.prefix.length > 0) {
    // 显示提及下拉菜单
    matchedFiles.value = getMatchedFiles(allFiles.value, mention.prefix)
    mentionStartPos.value = mention.startPosition

    // 计算下拉菜单位置
    if (textarea) {
      const rect = textarea.getBoundingClientRect()
      mentionDropdownPosition.value = {
        top: rect.top - 200,
        left: rect.left
      }
      mentionDropdownVisible.value = true
    }
  } else {
    mentionDropdownVisible.value = false
  }
}

const handleSelectMentionFile = (file: UserFile) => {
  const mention = detectMentionAtCursor(inputMessage.value, inputRef.value?.$refs.textarea?.selectionStart || inputMessage.value.length)
  
  if (mention.isActive) {
    const { newText, newCursorPosition } = insertMentionAtCursor(
      inputMessage.value,
      inputRef.value?.$refs.textarea?.selectionStart || inputMessage.value.length,
      file.filename,
      mention.startPosition
    )
    inputMessage.value = newText
    mentionDropdownVisible.value = false

    // 恢复光标位置
    nextTick(() => {
      if (inputRef.value?.$refs.textarea) {
        inputRef.value.$refs.textarea.selectionStart = newCursorPosition
        inputRef.value.$refs.textarea.selectionEnd = newCursorPosition
        inputRef.value.$refs.textarea.focus()
      }
    })
  }
}

const handleInputBlur = () => {
  // 延迟隐藏，避免点击下拉菜单时被关闭
  setTimeout(() => {
    mentionDropdownVisible.value = false
  }, 100)
}

const handlePaste = async (event: ClipboardEvent) => {
  try {
    const items = event.clipboardData?.items
    if (!items) return

    for (const item of items) {
      if (item.type.startsWith('image/')) {
        // 粘贴的是图片
        const blob = item.getAsFile()
        if (blob) {
          // 生成带时间戳的文件名，避免冲突
          const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5)
          const extension = blob.type.split('/')[1] || 'png'
          const fileName = `screenshot-${timestamp}.${extension}`
          
          // 创建新的 File 对象，使用自定义文件名
          const file = new File([blob], fileName, { type: blob.type })
          
          const attachment = await createAttachment(file, 'screenshot')
          attachments.value.push(attachment)
          ElMessage.success('已添加粘贴的图片')
          event.preventDefault()
          break // 只处理第一张图片
        }
      }
    }
  } catch (error) {
    console.error('Paste error:', error)
    ElMessage.warning('粘贴图片失败，请尝试使用上传按钮')
  }
}

const handleAttachmentClick = () => {
  fileInputRef.value?.click()
}

const handleFileSelect = async (event: Event) => {
  try {
    const target = event.target as HTMLInputElement
    const files = target.files

    if (!files || files.length === 0) return

    for (const file of files) {
      const type = file.type.startsWith('image/') ? 'image' : 'file'
      const attachment = await createAttachment(file, type)
      attachments.value.push(attachment)
    }
    
    ElMessage.success(`已添加 ${files.length} 个附件`)

    // 重置 input
    target.value = ''
  } catch (error) {
    console.error('File select error:', error)
    ElMessage.error('添加附件失败')
  }
}

const handleRemoveAttachment = (id: string) => {
  const index = attachments.value.findIndex(a => a.id === id)
  if (index > -1) {
    const attachment = attachments.value[index]
    if (attachment.preview) {
      URL.revokeObjectURL(attachment.preview)
    }
    attachments.value.splice(index, 1)
  }
}

const handleSendMessage = async () => {
  if (!inputMessage.value.trim() || chatStore.sending) return

  const message = inputMessage.value.trim()
  inputMessage.value = ''

  try {
    let attachmentIds: number[] = []
    
    // 上传附件
    if (attachments.value.length > 0) {
      uploadingAttachments.value = true
      try {
        const { uploadAttachments } = await import('@/services/attachment')
        const uploadedFiles = await uploadAttachments(attachments.value)
        attachmentIds = uploadedFiles.map(f => f.id)
      } catch (error) {
        console.error('Upload attachments error:', error)
        ElMessage.error('附件上传失败')
      } finally {
        uploadingAttachments.value = false
      }
    }
    
    // 发送消息
    await chatStore.sendMessage(message, currentConversation.value?.id, attachmentIds)
    
    // 清空附件
    attachments.value.forEach(a => {
      if (a.preview) {
        URL.revokeObjectURL(a.preview)
      }
    })
    attachments.value = []

    await nextTick()
    scrollToBottom()
  } catch (error) {
    console.error('Send message error:', error)
    ElMessage.error('发送消息失败')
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
  if (command === 'profile') {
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

    .header-buttons {
      display: flex;
      flex-direction: column;
      gap: 8px;

      .data-btn {
        width: 100%;
        justify-content: flex-start;
        display: flex;
        align-items: center;
        background: linear-gradient(135deg, #0ea47a 0%, #06d6a0 100%);
        border: none;
        color: white;
        transition: all 0.3s ease;
        
        :deep(.el-icon) {
          margin-right: 6px;
        }

        &:hover {
          background: linear-gradient(135deg, #06d6a0 0%, #0ea47a 100%);
          transform: translateY(-1px);
          box-shadow: 0 3px 10px rgba(14, 164, 122, 0.3);
        }

        &:active {
          transform: translateY(0);
        }
      }

      .new-chat {
        width: 100%;
        justify-content: flex-start;
        display: flex;
        align-items: center;
        
        :deep(.el-icon) {
          margin-right: 6px;
        }
      }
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

    .attachments-preview {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 16px;

      .attachment-item {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 12px 16px;
        background: #f8f9fb;
        border-radius: 8px;
        border: 1px solid #e5e7eb;
        transition: all 0.3s ease;
        max-width: 300px;

        &:hover {
          background: #f0f2f5;
          border-color: #667eea;
          box-shadow: 0 2px 8px rgba(102, 126, 234, 0.1);
        }

        .attachment-image,
        .attachment-file {
          display: flex;
          align-items: center;
          justify-content: center;
          width: 44px;
          height: 44px;
          background: #667eea;
          border-radius: 6px;
          flex-shrink: 0;

          img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            border-radius: 6px;
          }

          :deep(.el-icon) {
            font-size: 24px;
            color: white;
          }
        }

        .attachment-info {
          flex: 1;
          min-width: 0;

          .attachment-name {
            font-size: 14px;
            font-weight: 500;
            color: #1f2937;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
            margin-bottom: 4px;
          }

          .attachment-size {
            font-size: 12px;
            color: #6b7280;
          }
        }

        :deep(.el-button) {
          transition: all 0.2s ease;
          color: #9ca3af;
          
          &:hover {
            color: #ef4444;
          }
        }
      }
    }

    .input-actions {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-top: 12px;
      gap: 12px;

      .action-buttons {
        display: flex;
        align-items: center;
        gap: 12px;
        flex: 1;

        :deep(.el-button.is-text) {
          padding: 8px;
          font-size: 20px;
          color: #667eea;
          
          &:hover {
            background-color: transparent;
            color: #764ba2;
          }
        }

        .input-hint {
          font-size: 12px;
          color: #999;
        }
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
    position: relative;

    :deep(textarea) {
      border: none;
      box-shadow: none;
      resize: none;
    }

    .attachments-preview {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 16px;

      .attachment-item {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 12px 16px;
        background: #f8f9fb;
        border-radius: 8px;
        border: 1px solid #e5e7eb;
        transition: all 0.3s ease;
        max-width: 300px;

        &:hover {
          background: #f0f2f5;
          border-color: #667eea;
          box-shadow: 0 2px 8px rgba(102, 126, 234, 0.1);
        }

        .attachment-image, .attachment-file {
          display: flex;
          align-items: center;
          justify-content: center;
          width: 44px;
          height: 44px;
          background: #667eea;
          border-radius: 6px;
          flex-shrink: 0;

          img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            border-radius: 6px;
          }

          :deep(.el-icon) {
            font-size: 24px;
            color: white;
          }
        }

        .attachment-info {
          flex: 1;
          min-width: 0;
          
          .attachment-name {
            font-size: 14px;
            font-weight: 500;
            color: #1f2937;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
            margin-bottom: 4px;
          }

          .attachment-size {
            font-size: 12px;
            color: #6b7280;
          }
        }

        :deep(.el-button) {
          transition: all 0.2s ease;
          color: #9ca3af;
          
          &:hover {
            color: #ef4444;
          }
        }
      }
    }

    .input-actions {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      margin-top: 10px;

      .action-buttons {
        display: flex;
        align-items: center;
        gap: 12px;
        flex: 1;

        :deep(.el-button.is-text) {
          padding: 8px;
          font-size: 20px;
          color: #667eea;
          
          &:hover {
            background-color: transparent;
            color: #764ba2;
          }
        }

        .input-hint {
          font-size: 12px;
          color: #9ca3af;
        }
      }
    }
  }
}

.mention-dropdown {
  position: absolute;
  bottom: -200px;
  left: 0;
  width: 100%;
  max-height: 200px;
  overflow-y: auto;
  background: white;
  border: 1px solid #ddd;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  z-index: 1000;

  .mention-header {
    padding: 8px 12px;
    font-size: 12px;
    color: #999;
    border-bottom: 1px solid #eee;
    font-weight: 500;
  }

  .mention-item {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 12px;
    cursor: pointer;
    transition: background 0.2s;

    &:hover {
      background: #f5f5f5;
    }

    .mention-filename {
      flex: 0 0 auto;
      font-weight: 500;
      max-width: 150px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .mention-path {
      flex: 1;
      font-size: 12px;
      color: #999;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
  }
}
</style>
