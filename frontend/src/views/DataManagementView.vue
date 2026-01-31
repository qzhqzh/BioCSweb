<template>
  <div class="data-management">
    <el-card class="header-card">
      <template #header>
        <div class="card-header">
          <span>{{ $t('dataManagement.title') }}</span>
          <el-button class="back-btn" @click="handleBackToChat">
            <el-icon style="margin-right: 4px;"><ArrowLeft /></el-icon>
            {{ $t('dataManagement.backToChat') }}
          </el-button>
        </div>
      </template>

      <!-- 存储空间信息 -->
      <div class="storage-info">
        <el-progress :percentage="executionSpace?.storage_usage_percent || 0" :color="storageColor" />
        <div class="storage-text">
          <span>{{ $t('dataManagement.currentlyUsed') }}: {{ executionSpace?.storage_display }}</span>
          <span class="workspace-path">{{ $t('dataManagement.workspace') }}: {{ executionSpace?.workspace_path }}</span>
        </div>
      </div>
    </el-card>

    <!-- 标签页区分上传目录和执行目录 -->
    <el-tabs v-model="activeTab" @tab-change="handleTabChange">
      <el-tab-pane :label="$t('dataManagement.uploadDirectory')" name="upload">
        <div class="content-wrapper">
      <!-- 左侧目录树 -->
      <el-card class="tree-card">
        <template #header>
          <div class="section-title">
            <div style="display: flex; align-items: center; gap: 8px;">
              <el-icon><Folder /></el-icon>
              <span>{{ $t('dataManagement.directoryTree') }}</span>
              <el-tag v-if="currentDirectory" size="small" closable @close="handleClearSelection" style="margin-left: 8px;">
                {{ currentDirectory.name }}
              </el-tag>
            </div>
            <div class="header-actions">
              <el-button text @click="showCreateDirectoryDialog" :title="$t('dataManagement.newFolder')">
                <el-icon :size="18"><FolderAdd /></el-icon>
              </el-button>
              <el-button text @click="handleUploadClick" :title="$t('dataManagement.uploadFile')">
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
            <span v-if="currentFile">{{ $t('dataManagement.filePreview') }} - {{ currentFile.filename }}</span>
            <span v-else>{{ $t('dataManagement.fileList') }}{{ currentDirectory ? ` - ${currentDirectory.name}` : ` - ${$t('dataManagement.rootDirectory')}` }}</span>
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
              :title="$t('dataManagement.onlyShow20Lines')"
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
                  <span>{{ $t('dataManagement.loadFailed') }}</span>
                </div>
              </template>
            </el-image>
                <p class="image-info">{{ $t('dataManagement.fileSize') }}: {{ currentFile.size_display }} {{ $t('dataManagement.clickImageZoom') }}</p>
          </div>

          <!-- 无法预览 -->
          <div v-else-if="filePreview && !filePreview.can_preview" class="no-preview-message">
            <p>{{ filePreview.message || $t('dataManagement.previewNotSupported') }}</p>
          </div>

          <!-- 加载失败 -->
          <div v-else-if="!previewLoading && !filePreview" class="no-preview-message">
            <p>{{ $t('dataManagement.loadPreviewFailed') }}</p>
          </div>
        </div>

        <!-- 文件列表区域 -->
        <div v-else>
          <div v-if="files.length === 0 && !loading" class="empty-hint">
            <el-empty :description="$t('dataManagement.noCurrentFiles')" />
            <p style="color: #909399; font-size: 14px; margin-top: -10px;">
              {{ currentDirectory ? $t('dataManagement.selectDirOrViewFiles') : $t('dataManagement.selectDirTreeOrUpload') }}
            </p>
          </div>

          <el-table v-else :data="files" style="width: 100%" v-loading="loading">
            <el-table-column prop="filename" :label="$t('dataManagement.fileName')" min-width="200">
              <template #default="{ row }">
                <div class="file-name">
                  <el-icon><Document /></el-icon>
                  <span>{{ row.filename }}</span>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="size_display" :label="$t('dataManagement.fileSize')" width="120" />
            <el-table-column prop="file_type" :label="$t('dataManagement.fileType')" width="150" />
            <el-table-column prop="created_at" :label="$t('dataManagement.createdTime')" width="180">
              <template #default="{ row }">
                {{ formatDate(row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column :label="$t('common.action')" width="100">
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

      <el-tab-pane :label="$t('dataManagement.executionDirectory')" name="result">
        <div class="content-wrapper">
          <!-- 左侧执行目录树 -->
          <el-card class="tree-card">
            <template #header>
              <div class="section-title">
                <div style="display: flex; align-items: center; gap: 8px;">
                  <el-icon><Folder /></el-icon>
                  <span>{{ $t('dataManagement.executionFiles') }}</span>
                  <el-tag v-if="executionCurrentDirectory" size="small" closable @close="handleClearSelection" style="margin-left: 8px;">
                    {{ executionCurrentDirectory.name }}
                  </el-tag>
                </div>
                <div class="header-actions">
                  <el-button text @click="handleSync" :loading="syncing" :title="$t('dataManagement.uploadFile')">
                    <el-icon :size="18"><Refresh /></el-icon>
                  </el-button>
                </div>
              </div>
            </template>
            
            <div v-if="executionTree.length === 0 && !loading" class="empty-hint">
              <el-empty :description="$t('dataManagement.noExecutionResultFiles')" />
              <p style="color: #909399; font-size: 14px; margin-top: -10px;">
                {{ $t('dataManagement.syncButtonLoadFiles') }}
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
                  <span v-if="executionCurrentFile">{{ $t('dataManagement.filePreview') }} - {{ executionCurrentFile.filename }}</span>
                  <span v-else>{{ $t('dataManagement.clickFilePreview') }}</span>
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
                  :title="$t('dataManagement.onlyShow20Lines')"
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
                      <span>{{ $t('dataManagement.loadFailed') }}</span>
                    </div>
                  </template>
                </el-image>
                <p class="image-info">{{ $t('dataManagement.fileSize') }}: {{ executionCurrentFile.size_display }} {{ $t('dataManagement.clickImageZoom') }}</p>
              </div>

              <!-- 无法预览 -->
              <div v-else-if="filePreview && !filePreview.can_preview" class="no-preview-message">
                <p>{{ filePreview.message || $t('dataManagement.previewNotSupported') }}</p>
              </div>              <!-- 加载失败 -->
              <div v-else-if="!previewLoading && !filePreview" class="no-preview-message">
                <p>{{ $t('dataManagement.loadPreviewFailed') }}</p>
              </div>
            </div>

            <!-- 未选中文件 -->
            <div v-else class="empty-hint">
              <el-empty :description="$t('dataManagement.fileNotSelected')" />
            </div>
          </el-card>
        </div>
      </el-tab-pane>
    </el-tabs>

    <!-- 新建文件对话框 -->
    <el-dialog v-model="createFileVisible" :title="$t('dataManagement.createFile')" width="500px">
      <el-form :model="fileForm" label-width="100px">
        <el-form-item :label="$t('dataManagement.fileName')">
          <el-input v-model="fileForm.name" :placeholder="$t('dataManagement.fileName')" />
        </el-form-item>
        <el-form-item :label="$t('dataManagement.createLocation')">
          <el-input 
            :value="fileForm.directoryId ? flatDirectories.find(d => d.id === fileForm.directoryId)?.path || $t('dataManagement.rootDirectory') : $t('dataManagement.rootDirectory')" 
            disabled 
            :placeholder="$t('dataManagement.rootDirectory')" 
          />
        </el-form-item>
        <el-form-item :label="$t('dataManagement.fileContent')">
          <el-input v-model="fileForm.content" type="textarea" :rows="6" :placeholder="$t('dataManagement.fileContent')" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createFileVisible = false">{{ $t('dataManagement.cancel') }}</el-button>
        <el-button type="primary" @click="handleCreateFile" :loading="creating">{{ $t('dataManagement.create') }}</el-button>
      </template>
    </el-dialog>

    <!-- 新建目录对话框 -->
    <el-dialog v-model="createDirectoryVisible" :title="$t('dataManagement.newDirectory')" width="500px">
      <el-form :model="directoryForm" label-width="100px">
        <el-form-item :label="$t('dataManagement.directoryName')">
          <el-input v-model="directoryForm.name" :placeholder="$t('dataManagement.directoryName')" />
        </el-form-item>
        <el-form-item :label="$t('dataManagement.createLocation')">
          <el-input 
            :value="directoryForm.parentId ? flatDirectories.find(d => d.id === directoryForm.parentId)?.path || $t('dataManagement.rootDirectory') : $t('dataManagement.rootDirectory')" 
            disabled 
            :placeholder="$t('dataManagement.rootDirectory')" 
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDirectoryVisible = false">{{ $t('dataManagement.cancel') }}</el-button>
        <el-button type="primary" @click="handleCreateDirectory" :loading="creating">{{ $t('dataManagement.create') }}</el-button>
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
import { useI18n } from 'vue-i18n'
import { useDataManagement } from './DataManagementView'

const { t } = useI18n()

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
  ElMessage.error(t('dataManagement.imageLoadFailed'))
}
</script>

<style scoped lang="scss" src="./DataManagementView.scss"></style>