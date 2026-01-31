import { api } from './api'
import type { AxiosResponse } from 'axios'

// Types
export interface UserDirectory {
  id: string  // UUID
  name: string
  parent: string | null  // UUID
  path: string
  is_deleted: boolean
  created_at: string
  updated_at: string
  children_count: number
  files_count: number
}

export interface UserFile {
  id: string  // UUID
  directory: string | null  // UUID
  filename: string
  filepath: string
  file_size: number
  size_display: string
  file_type: string
  is_deleted: boolean
  created_at: string
  updated_at: string
  directory_name: string
}

export interface ExecutionSpace {
  id: string  // UUID
  username: string
  workspace_path: string
  max_storage: number
  used_storage: number
  storage_usage_percent: number
  storage_display: string
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface DirectoryTree {
  id: string  // UUID
  name: string
  path: string
  type?: 'directory' | 'file'
  file_id?: string  // UUID
  file_size?: number
  size_display?: string
  file_type?: string
  children: DirectoryTree[]
  files_count?: number
  created_at: string
}

// API Functions
export const dataManagementApi = {
  // 目录管理
  async getDirectories(): Promise<AxiosResponse<UserDirectory[]>> {
    return api.get('/data/directories/')
  },

  async getDirectoryTree(): Promise<AxiosResponse<DirectoryTree[]>> {
    return api.get('/data/directories/tree/')
  },

  async getExecutionTree(): Promise<AxiosResponse<any[]>> {
    return api.get('/data/directories/execution_tree/')
  },

  async createDirectory(name: string, parentId?: number | string): Promise<AxiosResponse<UserDirectory>> {
    return api.post('/data/directories/create_directory/', {
      name,
      parent_id: parentId
    })
  },

  async deleteDirectory(id: number): Promise<AxiosResponse<{ message: string }>> {
    return api.delete(`/data/directories/${id}/soft_delete/`)
  },

  // 文件管理
  async getFiles(directoryId?: number | string | 'root'): Promise<AxiosResponse<UserFile[]>> {
    const params = directoryId ? { directory_id: directoryId } : {}
    return api.get('/data/files/', { params })
  },

  async getFilesWithParams(params: any): Promise<AxiosResponse<UserFile[]>> {
    return api.get('/data/files/', { params })
  },

  async getExecutionFiles(): Promise<AxiosResponse<UserFile[]>> {
    return api.get('/data/files/execution_files/')
  },

  async uploadFile(
    file: File,
    directoryId?: number | string,
    filepath?: string,
    subdirectory?: string,
    field: 'auto' | 'directory_id' | 'directory' = 'auto'
  ): Promise<AxiosResponse<UserFile>> {
    const formData = new FormData()
    formData.append('file', file)
    if (directoryId !== undefined && directoryId !== null && directoryId !== '') {
      const dirString = directoryId.toString()
      const isNumeric = /^\d+$/.test(dirString)
      if (field === 'directory_id') {
        formData.append('directory_id', dirString)
      } else if (field === 'directory') {
        formData.append('directory', dirString)
      } else {
        if (isNumeric) {
          formData.append('directory_id', dirString)
        } else {
          // 兼容后端使用 UUID 的目录字段
          formData.append('directory', dirString)
        }
      }
    }
    console.debug('[upload] payload', {
      directoryId,
      hasDirectoryId: directoryId !== undefined && directoryId !== null && directoryId !== '',
      directoryField: directoryId
        ? (field === 'auto' ? (/^\d+$/.test(directoryId.toString()) ? 'directory_id' : 'directory') : field)
        : 'none'
    })
    if (filepath) {
      formData.append('filepath', filepath)
    }
    if (subdirectory) {
      formData.append('subdirectory', subdirectory)
    }
    return api.post('/data/files/upload/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  async deleteFile(id: number): Promise<AxiosResponse<{ message: string }>> {
    return api.delete(`/data/files/${id}/soft_delete/`)
  },

  async moveFile(fileId: string, targetDirectoryId: string | null): Promise<AxiosResponse<UserFile>> {
    return api.post(`/data/files/${fileId}/move/`, {
      target_directory: targetDirectoryId
    })
  },

  async previewFile(id: number): Promise<AxiosResponse<any>> {
    return api.get(`/data/files/${id}/preview/`)
  },

  async downloadFile(id: number): Promise<AxiosResponse<Blob>> {
    return api.get(`/data/files/${id}/download/`, {
      responseType: 'blob'
    })
  },

  async syncFiles(): Promise<AxiosResponse<{ message: string; synced_count: number }>> {
    return api.post('/data/files/sync/')
  },

  // 执行空间管理
  async getMyExecutionSpace(): Promise<AxiosResponse<ExecutionSpace>> {
    return api.get('/data/execution-spaces/my_space/')
  },

  async getExecutionSpaces(): Promise<AxiosResponse<ExecutionSpace[]>> {
    return api.get('/data/execution-spaces/')
  },

  async updateExecutionSpace(id: number, data: Partial<ExecutionSpace>): Promise<AxiosResponse<ExecutionSpace>> {
    return api.patch(`/data/execution-spaces/${id}/`, data)
  },

  async recalculateStorageUsage(id: number): Promise<AxiosResponse<ExecutionSpace>> {
    return api.post(`/data/execution-spaces/${id}/recalculate_usage/`)
  }
}
