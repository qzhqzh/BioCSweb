import { describe, it, expect, vi, beforeEach } from 'vitest'
import { dataManagementApi } from '@/services/dataManagement'

// Mock axios
vi.mock('@/services/api', () => ({
  api: {
    get: vi.fn(),
    post: vi.fn(),
    delete: vi.fn(),
    patch: vi.fn()
  }
}))

describe('dataManagement API 测试', () => {
  describe('uploadFile FormData 构造', () => {
    beforeEach(() => {
      vi.clearAllMocks()
    })

    it('应该正确构造 UUID 目录的 FormData (directory 字段)', async () => {
      const mockFile = new File(['test'], 'test.txt', { type: 'text/plain' })
      const uuidDirectoryId = 'b4699614-0d9f-442d-b805-63473459ebd4'

      // 创建一个 spy 来检查 FormData
      const formDataAppendSpy = vi.spyOn(FormData.prototype, 'append')

      try {
        await dataManagementApi.uploadFile(mockFile, uuidDirectoryId)
      } catch (e) {
        // API 会失败因为是 mock，但我们只关心 FormData 构造
      }

      // 验证 FormData.append 被正确调用
      expect(formDataAppendSpy).toHaveBeenCalledWith('file', mockFile)
      expect(formDataAppendSpy).toHaveBeenCalledWith('directory', uuidDirectoryId)
      expect(formDataAppendSpy).not.toHaveBeenCalledWith('directory_id', expect.anything())

      formDataAppendSpy.mockRestore()
    })

    it('应该正确构造数字目录的 FormData (directory_id 字段)', async () => {
      const mockFile = new File(['test'], 'test.txt', { type: 'text/plain' })
      const numericDirectoryId = 123

      const formDataAppendSpy = vi.spyOn(FormData.prototype, 'append')

      try {
        await dataManagementApi.uploadFile(mockFile, numericDirectoryId)
      } catch (e) {
        // 忽略错误
      }

      expect(formDataAppendSpy).toHaveBeenCalledWith('file', mockFile)
      expect(formDataAppendSpy).toHaveBeenCalledWith('directory_id', '123')
      expect(formDataAppendSpy).not.toHaveBeenCalledWith('directory', expect.anything())

      formDataAppendSpy.mockRestore()
    })

    it('应该支持强制使用 directory 字段', async () => {
      const mockFile = new File(['test'], 'test.txt', { type: 'text/plain' })
      const directoryId = 'abc123'

      const formDataAppendSpy = vi.spyOn(FormData.prototype, 'append')

      try {
        await dataManagementApi.uploadFile(mockFile, directoryId, undefined, undefined, 'directory')
      } catch (e) {
        // 忽略错误
      }

      expect(formDataAppendSpy).toHaveBeenCalledWith('directory', directoryId)
      expect(formDataAppendSpy).not.toHaveBeenCalledWith('directory_id', expect.anything())

      formDataAppendSpy.mockRestore()
    })

    it('应该支持强制使用 directory_id 字段', async () => {
      const mockFile = new File(['test'], 'test.txt', { type: 'text/plain' })
      const directoryId = '456'

      const formDataAppendSpy = vi.spyOn(FormData.prototype, 'append')

      try {
        await dataManagementApi.uploadFile(mockFile, directoryId, undefined, undefined, 'directory_id')
      } catch (e) {
        // 忽略错误
      }

      expect(formDataAppendSpy).toHaveBeenCalledWith('directory_id', '456')

      formDataAppendSpy.mockRestore()
    })

    it('没有目录时不应该添加目录字段', async () => {
      const mockFile = new File(['test'], 'test.txt', { type: 'text/plain' })

      const formDataAppendSpy = vi.spyOn(FormData.prototype, 'append')

      try {
        await dataManagementApi.uploadFile(mockFile)
      } catch (e) {
        // 忽略错误
      }

      expect(formDataAppendSpy).toHaveBeenCalledWith('file', mockFile)
      expect(formDataAppendSpy).not.toHaveBeenCalledWith('directory_id', expect.anything())
      expect(formDataAppendSpy).not.toHaveBeenCalledWith('directory', expect.anything())

      formDataAppendSpy.mockRestore()
    })

    it('应该添加可选的 filepath 参数', async () => {
      const mockFile = new File(['test'], 'test.txt', { type: 'text/plain' })
      const filepath = 'custom/path/file.txt'

      const formDataAppendSpy = vi.spyOn(FormData.prototype, 'append')

      try {
        await dataManagementApi.uploadFile(mockFile, undefined, filepath)
      } catch (e) {
        // 忽略错误
      }

      expect(formDataAppendSpy).toHaveBeenCalledWith('filepath', filepath)

      formDataAppendSpy.mockRestore()
    })

    it('应该添加可选的 subdirectory 参数', async () => {
      const mockFile = new File(['test'], 'test.txt', { type: 'text/plain' })
      const subdirectory = 'attachments'

      const formDataAppendSpy = vi.spyOn(FormData.prototype, 'append')

      try {
        await dataManagementApi.uploadFile(mockFile, undefined, undefined, subdirectory)
      } catch (e) {
        // 忽略错误
      }

      expect(formDataAppendSpy).toHaveBeenCalledWith('subdirectory', subdirectory)

      formDataAppendSpy.mockRestore()
    })
  })
})
