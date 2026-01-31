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

        <!-- API配置 Tab -->
        <el-tab-pane label="API配置" name="api-config">
          <div class="api-toolbar">
            <div class="api-status">
              当前对话发送到：
              <span class="api-url">
                {{ activeApiConfig?.api_url || '未设置（将使用系统默认）' }}
              </span>
            </div>
            <div class="api-actions">
              <el-button type="primary" @click="openApiCreateDialog">新增配置</el-button>
              <el-button @click="loadApiConfigs">刷新</el-button>
            </div>
          </div>

          <el-table :data="apiConfigs" v-loading="apiConfigsLoading" style="width: 100%">
            <el-table-column prop="name" label="名称" min-width="140" />
            <el-table-column prop="api_url" label="API地址" min-width="280" />
            <el-table-column prop="timeout" label="超时(秒)" width="110" />
            <el-table-column prop="is_active" label="状态" width="90">
              <template #default="scope">
                <el-tag :type="scope.row.is_active ? 'success' : 'info'">
                  {{ scope.row.is_active ? '启用' : '停用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="260">
              <template #default="scope">
                <el-button size="small" @click="openApiEditDialog(scope.row)">编辑</el-button>
                <el-button
                  size="small"
                  type="success"
                  :disabled="scope.row.is_active"
                  @click="setApiActive(scope.row)"
                >
                  设为当前
                </el-button>
                <el-button size="small" type="danger" @click="deleteApiConfig(scope.row)">删除</el-button>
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

    <!-- API配置对话框 -->
    <el-dialog v-model="apiDialogVisible" :title="apiDialogTitle" width="520px">
      <el-form ref="apiFormRef" :model="apiForm" :rules="apiRules" label-width="100px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="apiForm.name" />
        </el-form-item>
        <el-form-item label="API地址" prop="api_url">
          <el-input v-model="apiForm.api_url" placeholder="http://localhost:8000/api/chat/fake-public-api/" />
        </el-form-item>
        <el-form-item label="超时" prop="timeout">
          <el-input v-model.number="apiForm.timeout" type="number" />
        </el-form-item>
        <el-form-item label="请求头" prop="headersText">
          <el-input v-model="apiForm.headersText" type="textarea" :rows="5" />
        </el-form-item>
        <el-form-item label="启用" prop="is_active">
          <el-switch v-model="apiForm.is_active" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="apiDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="apiDialogLoading" @click="submitApiConfig">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useProfile } from '@/composables/useProfile'
import { usePassword } from '@/composables/usePassword'
import { useAdmin } from '@/composables/useAdmin'
import { useApiConfig } from '@/composables/useApiConfig'

const activeTab = ref('profile')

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

// API配置功能
const {
  configs: apiConfigs,
  configsLoading: apiConfigsLoading,
  dialogVisible: apiDialogVisible,
  dialogLoading: apiDialogLoading,
  formRef: apiFormRef,
  dialogTitle: apiDialogTitle,
  form: apiForm,
  rules: apiRules,
  activeConfig: activeApiConfig,
  loadConfigs: loadApiConfigs,
  openCreateDialog: openApiCreateDialog,
  openEditDialog: openApiEditDialog,
  submitConfig: submitApiConfig,
  setActive: setApiActive,
  deleteConfig: deleteApiConfig
} = useApiConfig()

onMounted(() => {
  initForm()
})

// 监听tab切换，确保切换到用户管理tab时加载数据
watch(activeTab, (newTab) => {
  if (newTab === 'admin' && isAdmin.value) {
    loadUsers()
  }
  if (newTab === 'api-config') {
    loadApiConfigs()
  }
})
</script>

<style scoped lang="scss">
@import './ProfileView.scss';
</style>
