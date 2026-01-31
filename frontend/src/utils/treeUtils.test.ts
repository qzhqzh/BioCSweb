import { describe, it, expect } from 'vitest'
import type { DirectoryTree } from '@/services/dataManagement'

// 工具函数：为树节点添加 isLeaf 属性
export function addIsLeafProperty(nodes: DirectoryTree[]): DirectoryTree[] {
  return nodes.map(node => ({
    ...node,
    isLeaf: node.type === 'file',
    children: node.type === 'file' ? [] : (node.children ? addIsLeafProperty(node.children) : [])
  }))
}

// 工具函数：在树中查找文件的父目录
export function findFileParentDirectory(fileId: string, nodes: DirectoryTree[]): DirectoryTree | null {
  for (const node of nodes) {
    if (node.children && node.children.length > 0) {
      for (const child of node.children) {
        if (child.type === 'file' && child.file_id === fileId) {
          return node
        }
      }
      const found = findFileParentDirectory(fileId, node.children)
      if (found) {
        return found
      }
    }
  }
  return null
}

describe('树工具函数测试', () => {
  describe('addIsLeafProperty', () => {
    it('应该为文件节点设置 isLeaf=true', () => {
      const input: DirectoryTree[] = [{
        id: 'file-1',
        name: 'test.txt',
        path: 'test.txt',
        type: 'file',
        file_id: 'f1',
        children: [],
        created_at: '2024-01-01'
      }]

      const result = addIsLeafProperty(input)
      expect(result[0].isLeaf).toBe(true)
      expect(result[0].children).toEqual([])
    })

    it('应该为目录节点设置 isLeaf=false', () => {
      const input: DirectoryTree[] = [{
        id: 'dir-1',
        name: 'folder',
        path: 'folder',
        type: 'directory',
        children: [],
        created_at: '2024-01-01'
      }]

      const result = addIsLeafProperty(input)
      expect(result[0].isLeaf).toBe(false)
    })

    it('应该递归处理嵌套节点', () => {
      const input: DirectoryTree[] = [{
        id: 'dir-1',
        name: 'folder',
        path: 'folder',
        type: 'directory',
        children: [{
          id: 'file-1',
          name: 'test.txt',
          path: 'folder/test.txt',
          type: 'file',
          file_id: 'f1',
          children: [],
          created_at: '2024-01-01'
        }],
        created_at: '2024-01-01'
      }]

      const result = addIsLeafProperty(input)
      expect(result[0].isLeaf).toBe(false)
      expect(result[0].children[0].isLeaf).toBe(true)
      expect(result[0].children[0].children).toEqual([])
    })

    it('应该强制文件节点的 children 为空数组', () => {
      const input: DirectoryTree[] = [{
        id: 'file-1',
        name: 'test.txt',
        path: 'test.txt',
        type: 'file',
        file_id: 'f1',
        children: [{ id: 'fake', name: 'fake', path: 'fake', children: [], created_at: '2024-01-01' }] as any,
        created_at: '2024-01-01'
      }]

      const result = addIsLeafProperty(input)
      expect(result[0].children).toEqual([])
    })
  })

  describe('findFileParentDirectory', () => {
    it('应该找到根目录下文件的父目录', () => {
      const tree: DirectoryTree[] = [{
        id: 'dir-1',
        name: 'folder',
        path: 'folder',
        type: 'directory',
        children: [{
          id: 'file-1',
          name: 'test.txt',
          path: 'folder/test.txt',
          type: 'file',
          file_id: 'target-file',
          children: [],
          created_at: '2024-01-01'
        }],
        created_at: '2024-01-01'
      }]

      const result = findFileParentDirectory('target-file', tree)
      expect(result).not.toBeNull()
      expect(result?.id).toBe('dir-1')
      expect(result?.name).toBe('folder')
    })

    it('应该在嵌套目录中找到文件的父目录', () => {
      const tree: DirectoryTree[] = [{
        id: 'dir-1',
        name: 'folder1',
        path: 'folder1',
        type: 'directory',
        children: [{
          id: 'dir-2',
          name: 'folder2',
          path: 'folder1/folder2',
          type: 'directory',
          children: [{
            id: 'file-1',
            name: 'deep.txt',
            path: 'folder1/folder2/deep.txt',
            type: 'file',
            file_id: 'deep-file',
            children: [],
            created_at: '2024-01-01'
          }],
          created_at: '2024-01-01'
        }],
        created_at: '2024-01-01'
      }]

      const result = findFileParentDirectory('deep-file', tree)
      expect(result).not.toBeNull()
      expect(result?.id).toBe('dir-2')
      expect(result?.name).toBe('folder2')
    })

    it('找不到文件时应该返回 null', () => {
      const tree: DirectoryTree[] = [{
        id: 'dir-1',
        name: 'folder',
        path: 'folder',
        type: 'directory',
        children: [],
        created_at: '2024-01-01'
      }]

      const result = findFileParentDirectory('non-existent', tree)
      expect(result).toBeNull()
    })

    it('空树应该返回 null', () => {
      const result = findFileParentDirectory('any-file', [])
      expect(result).toBeNull()
    })
  })
})
