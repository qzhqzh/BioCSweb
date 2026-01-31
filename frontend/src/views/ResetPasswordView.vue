<template>
  <div class="reset-container">
    <!-- 右上角语言切换 -->
    <div class="language-switcher-wrapper">
      <LanguageSwitcher />
    </div>
    
    <div class="reset-card">
      <div class="reset-header">
        <h1 class="title">重置密码</h1>
        <p class="subtitle">输入您的邮箱，我们将发送新密码</p>
      </div>
      
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        class="reset-form"
        @submit.prevent="handleReset"
      >
        <el-form-item prop="email">
          <el-input
            v-model="form.email"
            placeholder="注册邮箱"
            size="large"
            :prefix-icon="Message"
            @keyup.enter="handleReset"
          />
        </el-form-item>
        
        <el-form-item>
          <el-button
            type="primary"
            size="large"
            style="width: 100%"
            :loading="loading"
            @click="handleReset"
          >
            发送重置邮件
          </el-button>
        </el-form-item>
        
        <div class="form-footer">
          <router-link to="/login" class="link">返回登录</router-link>
        </div>
      </el-form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Message } from '@element-plus/icons-vue'
import LanguageSwitcher from '@/components/LanguageSwitcher.vue'
import { authApi } from '@/services/auth'
import type { FormInstance, FormRules } from 'element-plus'

const router = useRouter()
const formRef = ref<FormInstance>()
const loading = ref(false)

const form = reactive({
  email: ''
})

const rules: FormRules = {
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ]
}

const handleReset = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        await authApi.resetPassword(form.email)
        ElMessage.success('新密码已发送到您的邮箱，请查收')
        setTimeout(() => {
          router.push('/login')
        }, 2000)
      } catch (error: any) {
        const message = error.response?.data?.message || '重置失败，请稍后重试'
        ElMessage.error(message)
      } finally {
        loading.value = false
      }
    }
  })
}
</script>

<style scoped lang="scss">
.reset-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
  position: relative;
}

.language-switcher-wrapper {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 1000;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 8px;
  padding: 4px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.15);
  backdrop-filter: blur(10px);
  
  :deep(.language-button) {
    color: #333;
    
    &:hover {
      background-color: rgba(102, 126, 234, 0.1);
    }
  }
}

.reset-card {
  width: 100%;
  max-width: 400px;
  background: white;
  border-radius: 16px;
  padding: 40px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
}

.reset-header {
  text-align: center;
  margin-bottom: 32px;
  
  .title {
    font-size: 28px;
    font-weight: 600;
    color: #2c3e50;
    margin: 0 0 8px 0;
  }
  
  .subtitle {
    color: #7f8c8d;
    margin: 0;
    font-size: 14px;
  }
}

.reset-form {
  .el-form-item {
    margin-bottom: 18px;
  }
}

.form-footer {
  text-align: center;
  margin-top: 16px;
  
  .link {
    color: #667eea;
    text-decoration: none;
    font-size: 14px;
    
    &:hover {
      text-decoration: underline;
    }
  }
}
</style>
