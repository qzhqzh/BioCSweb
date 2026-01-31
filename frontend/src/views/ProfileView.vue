<template>
  <div class="profile-container">
    <el-card class="profile-card">
      <template #header>
        <div class="card-header">
          <span>{{ $t('messages.accountManagement') }}</span>
          <el-button text @click="handleBack">{{ $t('messages.goBack') }}</el-button>
        </div>
      </template>

      <el-tabs v-model="activeTab" class="profile-tabs">
        <!-- 个人资料 Tab -->
        <el-tab-pane :label="$t('messages.personalInfo')" name="profile">
          <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
            <el-form-item :label="$t('auth.username')">
              <el-input v-model="form.username" disabled />
            </el-form-item>

            <el-form-item :label="$t('auth.email')" prop="email">
              <el-input v-model="form.email" />
            </el-form-item>

            <el-form-item :label="$t('messages.personalIntroduction')" prop="bio">
              <el-input v-model="form.bio" type="textarea" :rows="4" maxlength="500" show-word-limit />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" :loading="loading" @click="handleUpdate">{{ $t('messages.updateProfile') }}</el-button>
              <el-button @click="handleBack">{{ $t('common.cancel') }}</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 修改密码 Tab -->
        <el-tab-pane :label="$t('messages.changePassword')" name="password">
          <el-form ref="passwordFormRef" :model="passwordForm" :rules="passwordRules" label-width="100px">
            <el-form-item :label="$t('messages.currentPassword')" prop="oldPassword">
              <el-input v-model="passwordForm.oldPassword" type="password" show-password :placeholder="$t('messages.pleaseInputCurrentPassword')" />
            </el-form-item>

            <el-form-item :label="$t('messages.newPassword')" prop="newPassword">
              <el-input v-model="passwordForm.newPassword" type="password" show-password :placeholder="$t('messages.pleaseInputNewPassword')" />
            </el-form-item>

            <el-form-item :label="$t('messages.confirmPassword')" prop="confirmPassword">
              <el-input v-model="passwordForm.confirmPassword" type="password" show-password :placeholder="$t('messages.pleaseInputConfirmPassword')" />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" :loading="passwordLoading" @click="handleChangePassword">{{ $t('messages.changePassword') }}</el-button>
              <el-button @click="clearPasswordForm">{{ $t('messages.clearForm') }}</el-button>
              <el-button @click="handleResetPassword">{{ $t('messages.resetPassword') }}</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 用户管理 Tab (仅superuser可见) -->
        <el-tab-pane v-if="isAdmin" :label="$t('messages.userManagement')" name="admin">
          <div class="admin-toolbar">
            <el-input v-model="searchText" :placeholder="$t('messages.searchUsername')" clearable @clear="loadUsers" @change="handleSearch" />
            <el-button type="primary" @click="openCreateDialog">{{ $t('messages.addUser') }}</el-button>
            <el-button @click="loadUsers">{{ $t('messages.refreshList') }}</el-button>
          </div>

          <el-table :data="users" v-loading="usersLoading" style="width: 100%">
            <el-table-column prop="id" :label="$t('messages.userId')" width="70" />
            <el-table-column prop="username" :label="$t('auth.username')" />
            <el-table-column prop="email" :label="$t('auth.email')" />
            <el-table-column prop="is_active" :label="$t('messages.userStatus')" width="90">
              <template #default="scope">
                <el-tag :type="scope.row.is_active ? 'success' : 'danger'">
                  {{ scope.row.is_active ? $t('messages.enabled') : $t('messages.disabled') }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column :label="$t('common.edit')" width="260">
              <template #default="scope">
                <el-button size="small" @click="openEditDialog(scope.row)">{{ $t('common.edit') }}</el-button>
                <el-button size="small" type="warning" @click="toggleUser(scope.row)">
                  {{ scope.row.is_active ? $t('messages.disabled') : $t('messages.enabled') }}
                </el-button>
                <el-button size="small" type="danger" @click="resetUserPassword(scope.row)">{{ $t('messages.resetPassword') }}</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <!-- API配置 Tab -->
        <el-tab-pane :label="$t('messages.apiConfig')" name="api-config">
          <div class="api-toolbar">
            <div class="api-status">
              {{ $t('messages.sendTo') }}
              <span class="api-url">
                {{ activeApiConfig?.api_url || $t('messages.notSet') }}
              </span>
            </div>
            <div class="api-actions">
              <el-button type="primary" @click="openApiCreateDialog">{{ $t('messages.addConfig') }}</el-button>
              <el-button @click="loadApiConfigs">{{ $t('common.refresh') }}</el-button>
            </div>
          </div>

          <el-table :data="apiConfigs" v-loading="apiConfigsLoading" style="width: 100%">
            <el-table-column prop="name" :label="$t('messages.configName')" min-width="140" />
            <el-table-column prop="api_url" :label="$t('messages.apiUrl')" min-width="280" />
            <el-table-column prop="timeout" :label="$t('messages.timeout')" width="110" />
            <el-table-column prop="is_active" :label="$t('messages.status')" width="90">
              <template #default="scope">
                <el-tag :type="scope.row.is_active ? 'success' : 'info'">
                  {{ scope.row.is_active ? $t('messages.enabled') : $t('messages.disable') }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column :label="$t('common.edit')" width="260">
              <template #default="scope">
                <el-button size="small" @click="openApiEditDialog(scope.row)">{{ $t('common.edit') }}</el-button>
                <el-button
                  size="small"
                  type="success"
                  :disabled="scope.row.is_active"
                  @click="setApiActive(scope.row)"
                >
                  {{ $t('messages.setAsCurrent') }}
                </el-button>
                <el-button size="small" type="danger" @click="deleteApiConfig(scope.row)">{{ $t('common.delete') }}</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <!-- 用户编辑/新增对话框 -->
    <el-dialog v-model="userDialogVisible" :title="userDialogTitle" width="400px">
      <el-form ref="userFormRef" :model="userForm" :rules="userRules" label-width="90px">
        <el-form-item :label="$t('auth.username')" prop="username">
          <el-input v-model="userForm.username" :disabled="isEdit" />
        </el-form-item>
        <el-form-item :label="$t('auth.email')" prop="email">
          <el-input v-model="userForm.email" />
        </el-form-item>
        <el-form-item :label="$t('messages.status')" prop="is_active" v-if="isEdit">
          <el-switch v-model="userForm.is_active" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="userDialogVisible = false">{{ $t('common.cancel') }}</el-button>
        <el-button type="primary" :loading="userDialogLoading" @click="submitUser">{{ $t('common.save') }}</el-button>
      </template>
    </el-dialog>

    <!-- API配置对话框 -->
    <el-dialog v-model="apiDialogVisible" :title="apiDialogTitle" width="520px">
      <el-form ref="apiFormRef" :model="apiForm" :rules="apiRules" label-width="100px">
        <el-form-item :label="$t('messages.configName')" prop="name">
          <el-input v-model="apiForm.name" />
        </el-form-item>
        <el-form-item :label="$t('messages.apiUrl')" prop="api_url">
          <el-input v-model="apiForm.api_url" placeholder="http://localhost:8000/api/chat/fake-public-api/" />
        </el-form-item>
        <el-form-item :label="$t('messages.timeout')" prop="timeout">
          <el-input v-model.number="apiForm.timeout" type="number" />
        </el-form-item>
        <el-form-item :label="$t('messages.headers')" prop="headersText">
          <el-input v-model="apiForm.headersText" type="textarea" :rows="5" />
        </el-form-item>
        <el-form-item :label="$t('messages.enabled')" prop="is_active">
          <el-switch v-model="apiForm.is_active" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="apiDialogVisible = false">{{ $t('common.cancel') }}</el-button>
        <el-button type="primary" :loading="apiDialogLoading" @click="submitApiConfig">{{ $t('common.save') }}</el-button>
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
