<template>
  <div class="profile-container">
    <el-card class="profile-card">
      <template #header>
        <div class="card-header">
          <span>账号管理</span>
          <el-button text @click="handleBack">返回</el-button>
        </div>
      </template>

      <el-tabs v-model="activeTab" class="profile-tabs">
        <!-- 个人资料 Tab -->
        <el-tab-pane label="个人资料" name="profile">
          <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
            <el-form-item label="用户名">
              <el-input v-model="form.username" disabled />
            </el-form-item>

            <el-form-item label="邮箱" prop="email">
              <el-input v-model="form.email" />
            </el-form-item>

            <el-form-item label="个人简介" prop="bio">
              <el-input v-model="form.bio" type="textarea" :rows="4" maxlength="500" show-word-limit />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" :loading="loading" @click="handleUpdate">更新资料</el-button>
              <el-button @click="handleBack">取消</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 修改密码 Tab -->
        <el-tab-pane label="修改密码" name="password">
          <el-form ref="passwordFormRef" :model="passwordForm" :rules="passwordRules" label-width="100px">
            <el-form-item label="当前密码" prop="oldPassword">
              <el-input v-model="passwordForm.oldPassword" type="password" show-password placeholder="请输入当前密码" />
            </el-form-item>

            <el-form-item label="新密码" prop="newPassword">
              <el-input v-model="passwordForm.newPassword" type="password" show-password placeholder="请输入新密码 (至少8位)" />
            </el-form-item>

            <el-form-item label="确认密码" prop="confirmPassword">
              <el-input v-model="passwordForm.confirmPassword" type="password" show-password placeholder="请再次输入新密码" />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" :loading="passwordLoading" @click="handleChangePassword">修改密码</el-button>
              <el-button @click="clearPasswordForm">清空</el-button>
              <el-button @click="handleResetPassword">重置密码</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 用户管理 Tab (仅superuser可见) -->
        <el-tab-pane v-if="isAdmin" label="用户管理" name="admin">
          <div class="admin-toolbar">
            <el-input v-model="searchText" placeholder="搜索用户名或邮箱" clearable @clear="loadUsers" @change="handleSearch" />
            <el-button type="primary" @click="openCreateDialog">新增用户</el-button>
            <el-button @click="loadUsers">刷新列表</el-button>
          </div>

          <el-table :data="users" v-loading="usersLoading" style="width: 100%">
            <el-table-column prop="id" label="ID" width="70" />
            <el-table-column prop="username" label="用户名" />
            <el-table-column prop="email" label="邮箱" />
            <el-table-column prop="is_active" label="状态" width="90">
              <template #default="scope">
                <el-tag :type="scope.row.is_active ? 'success' : 'danger'">
                  {{ scope.row.is_active ? '启用' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="260">
              <template #default="scope">
                <el-button size="small" @click="openEditDialog(scope.row)">编辑</el-button>
                <el-button size="small" type="warning" @click="toggleUser(scope.row)">
                  {{ scope.row.is_active ? '禁用' : '启用' }}
                </el-button>
                <el-button size="small" type="danger" @click="resetUserPassword(scope.row)">重置密码</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <!-- 用户编辑/新增对话框 -->
    <el-dialog v-model="userDialogVisible" :title="userDialogTitle" width="400px">
      <el-form ref="userFormRef" :model="userForm" :rules="userRules" label-width="90px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="userForm.username" :disabled="isEdit" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="userForm.email" />
        </el-form-item>
        <el-form-item label="状态" prop="is_active" v-if="isEdit">
          <el-switch v-model="userForm.is_active" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="userDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="userDialogLoading" @click="submitUser">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useProfile } from '@/composables/useProfile'
import { usePassword } from '@/composables/usePassword'
import { useAdmin } from '@/composables/useAdmin'

const activeTab = ref('profile')
const authStore = useAuthStore()

// 个人资料功能
const {
  formRef,
  loading,
  form,
  rules,
  initForm,
  handleUpdate,
  handleBack
} = useProfile()

// 密码管理功能
const {
  passwordFormRef,
  passwordLoading,
  passwordForm,
  passwordRules,
  clearPasswordForm,
  handleChangePassword,
  handleResetPassword
} = usePassword()

// 管理员功能
const {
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
} = useAdmin()

onMounted(() => {
  console.log('ProfileView mounted, isAdmin:', isAdmin.value)
  console.log('Current user:', authStore.user)
  initForm()
  if (isAdmin.value) {
    console.log('User is admin, loading users on mount')
    loadUsers()
  }
})

// 监听tab切换，确保切换到用户管理tab时加载数据
watch(activeTab, (newTab) => {
  console.log('Tab changed to:', newTab, 'isAdmin:', isAdmin.value)
  if (newTab === 'admin' && isAdmin.value) {
    console.log('Loading users after tab change')
    loadUsers()
  }
})
</script>

<style scoped lang="scss">
@import './ProfileView.scss';
</style>
