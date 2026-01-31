import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { dataManagementApi, type UserFile, type DirectoryTree, type ExecutionSpace } from '@/services/dataManagement'
import { useChatStore } from '@/stores/chat'
import { formatDate } from '@/utils/format'

export function useDataManagement() {
  // State
  const router = useRouter()
  const chatStore = useChatStore()
  const activeTab = ref('upload')
  const directoryTree = ref<DirectoryTree[]>([])
  const executionTree = ref<any[]>([])
  const files = ref<UserFile[]>([])
  const resultFiles = ref<UserFile[]>([])
  const conversations = ref<any[]>([])
  const selectedConversation = ref<any>(null)
  const executionSpace = ref<ExecutionSpace | null>(null)
  
  // 上传目录的选中状态
  const currentDirectory = ref<DirectoryTree | null>(null)
  const currentFile = ref<UserFile | null>(null)
  const selectedUploadDirectoryId = ref<string | number | null>(null)
  
  // 执行目录的选中状态
  const executionCurrentDirectory = ref<DirectoryTree | null>(null)
  const executionCurrentFile = ref<UserFile | null>(null)
  
  const filePreview = ref<any>(null)
  const previewLoading = ref(false)
  const loading = ref(false)
  const syncing = ref(false)
  const creating = ref(false)

  const createDirectoryVisible = ref(false)
  const createFileVisible = ref(false)
  const directoryForm = ref({
    name: '',
    parentId: null as number | null
  })
  const fileForm = ref({
    name: '',
    directoryId: null as number | null,
    content: ''
  })

  const fileInput = ref<HTMLInputElement | null>(null)
  const flatDirectories = ref<any[]>([])
  const treeRef = ref<any>(null)
  const executionTreeRef = ref<any>(null)

  // Computed
  const storageColor = computed(() => {
    const percent = executionSpace.value?.storage_usage_percent || 0
    if (percent < 50) return '#67c23a'
    if (percent < 80) return '#e6a23c'
    return '#f56c6c'
  })

  // Methods
  const loadDirectoryTree = async () => {
    try {
      const response = await dataManagementApi.getDirectoryTree()
      const treeData = Array.isArray(response.data) ? response.data : []
      // 为每个节点添加 isLeaf 属性，文件是叶子节点
      directoryTree.value = addIsLeafProperty(treeData)
      flattenDirectories(directoryTree.value)
    } catch (error) {
      ElMessage.error('加载目录树失败')
      console.error(error)
      directoryTree.value = []
    }
  }

  // 在树中查找文件的父目录
  const findFileParentDirectory = (fileId: string, nodes: DirectoryTree[]): DirectoryTree | null => {
    for (const node of nodes) {
      // 检查当前节点的子节点中是否有要找的文件
      if (node.children && node.children.length > 0) {
        for (const child of node.children) {
          if (child.type === 'file' && child.file_id === fileId) {
            // 找到了，当前节点就是父目录
            return node
          }
        }
        // 递归查找
        const found = findFileParentDirectory(fileId, node.children)
        if (found) {
          return found
        }
      }
    }
    return null
  }

  const addIsLeafProperty = (nodes: any[]): any[] => {
    return nodes.map(node => ({
      ...node,
      // 文件节点必须是叶子节点，不能有子节点
      isLeaf: node.type === 'file',
      // 如果是文件，强制设置 children 为空数组；如果是目录，递归处理
      children: node.type === 'file' ? [] : (node.children ? addIsLeafProperty(node.children) : [])
    }))
  }

  const flattenDirectories = (tree: DirectoryTree[], result: any[] = []) => {
    if (!Array.isArray(tree)) {
      flatDirectories.value = []
      return
    }
    tree.forEach(node => {
      result.push(node)
      if (node.children && node.children.length > 0) {
        flattenDirectories(node.children, result)
      }
    })
    flatDirectories.value = result
  }

  const loadFiles = async (directoryId?: number | string | 'root') => {
    loading.value = true
    try {
      const response = await dataManagementApi.getFiles(directoryId)
      files.value = Array.isArray(response.data) ? response.data : []
    } catch (error) {
      ElMessage.error('加载文件列表失败')
      console.error(error)
      files.value = []
    } finally {
      loading.value = false
    }
  }

  const loadFilesWithSourceType = async (directoryId: number | 'root', sourceType: string) => {
    loading.value = true
    try {
      const params: any = { source_type: sourceType }
      if (directoryId && directoryId !== 'root') {
        params.directory_id = directoryId
      } else if (directoryId === 'root') {
        params.directory_id = 'root'
      }
      const response = await dataManagementApi.getFilesWithParams(params)
      files.value = Array.isArray(response.data) ? response.data : []
    } catch (error) {
      ElMessage.error('加载文件列表失败')
      console.error(error)
      files.value = []
    } finally {
      loading.value = false
    }
  }

  const loadExecutionFiles = async () => {
    loading.value = true
    try {
      const response = await dataManagementApi.getExecutionFiles()
      resultFiles.value = Array.isArray(response.data) ? response.data : []
    } catch (error) {
      ElMessage.error('加载执行文件失败')
      console.error(error)
      resultFiles.value = []
    } finally {
      loading.value = false
    }
  }

  const loadExecutionTree = async () => {
    try {
      const response = await dataManagementApi.getExecutionTree()
      const treeData = Array.isArray(response.data) ? response.data : []
      // 为执行树的每个节点添加 isLeaf 属性
      // 目录有 children，文件没有
      executionTree.value = addIsLeafProperty(treeData)
    } catch (error) {
      ElMessage.error('加载执行目录树失败')
      console.error(error)
      executionTree.value = []
    }
  }
  const loadExecutionSpace = async () => {
    try {
      const response = await dataManagementApi.getMyExecutionSpace()
      executionSpace.value = response.data
    } catch (error) {
      ElMessage.error('加载存储空间信息失败')
      console.error(error)
    }
  }

  const normalizeDirectoryId = (id: unknown): string | number | null => {
    if (typeof id === 'number') return id
    if (typeof id === 'string') {
      if (id.startsWith('dir_')) {
        const parsed = parseInt(id.substring(4), 10)
        return Number.isNaN(parsed) ? null : parsed
      }
      return id
    }
    return null
  }

  const extractDirectoryId = (node: any): string | number | null => {
    if (!node) return null
    const candidates = [
      node.directory_id,
      node.dir_id,
      node.pk,
      node.real_id,
      node.numeric_id,
      node.id
    ]
    for (const candidate of candidates) {
      const normalized = normalizeDirectoryId(candidate)
      if (normalized !== null && normalized !== undefined && normalized !== '') {
        return normalized
      }
    }
    return null
  }

  const getCurrentDirectoryId = (): string | number | undefined => {
    if (!currentDirectory.value) return undefined
    const cached = (currentDirectory.value as any).__resolvedId
    if (cached !== undefined && cached !== null && cached !== '') return cached
    return extractDirectoryId(currentDirectory.value) || undefined
  }

  const loadConversations = async () => {
    try {
      await chatStore.fetchConversations()
      conversations.value = Array.isArray(chatStore.conversations) ? chatStore.conversations : []
    } catch (error) {
      ElMessage.error('加载对话列表失败')
      console.error(error)
      conversations.value = []
    }
  }

  const handleTabChange = (tab: string) => {
    if (tab === 'upload') {
      // 上传标签页：重新加载目录树
      loadDirectoryTree()
      currentDirectory.value = null
      currentFile.value = null
      selectedUploadDirectoryId.value = null
      files.value = []
    } else if (tab === 'result') {
      // 执行标签页：加载执行目录树
      loadExecutionTree()
      conversations.value.length === 0 && loadConversations()
    }
  }

  const handleBackToChat = () => {
    router.back()
  }

  const handleSelectConversation = async (conv: any) => {
    selectedConversation.value = conv
    // TODO: 加载对话对应的执行结果文件
    // 这里需要后端提供相应的接口
    resultFiles.value = []
  }

  const handleNodeClick = async (data: any) => {
    if (data.type === 'file') {
      // 点击文件，加载预览
      const fileObj = {
        id: data.file_id,
        filename: data.name,
        filepath: data.path,
        file_size: data.file_size,
        size_display: data.size_display,
        file_type: data.file_type,
        directory: null,
        created_at: data.created_at,
        updated_at: data.created_at,
        is_deleted: false,
        user: 0
      }
      
      if (activeTab.value === 'result') {
        // 执行目录
        executionCurrentFile.value = fileObj
        executionCurrentDirectory.value = null
      } else {
        // 上传目录
        currentFile.value = fileObj
        // 当选择文件时，需要找出其所在的目录，然后记录到 currentDirectory
        // 这样上传新文件时可以上传到同一目录
        const parentDir = findFileParentDirectory(data.file_id, directoryTree.value)
        currentDirectory.value = parentDir || null
        console.debug('[node-click] selected file', {
          fileId: data.file_id,
          parentDirId: parentDir?.id,
          parentDirName: parentDir?.name
        })
      }
      
      // 加载文件预览
      await loadFilePreview(data.file_id)
    } else {
      // 点击目录，加载文件列表
      if (activeTab.value === 'result') {
        // 执行目录
        executionCurrentDirectory.value = data as DirectoryTree
        executionCurrentFile.value = null
      } else {
        // 上传目录
        currentDirectory.value = data as DirectoryTree
        currentFile.value = null
        selectedUploadDirectoryId.value = extractDirectoryId(data)
      }
      
      filePreview.value = null
      
      // 从 id 中提取纯数字（处理 dir_14 格式）
      let dirId: number | 'root' | null = null
      if (typeof data.id === 'string' && data.id.startsWith('dir_')) {
        dirId = parseInt(data.id.substring(4), 10)
      } else if (typeof data.id === 'number') {
        dirId = data.id
      }
      
      // 判断是在哪个标签页，上传目录使用普通的 loadFiles，执行目录使用带 source_type 的
      if (activeTab.value === 'result') {
        // 执行目录：调用带 source_type 的 API
        if (dirId) {
          await loadFilesWithSourceType(dirId, 'execution')
        }
      } else {
        // 上传目录：使用普通的 API
        if (dirId) {
          ;(currentDirectory.value as any).__resolvedId = dirId
          await loadFiles(dirId)
        }
      }

      console.debug('[directory] selected', {
        rawId: (data as any)?.id,
        extractedId: extractDirectoryId(data),
        keys: Object.keys(data || {})
      })
    }
  }

  const loadFilePreview = async (fileId: number) => {
    previewLoading.value = true
    filePreview.value = null
    try {
      console.log(`Loading preview for file ID: ${fileId}`)
      const response = await dataManagementApi.previewFile(fileId)
      console.log('Preview response:', response.data)
      filePreview.value = response.data
      
      // 如果是图片，加载图片 blob URL
      if (response.data.type === 'image' && response.data.can_preview) {
        try {
          const imageBlob = await dataManagementApi.downloadFile(fileId)
          const blobUrl = URL.createObjectURL(imageBlob.data)
          filePreview.value.imageUrl = blobUrl
        } catch (error) {
          console.error('Load image blob failed:', error)
        }
      }
    } catch (error: any) {
      console.error('Preview error:', error)
      console.error('Error response:', error.response)
      ElMessage.error('加载文件预览失败')
      filePreview.value = null
    } finally {
      previewLoading.value = false
    }
  }

  const handleTreeAreaClick = (event: MouseEvent) => {
    // 检查点击的元素
    const target = event.target as HTMLElement
    
    // 如果点击的不是树节点内容，则取消选中
    // 检查是否点击在节点的可点击区域
    const isClickOnNode = target.closest('.el-tree-node__content')
    const isClickOnButton = target.closest('.el-button')
    
    if (!isClickOnNode && !isClickOnButton) {
      handleClearSelection()
      // 阻止事件冒泡，避免触发其他点击事件
      event.stopPropagation()
    }
  }

  const handleClearSelection = () => {
    if (activeTab.value === 'result') {
      // 执行目录：清除执行目录的选中状态
      executionCurrentDirectory.value = null
      executionCurrentFile.value = null
      if (executionTreeRef.value) {
        executionTreeRef.value.setCurrentKey(null)
      }
      loadExecutionFiles()
    } else {
      // 上传目录：清除上传目录的选中状态
      currentDirectory.value = null
      currentFile.value = null
      selectedUploadDirectoryId.value = null
      if (treeRef.value) {
        treeRef.value.setCurrentKey(null)
      }
      loadFiles('root')
    }
    filePreview.value = null
  }

  const showCreateDirectoryDialog = () => {
    let parentId: number | null = null
    
    // 如果选中了文件，使用文件的父目录
    if (currentFile.value) {
      parentId = currentFile.value.directory || null
    }
    // 如果选中了目录，使用该目录作为父目录
    else if (currentDirectory.value) {
      parentId = selectedUploadDirectoryId.value || getCurrentDirectoryId() || null
    }
    // 否则父目录为空（根目录）
    
    directoryForm.value = {
      name: '',
      parentId: parentId
    }
    createDirectoryVisible.value = true
  }

  const handleCreateDirectory = async () => {
    if (!directoryForm.value.name) {
      ElMessage.warning('请输入目录名称')
      return
    }

    creating.value = true
    try {
      await dataManagementApi.createDirectory(
        directoryForm.value.name,
        directoryForm.value.parentId || undefined
      )
      ElMessage.success('目录创建成功')
      createDirectoryVisible.value = false
      await loadDirectoryTree()
    } catch (error: any) {
      ElMessage.error(error.response?.data?.error || '目录创建失败')
      console.error(error)
    } finally {
      creating.value = false
    }
  }

  const showCreateFileDialog = () => {
    let directoryId: number | null = null
    
    // 如果选中了文件，使用文件的父目录
    if (currentFile.value) {
      directoryId = currentFile.value.directory || null
    }
    // 如果选中了目录，使用该目录
    else if (currentDirectory.value) {
      directoryId = selectedUploadDirectoryId.value || getCurrentDirectoryId() || null
    }
    // 否则为根目录（不传 directory_id）
    
    fileForm.value = {
      name: '',
      directoryId: directoryId,
      content: ''
    }
    createFileVisible.value = true
  }

  const handleCreateFile = async () => {
    if (!fileForm.value.name) {
      ElMessage.warning('请输入文件名')
      return
    }

    creating.value = true
    try {
      // 创建Blob并转换为File对象
      const blob = new Blob([fileForm.value.content], { type: 'text/plain' })
      const file = new File([blob], fileForm.value.name, { type: 'text/plain' })
      
      // UUID 格式 (包含连字符) 使用 directory 字段，纯数字使用 directory_id 字段
      const dirId = fileForm.value.directoryId
      if (dirId && typeof dirId === 'string' && dirId.includes('-')) {
        // UUID 格式
        await dataManagementApi.uploadFile(file, dirId, undefined, undefined, 'directory')
      } else {
        // 纯数字或空值，使用默认逻辑
        await dataManagementApi.uploadFile(file, dirId || undefined)
      }
      ElMessage.success('文件创建成功')
      createFileVisible.value = false
      await loadFiles(fileForm.value.directoryId || 'root')
      await loadExecutionSpace()
    } catch (error: any) {
      ElMessage.error(error.response?.data?.error || '文件创建失败')
      console.error(error)
    } finally {
      creating.value = false
    }
  }

  const handleDeleteDirectory = async (id: number) => {
    try {
      await ElMessageBox.confirm('确认删除该目录？此操作仅删除数据库记录,不会删除物理文件。', '提示', {
        type: 'warning'
      })
      
      await dataManagementApi.deleteDirectory(id)
      ElMessage.success('目录已删除')
      await loadDirectoryTree()
      if (currentDirectory.value?.id === id) {
        currentDirectory.value = null
        await loadFiles('root')
      }
    } catch (error: any) {
      if (error !== 'cancel') {
        ElMessage.error('删除失败')
        console.error(error)
      }
    }
  }

  const handleUploadClick = () => {
    // 文件上传会自动使用当前选中的目录
    fileInput.value?.click()
  }

  const handleFileSelect = async (event: Event) => {
    const target = event.target as HTMLInputElement
    const files = target.files
    if (!files || files.length === 0) return

    // 确定上传目录
    let directoryId: string | number | undefined = undefined
    
    // 优先级：currentDirectory > selectedUploadDirectoryId
    // currentDirectory 在点击文件或目录时设置
    if (currentDirectory.value) {
      directoryId = currentDirectory.value.id
    } else if (selectedUploadDirectoryId.value) {
      directoryId = selectedUploadDirectoryId.value
    }
    // 否则上传到根目录（不传 directory_id）

    console.debug('[upload] start', {
      directoryId,
      currentDirectory: currentDirectory.value?.name,
      currentDirectoryId: currentDirectory.value?.id,
      selectedUploadDirectoryId: selectedUploadDirectoryId.value
    })

    for (let i = 0; i < files.length; i++) {
      try {
        // UUID 格式 (包含连字符) 使用 directory 字段，纯数字使用 directory_id 字段
        if (directoryId && typeof directoryId === 'string' && directoryId.includes('-')) {
          // UUID 格式
          await dataManagementApi.uploadFile(files[i], directoryId, undefined, undefined, 'directory')
        } else {
          // 纯数字或空值，使用默认逻辑
          await dataManagementApi.uploadFile(files[i], directoryId)
        }
        ElMessage.success(`${files[i].name} 上传成功`)
      } catch (error) {
        ElMessage.error(`${files[i].name} 上传失败`)
        console.error(error)
      }
    }

    // 清空input
    target.value = ''
    
    // 刷新文件树、文件列表和存储空间
    await loadDirectoryTree()
    // 根据当前选中状态刷新对应的文件列表
    if (selectedUploadDirectoryId.value) {
      await loadFiles(selectedUploadDirectoryId.value)
    } else if (currentDirectory.value) {
      await loadFiles(currentDirectory.value.id)
    } else {
      await loadFiles('root')
    }
    await loadExecutionSpace()
  }

  const handleDeleteFile = async (id: number) => {
    try {
      await ElMessageBox.confirm('确认删除该文件？此操作仅删除数据库记录,不会删除物理文件。', '提示', {
        type: 'warning'
      })
      
      await dataManagementApi.deleteFile(id)
      ElMessage.success('文件已删除')
      // 刷新文件树和文件列表
      await loadDirectoryTree()
      await loadFiles(currentDirectory.value?.id || 'root')
    } catch (error: any) {
      if (error !== 'cancel') {
        ElMessage.error('删除失败')
        console.error(error)
      }
    }
  }

  const handleSync = async () => {
    syncing.value = true
    try {
      const response = await dataManagementApi.syncFiles()
      ElMessage.success(response.data.message)
      // 同步后重新加载执行目录树（会自动同步execution目录）
      await loadExecutionTree()
      await loadExecutionSpace()
    } catch (error: any) {
      ElMessage.error(error.response?.data?.message || '同步失败')
      console.error(error)
    } finally {
      syncing.value = false
    }
  }

  // Lifecycle
  onMounted(async () => {
    await Promise.all([
      loadDirectoryTree(),
      loadFiles('root'),
      loadExecutionSpace()
    ])
  })

  return {
    // State
    activeTab,
    directoryTree,
    executionTree,
    files,
    resultFiles,
    conversations,
    selectedConversation,
    executionSpace,
    currentDirectory,
    currentFile,
    executionCurrentDirectory,
    executionCurrentFile,
    filePreview,
    previewLoading,
    loading,
    syncing,
    creating,
    createDirectoryVisible,
    createFileVisible,
    directoryForm,
    fileForm,
    fileInput,
    flatDirectories,
    treeRef,
    executionTreeRef,
    
    // Computed
    storageColor,
    
    // Methods
    loadDirectoryTree,
    loadFiles,
    loadExecutionTree,
    loadExecutionFiles,
    loadExecutionSpace,
    loadConversations,
    handleTabChange,
    handleBackToChat,
    handleSelectConversation,
    handleNodeClick,
    handleTreeAreaClick,
    handleClearSelection,
    showCreateDirectoryDialog,
    handleCreateDirectory,
    showCreateFileDialog,
    handleCreateFile,
    handleDeleteDirectory,
    handleUploadClick,
    handleFileSelect,
    handleDeleteFile,
    handleSync,
    formatDate,
    loadFilePreview
  }
}
