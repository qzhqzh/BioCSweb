import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import { authApi } from '@/services/auth'
import type { FormInstance, FormRules } from 'element-plus'

export function useProfile() {
  const router = useRouter()
  const authStore = useAuthStore()
  const { t } = useI18n()

  const formRef = ref<FormInstance>()
  const loading = ref(false)

  const form = reactive({
    username: '',
    email: '',
    bio: ''
  })

  const rules: FormRules = {
    email: [
      { required: true, message: t('validation.required'), trigger: 'blur' },
      { type: 'email', message: t('validation.emailFormat'), trigger: 'blur' }
    ]
  }

  const initForm = () => {
    if (authStore.user) {
      form.username = authStore.user.username
      form.email = authStore.user.email
      form.bio = authStore.user.bio || ''
    }
  }

  const handleUpdate = async () => {
    if (!formRef.value) return
    await formRef.value.validate(async (valid) => {
      if (valid) {
        loading.value = true
        try {
          await authStore.updateProfile({ email: form.email, bio: form.bio })
        } finally {
          loading.value = false
        }
      }
    })
  }

  const handleBack = () => {
    router.push('/')
  }

  return {
    formRef,
    loading,
    form,
    rules,
    initForm,
    handleUpdate,
    handleBack
  }
}
