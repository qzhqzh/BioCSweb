<template>
  <div class="language-switcher">
    <!-- 语言切换按钮 -->
    <el-dropdown @command="handleCommand" :popper-class="'language-dropdown'">
      <div class="language-button">
        <el-icon class="language-icon">
          <svg viewBox="0 0 1024 1024" xmlns="http://www.w3.org/2000/svg" width="1em" height="1em">
            <path fill="currentColor" d="M512 64C264.6 64 64 264.6 64 512s200.6 448 448 448 448-200.6 448-448S759.4 64 512 64zm0 820c-205.4 0-372-166.6-372 -372s166.6-372 372-372 372 166.6 372 372-166.6 372-372 372zm0-620c-136.8 0-248 111.2-248 248s111.2 248 248 248 248-111.2 248-248-111.2-248-248-248z"/>
            <path fill="currentColor" d="M512 416c-53 0-96 43-96 96s43 96 96 96 96-43 96-96-43-96-96-96z"/>
          </svg>
        </el-icon>
        <span>{{ localeStore.getCurrentLocaleLabel }}</span>
        <el-icon class="el-icon--right">
          <CaretBottom />
        </el-icon>
      </div>
      <template #dropdown>
        <el-dropdown-menu>
          <el-dropdown-item 
            v-for="item in localeStore.getLocales" 
            :key="item.code"
            :command="item.code"
            :class="{ 'active': localeStore.currentLocale === item.code }"
          >
            {{ item.label }}
          </el-dropdown-item>
        </el-dropdown-menu>
      </template>
    </el-dropdown>
  </div>
</template>

<script setup lang="ts">
import { useLocaleStore } from '@/stores/locale'
import { CaretBottom } from '@element-plus/icons-vue'

const localeStore = useLocaleStore()

const handleCommand = (command: string) => {
  localeStore.setLocale(command)
}
</script>

<style scoped lang="scss">
.language-switcher {
  display: flex;
  align-items: center;

  .language-button {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 8px 12px;
    cursor: pointer;
    border-radius: 4px;
    transition: all 0.3s ease;
    font-size: 14px;

    &:hover {
      background-color: rgba(0, 0, 0, 0.05);
    }

    .language-icon {
      font-size: 16px;
      display: flex;
      align-items: center;
    }

    .el-icon--right {
      font-size: 12px;
      margin-left: 4px;
    }
  }
}

:deep(.language-dropdown) {
  .el-dropdown-menu__item {
    &.active {
      color: var(--el-color-primary);
      font-weight: 500;

      &::before {
        content: '✓';
        margin-right: 4px;
      }
    }
  }
}
</style>
