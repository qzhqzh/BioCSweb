<template>
  <div class="data-management">
    <el-card class="header-card">
      <template #header>
        <div class="card-header">
          <span>数据管理</span>
          <el-button class="back-btn" @click="handleBackToChat">
            <el-icon style="margin-right: 4px;"><ArrowLeft /></el-icon>
            返回 Chat
          </el-button>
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
      <el-card class="tree-card">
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
        
        <div class="tree-container" @click.capture="handleTreeAreaClick">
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

      <!-- 右侧内容区域 -->
      <el-card class="files-card">
        <template #header>
          <div class="section-title">
            <el-icon v-if="currentFile"><Document /></el-icon>
            <el-icon v-else><Folder /></el-icon>
            <span v-if="currentFile">文件预览 - {{ currentFile.filename }}</span>
            <span v-else>文件列表{{ currentDirectory ? ` - ${currentDirectory.name}` : ' - 根目录' }}</span>
          </div>
        </template>

        <!-- 文件预览区域 -->
        <div v-if="currentFile" class="file-preview-container" v-loading="previewLoading">
          <!-- 文本/表格预览 -->
          <div v-if="filePreview && (filePreview.type === 'text' || filePreview.type === 'table') && filePreview.can_preview" class="text-preview">
            <pre class="text-content">{{ filePreview.content }}</pre>
            <el-alert
              v-if="filePreview.has_more"
              type="info"
              :closable="false"
              show-icon
              title="仅显示前20行，无法展示更多"
              style="margin-top: 10px;"
            />
          </div>

          <!-- 图片预览 -->
          <div v-else-if="filePreview && filePreview.type === 'image' && filePreview.can_preview" class="image-preview">
            <el-image 
              v-if="filePreview.imageUrl" 
              :src="filePreview.imageUrl" 
              :preview-src-list="[filePreview.imageUrl]"
              fit="contain"
              class="preview-image"
              @error="handleImageError"
            >
              <template #error>
                <div class="image-error">
                  <el-icon><Picture /></el-icon>
                  <span>加载失败</span>
                </div>
              </template>
            </el-image>
            <p class="image-info">文件大小: {{ currentFile.size_display }} (点击图片可放大查看)</p>
          </div>

          <!-- 无法预览 -->
          <div v-else-if="filePreview && !filePreview.can_preview" class="no-preview-message">
            <p>{{ filePreview.message || '此文件类型暂不支持预览' }}</p>
          </div>

          <!-- 加载失败 -->
          <div v-else-if="!previewLoading && !filePreview" class="no-preview-message">
            <p>加载预览失败</p>
          </div>
        </div>

        <!-- 文件列表区域 -->
        <div v-else>
          <div v-if="files.length === 0 && !loading" class="empty-hint">
            <el-empty description="当前目录暂无文件" />
            <p style="color: #909399; font-size: 14px; margin-top: -10px;">
              {{ currentDirectory ? '点击左侧目录树可以查看该目录下的文件' : '您可以在左侧目录树中选择目录，或上传文件' }}
            </p>
          </div>

          <el-table v-else :data="files" style="width: 100%" v-loading="loading">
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
        </div>
      </el-card>
    </div>
      </el-tab-pane>

      <el-tab-pane label="执行目录" name="result">
        <div class="content-wrapper">
          <!-- 左侧执行目录树 -->
          <el-card class="tree-card">
            <template #header>
              <div class="section-title">
                <div style="display: flex; align-items: center; gap: 8px;">
                  <el-icon><Folder /></el-icon>
                  <span>执行文件</span>
                  <el-tag v-if="executionCurrentDirectory" size="small" closable @close="handleClearSelection" style="margin-left: 8px;">
                    {{ executionCurrentDirectory.name }}
                  </el-tag>
                </div>
                <div class="header-actions">
                  <el-button text @click="handleSync" :loading="syncing" title="同步执行目录">
                    <el-icon :size="18"><Refresh /></el-icon>
                  </el-button>
                </div>
              </div>
            </template>
            
            <div v-if="executionTree.length === 0 && !loading" class="empty-hint">
              <el-empty description="暂无执行结果文件" />
              <p style="color: #909399; font-size: 14px; margin-top: -10px;">
                点击同步按钮从执行目录加载文件
              </p>
            </div>

            <div v-else class="tree-container" @click.capture="handleTreeAreaClick">
              <el-tree
                ref="executionTreeRef"
                :data="executionTree"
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
                </span>
              </template>
            </el-tree>
            </div>
          </el-card>

          <!-- 右侧文件预览区域 -->
          <el-card class="files-card">
            <template #header>
              <div class="section-title">
                <el-icon v-if="executionCurrentFile"><Document /></el-icon>
                <el-icon v-else><Folder /></el-icon>
                <span v-if="executionCurrentFile">文件预览 - {{ executionCurrentFile.filename }}</span>
                <span v-else>点击左侧文件预览</span>
              </div>
            </template>

            <!-- 文件预览区域 -->
            <div v-if="executionCurrentFile" class="file-preview-container" v-loading="previewLoading">
              <!-- 文本/表格预览 -->
              <div v-if="filePreview && (filePreview.type === 'text' || filePreview.type === 'table') && filePreview.can_preview" class="text-preview">
                <pre class="text-content">{{ filePreview.content }}</pre>
                <el-alert
                  v-if="filePreview.has_more"
                  type="info"
                  :closable="false"
                  show-icon
                  title="仅显示前20行，无法展示更多"
                  style="margin-top: 10px;"
                />
              </div>

              <!-- 图片预览 -->
              <div v-else-if="filePreview && filePreview.type === 'image' && filePreview.can_preview" class="image-preview">
                <el-image 
                  v-if="filePreview.imageUrl" 
                  :src="filePreview.imageUrl" 
                  :preview-src-list="[filePreview.imageUrl]"
                  fit="contain"
                  class="preview-image"
                  @error="handleImageError"
                >
                  <template #error>
                    <div class="image-error">
                      <el-icon><Picture /></el-icon>
                      <span>加载失败</span>
                    </div>
                  </template>
                </el-image>
                <p class="image-info">文件大小: {{ executionCurrentFile.size_display }} (点击图片可放大查看)</p>
              </div>

              <!-- 无法预览 -->
              <div v-else-if="filePreview && !filePreview.can_preview" class="no-preview-message">
                <p>{{ filePreview.message || '此文件类型暂不支持预览' }}</p>
              </div>              <!-- 加载失败 -->
              <div v-else-if="!previewLoading && !filePreview" class="no-preview-message">
                <p>加载预览失败</p>
              </div>
            </div>

            <!-- 未选中文件 -->
            <div v-else class="empty-hint">
              <el-empty description="未选中文件" />
            </div>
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
import { Upload, FolderAdd, Refresh, Folder, Document, Delete, DocumentAdd, ChatLineRound, Picture, ArrowLeft } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useDataManagement } from './DataManagementView'

const {
  activeTab,
  directoryTree,
  executionTree,
  files,
  resultFiles,
  conversations,
  selectedConversation,
  executionSpace,
  currentDirectory,
  currentFile,
  executionCurrentDirectory,
  executionCurrentFile,
  filePreview,
  previewLoading,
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
  executionTreeRef,
  storageColor,
  handleTabChange,
  handleBackToChat,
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
  formatDate,
  loadFilePreview
} = useDataManagement()

// 图片加载错误处理
const handleImageError = (event: Event) => {
  console.error('Image load error:', event)
  ElMessage.error('图片加载失败')
}
</script>

<style scoped lang="scss" src="./DataManagementView.scss"></style>