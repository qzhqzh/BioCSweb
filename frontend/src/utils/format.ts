// Format utilities
export const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
}

// 格式化日期 - 需要传入翻译函数
export const createFormatDate = (t: (key: string, params?: any) => string) => {
  return (dateString: string): string => {
    const date = new Date(dateString)
    const now = new Date()
    const diff = now.getTime() - date.getTime()
    
    const minute = 60 * 1000
    const hour = 60 * minute
    const day = 24 * hour
    
    if (diff < minute) {
      return t('time.justNow')
    } else if (diff < hour) {
      const minutes = Math.floor(diff / minute)
      return t('time.minutesAgo', { n: minutes })
    } else if (diff < day) {
      const hours = Math.floor(diff / hour)
      return t('time.hoursAgo', { n: hours })
    } else if (diff < 7 * day) {
      const days = Math.floor(diff / day)
      return t('time.daysAgo', { n: days })
    } else {
      // 返回日期字符串，由调用者处理本地化
      return date.toLocaleDateString('zh-CN')
    }
  }
}

export const getFileIcon = (fileType: string): string => {
  const type = fileType.toLowerCase()
  if (type === 'html') return 'Document'
  if (type === 'pdf') return 'Document'
  if (type.includes('image')) return 'Picture'
  if (type.includes('text')) return 'Document'
  return 'Files'
}
