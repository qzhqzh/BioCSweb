import { dataManagementApi } from './dataManagement'
import type { UserFile } from './dataManagement'

/**
 * 附件对象
 */
export interface MessageAttachment {
  id: string // 本地生成的唯一 ID
  name: string
  size: number
  type: 'image' | 'file' | 'screenshot' // screenshot 表示粘贴的截图
  file: File
  preview?: string // 图片预览 URL
}

/**
 * 将 File 转换为 MessageAttachment
 */
export async function createAttachment(
  file: File,
  type: 'image' | 'file' | 'screenshot' = 'file'
): Promise<MessageAttachment> {
  const id = `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`
  
  let preview: string | undefined
  if (file.type.startsWith('image/')) {
    preview = URL.createObjectURL(file)
  }

  return {
    id,
    name: file.name,
    size: file.size,
    type,
    file,
    preview
  }
}

/**
 * 上传附件到服务器的 attachments 目录
 */
export async function uploadAttachment(attachment: MessageAttachment): Promise<UserFile> {
  const response = await dataManagementApi.uploadFile(
    attachment.file,
    undefined,
    undefined,
    'attachments'
  )
  return response.data
}

/**
 * 批量上传附件
 */
export async function uploadAttachments(attachments: MessageAttachment[]): Promise<UserFile[]> {
  return Promise.all(attachments.map(uploadAttachment))
}

/**
 * 从剪贴板获取图片
 */
export async function getImageFromClipboard(): Promise<File | null> {
  try {
    const items = await navigator.clipboard.read()
    
    for (const item of items) {
      if (item.types.includes('image/png')) {
        const blob = await item.getType('image/png')
        const file = new File([blob], `screenshot-${Date.now()}.png`, { type: 'image/png' })
        return file
      } else if (item.types.includes('image/jpeg')) {
        const blob = await item.getType('image/jpeg')
        const file = new File([blob], `screenshot-${Date.now()}.jpg`, { type: 'image/jpeg' })
        return file
      }
    }
  } catch (error) {
    console.error('Failed to read clipboard:', error)
  }
  
  return null
}

/**
 * 格式化文件大小显示
 */
export function formatAttachmentSize(bytes: number): string {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i]
}
