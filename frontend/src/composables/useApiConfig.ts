import { computed, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { chatApi, type ApiConfiguration } from '@/services/chat'
import type { FormInstance, FormRules } from 'element-plus'

export function useApiConfig() {
  const configs = ref<ApiConfiguration[]>([])
  const configsLoading = ref(false)
  const dialogVisible = ref(false)
  const dialogLoading = ref(false)
  const formRef = ref<FormInstance>()
  const isEdit = ref(false)
  const dialogTitle = computed(() => (isEdit.value ? '编辑API配置' : '新增API配置'))

  const form = reactive({
    id: null as number | null,
    name: '',
    api_url: '',
    timeout: 300,
    headersText: '{\n  "Content-Type": "application/json"\n}',
    is_active: false
  })

  const rules: FormRules = {
    name: [{ required: true, message: '请输入配置名称', trigger: 'blur' }],
    api_url: [
      { required: true, message: '请输入API地址', trigger: 'blur' },
      { type: 'url', message: '请输入合法的URL地址', trigger: 'blur' }
    ],
    timeout: [{ required: true, message: '请输入超时时间', trigger: 'blur' }]
  }

  const loadConfigs = async () => {
    configsLoading.value = true
    try {
      const response = await chatApi.getApiConfigs()
      const data = response.data as any
      if (Array.isArray(data)) {
        configs.value = data
      } else if (data?.results && Array.isArray(data.results)) {
        configs.value = data.results
      } else {
        configs.value = []
      }
    } catch (error: any) {
      ElMessage.error(error.response?.data?.error || '加载API配置失败')
    } finally {
      configsLoading.value = false
    }
  }

  const openCreateDialog = () => {
    isEdit.value = false
    form.id = null
    form.name = ''
    form.api_url = ''
    form.timeout = 300
    form.headersText = '{\n  "Content-Type": "application/json"\n}'
    form.is_active = false
    dialogVisible.value = true
  }

  const openEditDialog = (row: ApiConfiguration) => {
    isEdit.value = true
    form.id = row.id
    form.name = row.name
    form.api_url = row.api_url
    form.timeout = row.timeout
    form.headersText = JSON.stringify(row.headers || {}, null, 2)
    form.is_active = row.is_active
    dialogVisible.value = true
  }

  const submitConfig = async () => {
    if (!formRef.value) return
    await formRef.value.validate(async (valid) => {
      if (!valid) return
      dialogLoading.value = true
      try {
        let headers = {}
        try {
          headers = form.headersText ? JSON.parse(form.headersText) : {}
        } catch {
          ElMessage.error('请求头必须是合法的JSON')
          dialogLoading.value = false
          return
        }

        if (isEdit.value && form.id) {
          await chatApi.updateApiConfig(form.id, {
            name: form.name,
            api_url: form.api_url,
            timeout: form.timeout,
            headers,
            is_active: form.is_active
          })
          if (form.is_active) {
            await chatApi.setActiveApiConfig(form.id)
          }
        } else {
          const created = await chatApi.createApiConfig({
            name: form.name,
            api_url: form.api_url,
            timeout: form.timeout,
            headers,
            is_active: form.is_active
          })
          if (form.is_active) {
            await chatApi.setActiveApiConfig(created.data.id)
          }
        }
        ElMessage.success('保存成功')
        dialogVisible.value = false
        loadConfigs()
      } catch (error: any) {
        ElMessage.error(error.response?.data?.error || '保存失败')
      } finally {
        dialogLoading.value = false
      }
    })
  }

  const setActive = async (row: ApiConfiguration) => {
    try {
      await chatApi.setActiveApiConfig(row.id)
      ElMessage.success('配置已激活')
      loadConfigs()
    } catch (error: any) {
      ElMessage.error(error.response?.data?.error || '激活失败')
    }
  }

  const deleteConfig = async (row: ApiConfiguration) => {
    try {
      await chatApi.deleteApiConfig(row.id)
      ElMessage.success('删除成功')
      loadConfigs()
    } catch (error: any) {
      ElMessage.error(error.response?.data?.error || '删除失败')
    }
  }

  const activeConfig = computed(() => configs.value.find((item) => item.is_active))

  return {
    configs,
    configsLoading,
    dialogVisible,
    dialogLoading,
    formRef,
    isEdit,
    dialogTitle,
    form,
    rules,
    activeConfig,
    loadConfigs,
    openCreateDialog,
    openEditDialog,
    submitConfig,
    setActive,
    deleteConfig
  }
}
