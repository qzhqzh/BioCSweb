import { ref, computed, nextTick, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { ElMessageBox, ElMessage } from 'element-plus'
import { Plus, Delete, Position, Loading, Download, Document, Picture, Files, ChatLineRound, FolderOpened, Paperclip, Close } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import { useChatStore } from '@/stores/chat'
import { renderMarkdown } from '@/utils/markdown'
import { createFormatDate, formatFileSize, getFileIcon } from '@/utils/format'
import { getAllUserFiles, getMatchedFiles, detectMentionAtCursor, insertMentionAtCursor, type ParsedMessage } from '@/services/mention'
import { createAttachment, formatAttachmentSize, type MessageAttachment } from '@/services/attachment'
import type { UserFile } from '@/services/dataManagement'

export function useChatViewSetup() {
  const router = useRouter()
  const authStore = useAuthStore()
  const chatStore = useChatStore()
  const { t } = useI18n()

  // 创建格式化日期函数
  const formatDate = createFormatDate(t)

  const inputMessage = ref('')
  const messagesContainer = ref<HTMLDivElement>()
  const inputRef = ref<any>(null)
  const fileInputRef = ref<HTMLInputElement | null>(null)

  // @ 提及相关状态
  const allFiles = ref<UserFile[]>([])
  const allFilesLoaded = ref(false)
  const loadingFiles = ref(false)
  const lastFilesFetchAt = ref(0)
  const mentionDropdownVisible = ref(false)
  const mentionDropdownPosition = ref({ top: 0, left: 0 })
  const matchedFiles = ref<UserFile[]>([])
  const mentionStartPos = ref(-1)

  // 附件相关状态
  const attachments = ref<MessageAttachment[]>([])
  const uploadingAttachments = ref(false)

  const currentConversation = computed(() => chatStore.currentConversation)
  const inputMessageValue = computed(() => inputMessage.value)

  onMounted(async () => {
    // 清除之前的对话，显示首页
    chatStore.clearCurrentConversation()
    await chatStore.fetchConversations()
    // 加载所有用户文件
    await ensureFilesLoaded(true)
  })

  const ensureFilesLoaded = async (force = false) => {
    console.debug('[mention] ensureFilesLoaded start', {
      force,
      loading: loadingFiles.value,
      loaded: allFilesLoaded.value,
      cachedCount: allFiles.value.length
    })
    if (loadingFiles.value) return
    if (!force && allFiles.value.length > 0) {
      allFilesLoaded.value = true
      console.debug('[mention] ensureFilesLoaded skip (cache hit)')
      return
    }
    const now = Date.now()
    if (!force && now - lastFilesFetchAt.value < 5000) return

    loadingFiles.value = true
    lastFilesFetchAt.value = now
    allFiles.value = await getAllUserFiles()
    allFilesLoaded.value = true
    loadingFiles.value = false
    console.debug('[mention] ensureFilesLoaded done', { count: allFiles.value.length })
  }

  const handleNewConversation = async () => {
    // 清除当前对话，显示空状态
    chatStore.clearCurrentConversation()
    inputMessage.value = ''
    attachments.value = []
    mentionDropdownVisible.value = false
  }

  const isInputEmpty = () => !inputMessage.value.trim()

  const handleDataManagement = () => {
    router.push('/data')
  }

  const handleSelectConversation = async (id: number) => {
    // 切换对话时清空输入框与附件
    inputMessage.value = ''
    attachments.value = []
    mentionDropdownVisible.value = false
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

  const handleInputChange = async (event?: Event | string) => {
    console.debug('[mention] input change', {
      eventType: typeof event === 'string' ? 'string' : event?.type
    })
    const textarea = (inputRef.value?.$refs.textarea as HTMLTextAreaElement)
      || (event && typeof event !== 'string' ? (event.target as HTMLTextAreaElement) : undefined)
    if (!textarea) return

    const cursorPosition = textarea?.selectionStart || inputMessage.value.length

    const mention = detectMentionAtCursor(inputMessage.value, cursorPosition)

    console.debug('[mention] detect', {
      text: inputMessage.value,
      cursorPosition,
      isActive: mention.isActive,
      prefix: mention.prefix
    })

    if (mention.isActive) {
      if (!allFilesLoaded.value || allFiles.value.length === 0) {
        await ensureFilesLoaded()
      }
      // 显示提及下拉菜单（即使 prefix 为空，也显示最接近的5个文件）
      matchedFiles.value = getMatchedFiles(allFiles.value, mention.prefix)
      console.debug('[mention] matched files', { count: matchedFiles.value.length })
      mentionStartPos.value = mention.startPosition

      // 计算下拉菜单位置
      if (textarea) {
        const rect = textarea.getBoundingClientRect()
        mentionDropdownPosition.value = {
          top: rect.top - 200,
          left: rect.left
        }
        mentionDropdownVisible.value = matchedFiles.value.length > 0
      }
    } else {
      mentionDropdownVisible.value = false
    }
  }

  const handleSelectMentionFile = (file: UserFile, event?: Event) => {
    const textarea = event?.target as HTMLTextAreaElement || (inputRef.value?.$refs.textarea as HTMLTextAreaElement)
    const cursorPos = textarea?.selectionStart || inputMessage.value.length
    
    const mention = detectMentionAtCursor(inputMessage.value, cursorPos)
    
    if (mention.isActive) {
      const { newText, newCursorPosition } = insertMentionAtCursor(
        inputMessage.value,
        cursorPos,
        file.filename,
        mention.startPosition
      )
      inputMessage.value = newText
      mentionDropdownVisible.value = false

      // 恢复光标位置
      nextTick(() => {
        if (textarea || (inputRef.value?.$refs.textarea as any)) {
          const el = textarea || inputRef.value.$refs.textarea
          el.selectionStart = newCursorPosition
          el.selectionEnd = newCursorPosition
          el.focus()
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

  const handlePaste = (event: ClipboardEvent) => {
    // 关键：clipboard API 在事件处理后立即失效
    // 必须同步读取 items，不能延迟
    const items = event.clipboardData?.items
    if (!items || items.length === 0) {
      return
    }

    let file: File | null = null
    
    // 同步遍历剪贴板内容，必须立即调用 getAsFile()
    for (let i = 0; i < items.length; i++) {
      const item = items[i]
      
      if (item.kind === 'file' && item.type && item.type.startsWith('image/')) {
        const blob = item.getAsFile()
        
        if (blob) {
          // 同步操作：立即生成时间戳和文件名
          const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5)
          const extension = blob.type.split('/')[1] || 'png'
          const fileName = `screenshot-${timestamp}.${extension}`
          
          // 同步操作：创建 File 对象（此时 clipboard 数据仍然有效）
          file = new File([blob], fileName, { type: blob.type })
          
          // 阻止默认粘贴行为
          event.preventDefault()
          
          break // 只处理第一张图片
        }
      }
    }
    
    // 现在 clipboard 已经读完，可以安全地进行异步操作
    if (file) {
      // 使用微任务队列来处理异步操作
      // 这样保证 clipboard 事件已经完全处理完毕
      queueMicrotask(async () => {
        try {
          const attachment = await createAttachment(file, 'screenshot')
          attachments.value.push(attachment)
          ElMessage.success('已添加粘贴的图片')
        } catch (error) {
          console.error('Create attachment error:', error)
        }
      })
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

  return {
    // 导出图标
    Plus,
    Delete,
    Position,
    Loading,
    Download,
    Document,
    Picture,
    Files,
    ChatLineRound,
    FolderOpened,
    Paperclip,
    Close,
    // 导出状态
    inputMessage,
    inputMessageValue,
    messagesContainer,
    inputRef,
    fileInputRef,
    allFiles,
    mentionDropdownVisible,
    mentionDropdownPosition,
    matchedFiles,
    mentionStartPos,
    attachments,
    uploadingAttachments,
    currentConversation,
    // 导出方法
    authStore,
    chatStore,
    t,
    renderMarkdown,
    formatDate,
    formatFileSize,
    formatAttachmentSize,
    getFileIcon,
    handleNewConversation,
    isInputEmpty,
    handleDataManagement,
    handleSelectConversation,
    handleDeleteConversation,
    handleInputChange,
    handleSelectMentionFile,
    handleInputBlur,
    handlePaste,
    handleAttachmentClick,
    handleFileSelect,
    handleRemoveAttachment,
    handleSendMessage,
    handleDownloadFile,
    handleUserAction
  }
}
