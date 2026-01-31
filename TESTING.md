# BioCSweb 测试框架

本项目包含完整的前后端测试框架，支持单元测试、集成测试和 API 测试。

## 测试结构

```
BioCSweb/
├── frontend/
│   ├── src/
│   │   ├── services/
│   │   │   ├── dataManagement.test.ts    # API 服务测试
│   │   │   └── treeUtils.test.ts         # 工具函数测试
│   │   └── ...
│   ├── vitest.config.ts                   # Vitest 配置
│   └── package.json                       # 包含测试脚本
├── backend/
│   ├── tests/
│   │   ├── test_models.py                 # 模型单元测试
│   │   └── test_data_management_api.py    # API 集成测试
│   ├── conftest.py                        # pytest 配置和 fixtures
│   ├── pytest.ini                         # pytest 设置
│   └── requirements.txt                   # 包含测试依赖
└── run_tests.py                           # 统一测试入口

## 快速开始

### 1. 安装依赖

**前端:**
```bash
cd frontend
npm install
```

**后端:**
```bash
cd backend
pip install -r requirements.txt
```

### 2. 运行测试

**运行所有测试 (推荐):**
```bash
python run_tests.py
```

**仅运行前端测试:**
```bash
cd frontend
npm run test              # 运行所有测试
npm run test:ui           # 使用 UI 界面
npm run test:coverage     # 生成覆盖率报告
```

**仅运行后端测试:**
```bash
cd backend
pytest                    # 运行所有测试
pytest -v                 # 详细输出
pytest -k "test_name"     # 运行特定测试
pytest -m unit            # 运行单元测试
pytest -m api             # 运行 API 测试
```

## 测试分类

### 前端测试 (Vitest)

#### 1. 工具函数测试 (`treeUtils.test.ts`)
- `addIsLeafProperty`: 测试树节点 isLeaf 属性添加
- `findFileParentDirectory`: 测试文件父目录查找

#### 2. API 服务测试 (`dataManagement.test.ts`)
- `uploadFile`: 测试文件上传 FormData 构造
  - UUID 目录支持
  - 数字目录支持
  - 可选参数处理

### 后端测试 (pytest)

#### 1. 模型单元测试 (`test_models.py`)
- `TestDirectoryModel`: 目录模型测试
  - 创建目录
  - 层级关系
  - 软删除
- `TestFileModel`: 文件模型测试
  - 创建文件
  - 文件移动
  - 软删除

#### 2. API 集成测试 (`test_data_management_api.py`)
- 目录树获取
- 文件上传 (UUID/数字目录)
- 文件移动
- 文件删除
- 文件预览/下载
- 权限验证

## 测试标记 (Markers)

后端测试使用 pytest markers 进行分类:

- `@pytest.mark.unit`: 单元测试
- `@pytest.mark.integration`: 集成测试
- `@pytest.mark.api`: API 测试
- `@pytest.mark.slow`: 慢速测试

使用示例:
```bash
pytest -m unit        # 只运行单元测试
pytest -m "not slow"  # 跳过慢速测试
```

## Fixtures

后端测试提供了以下 fixtures (在 `conftest.py` 中定义):

- `api_client`: DRF API 客户端
- `authenticated_client`: 已认证的 API 客户端
- `test_user`: 测试用户
- `test_directory`: 测试目录
- `test_file`: 测试文件
- `cleanup_media_files`: 自动清理上传的文件

## 测试报告

运行 `run_tests.py` 会生成:

1. **终端输出**: 彩色格式化的测试结果
2. **JSON 报告**: `test-report.json` 包含详细的测试统计

报告内容:
```json
{
  "frontend": {
    "success": true,
    "passed": 13,
    "failed": 0,
    "total": 13
  },
  "backend": {
    "success": true,
    "passed": 20,
    "failed": 0,
    "total": 20,
    "duration": 2.5
  },
  "total_passed": 33,
  "total_failed": 0,
  "total_tests": 33,
  "timestamp": "2024-01-15T10:30:00"
}
```

## 覆盖率

**前端覆盖率:**
```bash
cd frontend
npm run test:coverage
```
报告生成在 `frontend/coverage/`

**后端覆盖率:**
```bash
cd backend
pytest --cov=. --cov-report=html
```
报告生成在 `backend/htmlcov/`

## CI/CD 集成

可以在 CI/CD 管道中使用:

```yaml
# GitHub Actions 示例
- name: Run tests
  run: python run_tests.py
  
- name: Upload test report
  uses: actions/upload-artifact@v3
  with:
    name: test-report
    path: test-report.json
```

## 注意事项

1. **数据库**: 后端测试使用 Django 的测试数据库，每次测试后自动清理
2. **媒体文件**: 上传的测试文件会在测试后自动删除
3. **并行运行**: 前端测试支持并行，后端测试建议串行运行避免数据库冲突
4. **超时**: 测试超时设置为 5 分钟，可以在 `run_tests.py` 中调整

## 添加新测试

### 前端测试示例:

```typescript
import { describe, it, expect } from 'vitest'

describe('我的功能', () => {
  it('应该正常工作', () => {
    expect(myFunction()).toBe(expected)
  })
})
```

### 后端测试示例:

```python
import pytest

@pytest.mark.unit
def test_my_function(test_user):
    result = my_function(test_user)
    assert result == expected
```

## 故障排除

### 前端测试失败
- 检查 Node.js 版本 (推荐 18+)
- 运行 `npm install` 确保依赖已安装
- 检查 `vitest.config.ts` 配置

### 后端测试失败
- 检查 Python 版本 (推荐 3.10+)
- 运行 `pip install -r requirements.txt`
- 检查数据库连接配置
- 确保 Django settings 正确

## 最佳实践

1. **编写测试优先**: 新功能先写测试
2. **保持测试独立**: 每个测试应该独立运行
3. **使用 fixtures**: 复用测试数据和设置
4. **清晰的断言**: 使用描述性的断言消息
5. **定期运行**: 每次提交前运行测试
6. **维护测试**: 代码变更时更新相关测试

## 联系

如有问题，请联系开发团队或查看项目文档。
```