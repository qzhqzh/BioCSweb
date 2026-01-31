import { ref, reactive } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import { authApi } from '@/services/auth'
import type { FormInstance, FormRules } from 'element-plus'

export function usePassword() {
  const authStore = useAuthStore()
  const { t } = useI18n()

  const passwordFormRef = ref<FormInstance>()
  const passwordLoading = ref(false)

  const passwordForm = reactive({
    oldPassword: '',
    newPassword: '',
    confirmPassword: ''
  })

  const validatePasswordConfirm = (rule: any, value: any, callback: any) => {
    if (value !== passwordForm.newPassword) {
      callback(new Error(t('validation.passwordMismatch')))
    } else {
      callback()
    }
  }

  const passwordRules: FormRules = {
    oldPassword: [{ required: true, message: t('messages.pleaseInputCurrentPassword'), trigger: 'blur' }],
    newPassword: [
      { required: true, message: t('messages.pleaseInputNewPassword'), trigger: 'blur' },
      { min: 8, message: t('validation.minLength', { n: 8 }), trigger: 'blur' }
    ],
    confirmPassword: [
      { required: true, message: t('messages.pleaseInputConfirmPassword'), trigger: 'blur' },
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
          ElMessage.success(t('auth.passwordChangeSuccess') || '密码修改成功！')
          clearPasswordForm()
        } catch (error: any) {
          const message = error.response?.data?.message || t('auth.passwordChangeFailed') || '密码修改失败'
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
        t('messages.resetPasswordConfirm', { email: authStore.user.email }) || `确认向 ${authStore.user.email} 发送重置密码邮件？`,
        t('messages.resetPassword'),
        { confirmButtonText: t('common.confirm'), cancelButtonText: t('common.cancel'), type: 'warning' }
      )
      await authApi.resetPassword(authStore.user.email)
      ElMessage.success(t('auth.passwordResetSuccess') || '新密码已发送到您的邮箱，请查收')
      clearPasswordForm()
    } catch (error: any) {
      if (error?.action === 'cancel') {
        ElMessage.info(t('messages.resetPasswordCancelled') || '已取消重置密码')
      } else {
        const message = error.response?.data?.message || t('auth.passwordResetFailed') || '重置密码失败'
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
