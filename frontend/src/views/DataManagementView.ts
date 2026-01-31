import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { dataManagementApi, type UserFile, type DirectoryTree, type ExecutionSpace } from '@/services/dataManagement'
import { useChatStore } from '@/stores/chat'
import { formatDate } from '@/utils/format'

export function useDataManagement() {
  // State
  const chatStore = useChatStore()
  const activeTab = ref('upload')
  const directoryTree = ref<DirectoryTree[]>([])
  const files = ref<UserFile[]>([])
  const resultFiles = ref<UserFile[]>([])
  const conversations = ref<any[]>([])
  const selectedConversation = ref<any>(null)
  const executionSpace = ref<ExecutionSpace | null>(null)
  const currentDirectory = ref<DirectoryTree | null>(null)
  const currentFile = ref<UserFile | null>(null)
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

  const addIsLeafProperty = (nodes: any[]): any[] => {
    return nodes.map(node => ({
      ...node,
      isLeaf: node.type === 'file',
      children: node.children ? addIsLeafProperty(node.children) : []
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

  const loadFiles = async (directoryId?: number | 'root') => {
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

  const loadExecutionSpace = async () => {
    try {
      const response = await dataManagementApi.getMyExecutionSpace()
      executionSpace.value = response.data
    } catch (error) {
      ElMessage.error('加载存储空间信息失败')
      console.error(error)
    }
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
    if (tab === 'result' && conversations.value.length === 0) {
      loadConversations()
    }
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
      currentFile.value = {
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
      currentDirectory.value = null
      
      // 加载文件预览
      await loadFilePreview(data.file_id)
    } else {
      // 点击目录，加载文件列表
      currentDirectory.value = data as DirectoryTree
      currentFile.value = null
      filePreview.value = null
      loadFiles(data.id)
    }
  }

  const loadFilePreview = async (fileId: number) => {
    previewLoading.value = true
    filePreview.value = null
    try {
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
    } catch (error) {
      ElMessage.error('加载文件预览失败')
      console.error(error)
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
    currentDirectory.value = null
    currentFile.value = null
    // 清除树的高亮
    if (treeRef.value) {
      treeRef.value.setCurrentKey(null)
    }
    // 刷新根目录文件列表
    loadFiles('root')
  }

  const showCreateDirectoryDialog = () => {
    let parentId: number | null = null
    
    // 如果选中了文件，使用文件的父目录
    if (currentFile.value) {
      parentId = currentFile.value.directory || null
    }
    // 如果选中了目录，使用该目录作为父目录
    else if (currentDirectory.value) {
      parentId = currentDirectory.value.id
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
      directoryId = currentDirectory.value.id
    }
    // 否则为根目录
    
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
      
      await dataManagementApi.uploadFile(file, fileForm.value.directoryId || undefined)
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
    let directoryId: number | undefined = undefined
    
    // 如果选中了文件，使用文件的父目录
    if (currentFile.value) {
      directoryId = currentFile.value.directory || undefined
    }
    // 如果选中了目录，使用该目录
    else if (currentDirectory.value) {
      directoryId = currentDirectory.value.id
    }
    // 否则上传到根目录

    for (let i = 0; i < files.length; i++) {
      try {
        await dataManagementApi.uploadFile(files[i], directoryId)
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
    if (currentDirectory.value) {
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
      await loadFiles(currentDirectory.value?.id || 'root')
      await loadExecutionSpace()
    } catch (error) {
      ElMessage.error('同步失败')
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
    files,
    resultFiles,
    conversations,
    selectedConversation,
    executionSpace,
    currentDirectory,
    currentFile,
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
    
    // Computed
    storageColor,
    
    // Methods
    loadDirectoryTree,
    loadFiles,
    loadExecutionSpace,
    loadConversations,
    handleTabChange,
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
