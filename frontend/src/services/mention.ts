import { dataManagementApi, type UserFile } from './dataManagement'

/**
 * 获取所有用户文件（包括上传和执行目录的文件）
 */
export async function getAllUserFiles(): Promise<UserFile[]> {
  try {
    const normalizeFiles = (data: unknown): UserFile[] => {
      if (Array.isArray(data)) return data as UserFile[]
      const results = (data as any)?.results
      if (Array.isArray(results)) return results as UserFile[]
      const nested = (data as any)?.data
      if (Array.isArray(nested)) return nested as UserFile[]
      return []
    }

    // 获取上传目录文件
    const uploadResponse = await dataManagementApi.getFilesWithParams({ 
      source_type: 'upload' 
    })
    const uploadFiles = normalizeFiles(uploadResponse.data)

    console.debug('[mention] upload files', { count: uploadFiles.length })

    // 获取执行目录文件
    const executionResponse = await dataManagementApi.getExecutionFiles()
    const executionFiles = normalizeFiles(executionResponse.data)

    console.debug('[mention] execution files', { count: executionFiles.length })

    const combined = [...uploadFiles, ...executionFiles]

    // 如果都为空，尝试兜底获取全部文件
    if (combined.length === 0) {
      const allResponse = await dataManagementApi.getFiles('root')
      const allFiles = normalizeFiles(allResponse.data)
      console.debug('[mention] fallback all files', { count: allFiles.length })
      return allFiles
    }

    return combined
  } catch (error) {
    console.error('Failed to fetch user files:', error)
    return []
  }
}

/**
 * 根据前缀获取匹配的文件列表（最多5个）
 * 如果前缀为空，返回最近创建的文件
 */
export function getMatchedFiles(files: UserFile[], prefix: string, limit: number = 5): UserFile[] {
  if (!prefix.trim()) {
    // 如果没有前缀，按创建时间倒序返回最接近的文件（最新的先）
    return files
      .sort((a, b) => {
        const dateA = new Date(a.created_at).getTime()
        const dateB = new Date(b.created_at).getTime()
        return dateB - dateA // 降序
      })
      .slice(0, limit)
  }

  const lowerPrefix = prefix.toLowerCase()
  return files
    .filter(file => file.filename.toLowerCase().includes(lowerPrefix))
    .sort((a, b) => {
      // 优先显示名字以前缀开头的文件
      const aStartsWith = a.filename.toLowerCase().startsWith(lowerPrefix)
      const bStartsWith = b.filename.toLowerCase().startsWith(lowerPrefix)
      
      if (aStartsWith !== bStartsWith) {
        return aStartsWith ? -1 : 1
      }
      
      // 其次按创建时间排序
      const dateA = new Date(a.created_at).getTime()
      const dateB = new Date(b.created_at).getTime()
      return dateB - dateA
    })
    .slice(0, limit)
}

/**
 * 解析消息中的 @ 提及，返回包含文件路径的对象
 */
export interface ParsedMessage {
  displayText: string  // 显示在消息框中的文本（包含文件名）
  actualText: string   // 实际发送到服务器的文本（包含文件路径）
  mentionedFiles: Array<{ filename: string; filepath: string }>
}

export function parseMessageWithMentions(message: string, files: UserFile[]): ParsedMessage {
  const mentionRegex = /@(\S+)/g
  const mentionedFiles: Array<{ filename: string; filepath: string }> = []
  let actualText = message

  let match
  while ((match = mentionRegex.exec(message)) !== null) {
    const mentionedFilename = match[1]
    const file = files.find(f => f.filename === mentionedFilename)
    
    if (file) {
      mentionedFiles.push({
        filename: file.filename,
        filepath: file.filepath
      })
      // 替换为相对路径或特殊标记，这样后端可以识别
      actualText = actualText.replace(
        match[0],
        `@[${file.filename}](filepath:${file.filepath})`
      )
    }
  }

  return {
    displayText: message,
    actualText,
    mentionedFiles
  }
}

/**
 * 检测输入框当前位置是否在 @ 提及
 */
export function detectMentionAtCursor(
  text: string,
  cursorPosition: number
): { isActive: boolean; prefix: string; startPosition: number } {
  // 从光标位置向后查找，找到最近的 @
  let startPos = -1
  for (let i = cursorPosition - 1; i >= 0; i--) {
    if (text[i] === '@') {
      startPos = i
      break
    }
    // 如果遇到空格或换行，停止查找
    if (text[i] === ' ' || text[i] === '\n') {
      break
    }
  }

  if (startPos === -1) {
    return { isActive: false, prefix: '', startPosition: -1 }
  }

  const prefix = text.substring(startPos + 1, cursorPosition)
  return {
    isActive: true,
    prefix,
    startPosition: startPos
  }
}

/**
 * 在光标位置插入文件提及
 */
export function insertMentionAtCursor(
  text: string,
  cursorPosition: number,
  filename: string,
  mentionStartPos: number
): { newText: string; newCursorPosition: number } {
  const beforeMention = text.substring(0, mentionStartPos)
  const afterMention = text.substring(cursorPosition)
  const newText = `${beforeMention}@${filename}${afterMention}`
  const newCursorPosition = mentionStartPos + filename.length + 1

  return { newText, newCursorPosition }
}
