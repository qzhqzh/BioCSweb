import { ref, reactive, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import { authApi } from '@/services/auth'
import type { FormInstance, FormRules } from 'element-plus'

export function useAdmin() {
  const authStore = useAuthStore()

  const users = ref<any[]>([])
  const usersLoading = ref(false)
  const searchText = ref('')
  const userDialogVisible = ref(false)
  const userDialogLoading = ref(false)
  const userFormRef = ref<FormInstance>()
  const isEdit = ref(false)
  const userDialogTitle = computed(() => (isEdit.value ? '编辑用户' : '新增用户'))

  const isAdmin = computed(() => !!authStore.user?.is_superuser)

  const userForm = reactive({
    id: null as number | null,
    username: '',
    email: '',
    is_active: true
  })

  const userRules: FormRules = {
    username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
    email: [
      { required: true, message: '请输入邮箱', trigger: 'blur' },
      { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
    ]
  }

  const loadUsers = async () => {
    if (!isAdmin.value) {
      console.log('Not admin, skipping load users')
      return
    }
    console.log('Starting to load users...')
    console.log('Before set loading: usersLoading =', usersLoading.value)
    usersLoading.value = true
    console.log('After set loading: usersLoading =', usersLoading.value)
    
    try {
      const searchParam = searchText.value.trim()
      console.log('Search param:', searchParam)
      const response = await authApi.adminListUsers(searchParam || undefined)
      console.log('Full response:', response)
      console.log('Response data:', response.data)
      console.log('Response data type:', typeof response.data)
      
      // 后端返回的是分页对象 {count, next, previous, results}
      let userList: any[] = []
      if (response.data.results && Array.isArray(response.data.results)) {
        userList = response.data.results
        console.log('Got users from results field, length:', userList.length)
      } else if (Array.isArray(response.data)) {
        userList = response.data
        console.log('Got users from data directly, length:', userList.length)
      } else {
        console.error('Response data format unexpected:', response.data)
      }
      
      users.value = userList
      console.log('Final users.value.length:', users.value.length)
    } catch (error: any) {
      console.error('Failed to load users - Error:', error)
      console.error('Error response:', error.response)
      console.error('Error message:', error.message)
      ElMessage.error('加载用户列表失败: ' + (error.response?.data?.message || error.message))
      users.value = []
    } finally {
      console.log('In finally block, setting usersLoading to false')
      usersLoading.value = false
      console.log('After finally: usersLoading =', usersLoading.value)
      console.log('After finally: users.length =', users.value.length)
    }
  }

  let searchTimeout: number | null = null
  const handleSearch = () => {
    if (searchTimeout) {
      clearTimeout(searchTimeout)
    }
    searchTimeout = window.setTimeout(() => {
      loadUsers()
    }, 300)
  }

  const openCreateDialog = () => {
    isEdit.value = false
    userForm.id = null
    userForm.username = ''
    userForm.email = ''
    userForm.is_active = true
    userDialogVisible.value = true
  }

  const openEditDialog = (row: any) => {
    isEdit.value = true
    userForm.id = row.id
    userForm.username = row.username
    userForm.email = row.email
    userForm.is_active = row.is_active
    userDialogVisible.value = true
  }

  const submitUser = async () => {
    if (!userFormRef.value) return
    await userFormRef.value.validate(async (valid) => {
      if (!valid) return
      userDialogLoading.value = true
      try {
        if (isEdit.value && userForm.id) {
          await authApi.adminUpdateUser(userForm.id, {
            email: userForm.email,
            is_active: userForm.is_active
          })
        } else {
          await authApi.adminCreateUser({
            username: userForm.username,
            email: userForm.email
          })
        }
        ElMessage.success('保存成功')
        userDialogVisible.value = false
        loadUsers()
      } catch (error: any) {
        const message = error.response?.data?.error || '保存失败'
        ElMessage.error(message)
      } finally {
        userDialogLoading.value = false
      }
    })
  }

  const toggleUser = async (row: any) => {
    try {
      await authApi.adminToggleUser(row.id, !row.is_active)
      ElMessage.success('用户状态已更新')
      loadUsers()
    } catch (error: any) {
      const message = error.response?.data?.error || '更新失败'
      ElMessage.error(message)
    }
  }

  const resetUserPassword = async (row: any) => {
    try {
      await ElMessageBox.confirm(
        `确认向 ${row.email} 发送重置密码邮件？`,
        '重置密码',
        { confirmButtonText: '确认', cancelButtonText: '取消', type: 'warning' }
      )
      await authApi.adminResetPassword(row.id)
      ElMessage.success('新密码已发送到用户邮箱')
    } catch (error: any) {
      if (error?.action === 'cancel') {
        ElMessage.info('已取消重置密码')
      } else {
        const message = error.response?.data?.error || '重置失败'
        ElMessage.error(message)
      }
    }
  }

  return {
    users,
    usersLoading,
    searchText,
    userDialogVisible,
    userDialogLoading,
    userFormRef,
    isEdit,
    userDialogTitle,
    userForm,
    userRules,
    isAdmin,
    loadUsers,
    handleSearch,
    openCreateDialog,
    openEditDialog,
    submitUser,
    toggleUser,
    resetUserPassword
  }
}
