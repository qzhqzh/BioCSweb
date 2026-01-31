<template>
  <div class="app-header">
    <div class="header-left">
      <h1 class="app-title">BioCS</h1>
    </div>
    <div class="header-right">
      <LanguageSwitcher />
      <el-dropdown
        class="user-dropdown"
        popper-class="user-dropdown-popper"
        @command="handleUserAction"
      >
        <div class="user-info">
          <el-avatar :size="32">{{ authStore.user?.username?.[0] || 'U' }}</el-avatar>
          <span>{{ authStore.user?.username || 'User' }}</span>
        </div>
        <template #dropdown>
          <el-dropdown-menu class="user-dropdown-menu">
            <el-dropdown-item command="profile">{{ $t('auth.profile') }}</el-dropdown-item>
            <el-dropdown-item command="logout" divided>{{ $t('common.logout') }}</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import LanguageSwitcher from './LanguageSwitcher.vue'

const router = useRouter()
const authStore = useAuthStore()

const handleUserAction = (command: string) => {
  if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'logout') {
    authStore.logout()
    router.push('/login')
  }
}
</script>

<style scoped lang="scss">
.app-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 20px;
  background-color: white;
  border-bottom: 1px solid #e4e7eb;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);

  .header-left {
    display: flex;
    align-items: center;

    .app-title {
      margin: 0;
      font-size: 24px;
      font-weight: bold;
      color: var(--el-color-primary);
      letter-spacing: 1px;
    }
  }

  .header-right {
    display: flex;
    align-items: center;
    gap: 16px;

    .user-dropdown {
      cursor: pointer;

      .user-info {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 4px 8px;
        border-radius: 4px;
        transition: all 0.3s ease;

        &:hover {
          background-color: rgba(0, 0, 0, 0.05);
        }

        span {
          font-size: 14px;
          color: var(--el-text-color-regular);
        }
      }
    }
  }
}

:deep(.user-dropdown-popper) {
  .user-dropdown-menu {
    .el-dropdown-menu__item {
      font-size: 14px;
    }
  }
}
</style>
