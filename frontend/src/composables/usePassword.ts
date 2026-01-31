import { ref, reactive } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import { authApi } from '@/services/auth'
import type { FormInstance, FormRules } from 'element-plus'

export function usePassword() {
  const authStore = useAuthStore()

  const passwordFormRef = ref<FormInstance>()
  const passwordLoading = ref(false)

  const passwordForm = reactive({
    oldPassword: '',
    newPassword: '',
    confirmPassword: ''
  })

  const validatePasswordConfirm = (rule: any, value: any, callback: any) => {
    if (value !== passwordForm.newPassword) {
      callback(new Error('两次输入的密码不一致'))
    } else {
      callback()
    }
  }

  const passwordRules: FormRules = {
    oldPassword: [{ required: true, message: '请输入当前密码', trigger: 'blur' }],
    newPassword: [
      { required: true, message: '请输入新密码', trigger: 'blur' },
      { min: 8, message: '密码长度至少8位', trigger: 'blur' }
    ],
    confirmPassword: [
      { required: true, message: '请确认新密码', trigger: 'blur' },
      { validator: validatePasswordConfirm, trigger: 'blur' }
    ]
  }

  const clearPasswordForm = () => {
    passwordForm.oldPassword = ''
    passwordForm.newPassword = ''
    passwordForm.confirmPassword = ''
    passwordFormRef.value?.clearValidate()
  }

  const handleChangePassword = async () => {
    if (!passwordFormRef.value) return
    await passwordFormRef.value.validate(async (valid) => {
      if (valid) {
        passwordLoading.value = true
        try {
          await authApi.changePassword(passwordForm.oldPassword, passwordForm.newPassword)
          ElMessage.success('密码修改成功！')
          clearPasswordForm()
        } catch (error: any) {
          const message = error.response?.data?.message || '密码修改失败'
          ElMessage.error(message)
        } finally {
          passwordLoading.value = false
        }
      }
    })
  }

  const handleResetPassword = async () => {
    if (!authStore.user) return
    try {
      await ElMessageBox.confirm(
        `确认向 ${authStore.user.email} 发送重置密码邮件？`,
        '重置密码',
        { confirmButtonText: '确认', cancelButtonText: '取消', type: 'warning' }
      )
      await authApi.resetPassword(authStore.user.email)
      ElMessage.success('新密码已发送到您的邮箱，请查收')
      clearPasswordForm()
    } catch (error: any) {
      if (error?.action === 'cancel') {
        ElMessage.info('已取消重置密码')
      } else {
        const message = error.response?.data?.message || '重置密码失败'
        ElMessage.error(message)
      }
    }
  }

  return {
    passwordFormRef,
    passwordLoading,
    passwordForm,
    passwordRules,
    clearPasswordForm,
    handleChangePassword,
    handleResetPassword
  }
}
