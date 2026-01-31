<template>
  <div class="data-management">
    <el-card class="header-card">
      <template #header>
        <div class="card-header">
          <span>数据管理</span>
        </div>
      </template>

      <!-- 存储空间信息 -->
      <div class="storage-info">
        <el-progress :percentage="executionSpace?.storage_usage_percent || 0" :color="storageColor" />
        <div class="storage-text">
          <span>已使用: {{ executionSpace?.storage_display }}</span>
          <span class="workspace-path">工作空间: {{ executionSpace?.workspace_path }}</span>
        </div>
      </div>
    </el-card>

    <!-- 标签页区分上传目录和执行目录 -->
    <el-tabs v-model="activeTab" @tab-change="handleTabChange">
      <el-tab-pane label="上传目录" name="upload">
        <div class="content-wrapper">
      <!-- 左侧目录树 -->
      <el-card class="tree-card" @click.self="handleClearSelection">
        <template #header>
          <div class="section-title">
            <div style="display: flex; align-items: center; gap: 8px;">
              <el-icon><Folder /></el-icon>
              <span>目录结构</span>
              <el-tag v-if="currentDirectory" size="small" closable @close="handleClearSelection" style="margin-left: 8px;">
                {{ currentDirectory.name }}
              </el-tag>
            </div>
            <div class="header-actions">
              <el-button text @click="showCreateDirectoryDialog" title="新建文件夹">
                <el-icon :size="18"><FolderAdd /></el-icon>
              </el-button>
              <el-button text @click="handleUploadClick" title="上传文件">
                <el-icon :size="18"><DocumentAdd /></el-icon>
              </el-button>
            </div>
          </div>
        </template>
        
        <div class="tree-container" @click="handleTreeAreaClick">
          <el-tree
            ref="treeRef"
            :data="directoryTree"
            :props="{ label: 'name', children: 'children', isLeaf: 'isLeaf' }"
            node-key="id"
            :default-expand-all="false"
            @node-click="handleNodeClick"
            :highlight-current="true"
          >
          <template #default="{ node, data }">
            <span class="custom-tree-node">
              <span>
                <el-icon v-if="data.type === 'directory'"><Folder /></el-icon>
                <el-icon v-else><Document /></el-icon>
                {{ node.label }}
              </span>
              <span class="node-actions">
                <el-button
                  v-if="data.type === 'directory'"
                  type="danger"
                  size="small"
                  text
                  @click.stop="handleDeleteDirectory(data.id)"
                >
                  <el-icon><Delete /></el-icon>
                </el-button>
                <el-button
                  v-else
                  type="danger"
                  size="small"
                  text
                  @click.stop="handleDeleteFile(data.file_id)"
                >
                  <el-icon><Delete /></el-icon>
                </el-button>
              </span>
            </span>
          </template>
        </el-tree>
        </div>
      </el-card>

      <!-- 右侧文件列表 -->
      <el-card class="files-card">
        <template #header>
          <div class="section-title">
            <el-icon><Document /></el-icon>
            <span>文件列表 {{ currentDirectory ? `- ${currentDirectory.name}` : '- 根目录' }}</span>
          </div>
        </template>

        <el-table :data="files" style="width: 100%" v-loading="loading">
          <el-table-column prop="filename" label="文件名" min-width="200">
            <template #default="{ row }">
              <div class="file-name">
                <el-icon><Document /></el-icon>
                <span>{{ row.filename }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="size_display" label="大小" width="120" />
          <el-table-column prop="file_type" label="类型" width="150" />
          <el-table-column prop="created_at" label="上传时间" width="180">
            <template #default="{ row }">
              {{ formatDate(row.created_at) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="100">
            <template #default="{ row }">
              <el-button
                type="danger"
                size="small"
                text
                @click="handleDeleteFile(row.id)"
              >
                <el-icon><Delete /></el-icon>
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </div>
      </el-tab-pane>

      <el-tab-pane label="执行目录" name="result">
        <div class="content-wrapper">
          <!-- 左侧对话列表 -->
          <el-card class="tree-card">
            <template #header>
              <div class="section-title">
                <el-icon><ChatLineRound /></el-icon>
                <span>对话列表</span>
                <div class="header-actions">
                  <el-button text @click="handleSync" :loading="syncing" title="同步文件">
                    <el-icon :size="18"><Refresh /></el-icon>
                  </el-button>
                </div>
              </div>
            </template>
            <div class="conversation-list">
              <div class="empty-message" v-if="conversations.length === 0">
                暂无对话记录
              </div>
              <div
                v-for="conv in conversations"
                :key="conv.id"
                class="conversation-item"
                :class="{ active: selectedConversation?.id === conv.id }"
                @click="handleSelectConversation(conv)"
              >
                <div class="conv-title">对话 #{{ conv.id }}</div>
                <div class="conv-time">{{ formatDate(conv.updated_at) }}</div>
              </div>
            </div>
          </el-card>

          <!-- 右侧文件列表 -->
          <el-card class="files-card">
            <template #header>
              <div class="section-title">
                <el-icon><Document /></el-icon>
                <span>执行结果文件</span>
              </div>
            </template>
            <div v-if="!selectedConversation" class="empty-message">
              请选择一个对话查看执行结果
            </div>
            <el-table v-else :data="resultFiles" style="width: 100%" v-loading="loading">
              <el-table-column prop="filename" label="文件名" min-width="200">
                <template #default="{ row }">
                  <div class="file-name">
                    <el-icon><Document /></el-icon>
                    <span>{{ row.filename }}</span>
                  </div>
                </template>
              </el-table-column>
              <el-table-column prop="size_display" label="大小" width="120" />
              <el-table-column prop="file_type" label="类型" width="150" />
              <el-table-column prop="created_at" label="创建时间" width="180">
                <template #default="{ row }">
                  {{ formatDate(row.created_at) }}
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </div>
      </el-tab-pane>
    </el-tabs>

    <!-- 新建文件对话框 -->
    <el-dialog v-model="createFileVisible" title="新建文件" width="500px">
      <el-form :model="fileForm" label-width="100px">
        <el-form-item label="文件名">
          <el-input v-model="fileForm.name" placeholder="请输入文件名" />
        </el-form-item>
        <el-form-item label="创建位置">
          <el-input 
            :value="fileForm.directoryId ? flatDirectories.find(d => d.id === fileForm.directoryId)?.path || '根目录' : '根目录'" 
            disabled 
            placeholder="根目录" 
          />
        </el-form-item>
        <el-form-item label="文件内容">
          <el-input v-model="fileForm.content" type="textarea" :rows="6" placeholder="请输入文件内容" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createFileVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreateFile" :loading="creating">创建</el-button>
      </template>
    </el-dialog>

    <!-- 新建目录对话框 -->
    <el-dialog v-model="createDirectoryVisible" title="新建目录" width="500px">
      <el-form :model="directoryForm" label-width="100px">
        <el-form-item label="目录名称">
          <el-input v-model="directoryForm.name" placeholder="请输入目录名称" />
        </el-form-item>
        <el-form-item label="创建位置">
          <el-input 
            :value="directoryForm.parentId ? flatDirectories.find(d => d.id === directoryForm.parentId)?.path || '根目录' : '根目录'" 
            disabled 
            placeholder="根目录" 
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDirectoryVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreateDirectory" :loading="creating">创建</el-button>
      </template>
    </el-dialog>

    <!-- 隐藏的文件上传input -->
    <input
      ref="fileInput"
      type="file"
      multiple
      style="display: none"
      @change="handleFileSelect"
    />
  </div>
</template>

<script setup lang="ts">
import { Upload, FolderAdd, Refresh, Folder, Document, Delete, DocumentAdd, ChatLineRound } from '@element-plus/icons-vue'
import { useDataManagement } from './DataManagementView'

const {
  activeTab,
  directoryTree,
  files,
  resultFiles,
  conversations,
  selectedConversation,
  executionSpace,
  currentDirectory,
  currentFile,
  loading,
  syncing,
  creating,
  createDirectoryVisible,
  createFileVisible,
  directoryForm,
  fileForm,
  fileInput,
  flatDirectories,
  treeRef,
  storageColor,
  handleTabChange,
  handleSelectConversation,
  handleNodeClick,
  handleTreeAreaClick,
  handleClearSelection,
  showCreateDirectoryDialog,
  handleCreateDirectory,
  showCreateFileDialog,
  handleCreateFile,
  handleDeleteDirectory,
  handleUploadClick,
  handleFileSelect,
  handleDeleteFile,
  handleSync,
  formatDate
} = useDataManagement()
</script>

<style scoped lang="scss" src="./DataManagementView.scss"></style>