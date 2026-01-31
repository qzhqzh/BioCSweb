# BioCS - AI Chat Web 应用

一个基于 Django + Vue 3 + PostgreSQL 构建的交互式 AI 聊天网站。

## 技术栈

### 后端
- Django 5.0
- Django REST Framework
- PostgreSQL 15
- JWT 身份认证
- Docker & Docker Compose

### 前端
- Vue 3.4 (Composition API)
- TypeScript
- Vite 5.0
- Element Plus
- Pinia (状态管理)
- Markdown-it (Markdown 渲染)
- Highlight.js (代码高亮)

### 开发工具
- **MCP (Model Context Protocol)**: 使用 Docker 容器运行的 awesome-copilot 服务器
- **GitHub Copilot**: AI 辅助编程，配置了自定义指令和代理
- **Visual Studio Code**: 主要开发环境

## 功能特性

- ✅ 用户注册/登录/登出
- ✅ JWT 令牌认证
- ✅ 邮件发送（注册密码、密码重置）
- ✅ 密码管理（修改密码、忘记密码）
- ✅ 多对话管理
- ✅ AI 聊天交互
- ✅ Markdown 渲染
- ✅ 代码语法高亮
- ✅ 文件下载支持
- ✅ 响应式设计

## 快速开始

### 方式一：使用 Docker Compose（推荐）

1. 克隆项目
```bash
git clone <repository-url>
cd BioCSweb
```

2. 配置环境变量
```bash
# 后端
cp backend/.env.example backend/.env
# 编辑 backend/.env，配置邮件服务器（用于发送注册密码和密码重置邮件）

# 前端
cp frontend/.env.example frontend/.env
```

**重要**：配置邮件服务器
```env
# 在 backend/.env 中配置
EMAIL_HOST=smtp.163.com
EMAIL_PORT=465
EMAIL_USE_SSL=True
EMAIL_HOST_USER=your-email@163.com
EMAIL_HOST_PASSWORD=your-authorization-code  # 163邮箱授权码
```

> 注意：邮件配置是必需的，用于发送用户注册时的初始密码。详见 [EMAIL_FEATURE.md](docs/EMAIL_FEATURE.md)

3. 启动服务
```bash
docker-compose up -d
```

4. 访问应用
- 前端: http://localhost:5173
- 后端 API: http://localhost:8000/api
- 管理后台: http://localhost:8000/admin

默认管理员账户：
- 用户名: admin
- 密码: admin123

## Git 和版本管理

本项目使用 [Conventional Commits](https://www.conventionalcommits.org/zh-hans/) 规范。

### 提交代码

```bash
# 使用 Commitizen 交互式提交（推荐）
npm run commit

# 或手动提交
git commit -m "feat(auth): 添加用户登录功能"
```

### 生成 Changelog

```bash
# 手动生成
npm run changelog

# 发布新版本时自动生成
npm version patch  # 0.1.0 -> 0.1.1
npm version minor  # 0.1.0 -> 0.2.0
npm version major  # 1.0.0 -> 2.0.0
```

### 详细文档

- [GIT_GUIDE.md](GIT_GUIDE.md) - Git 使用完整指南
- [GIT_CONVENTION.md](GIT_CONVENTION.md) - 提交规范详解
- [GIT_QUICK_REF.md](GIT_QUICK_REF.md) - 常用命令速查
- [CHANGELOG.md](CHANGELOG.md) - 项目变更日志
- [docs/EMAIL_FEATURE.md](docs/EMAIL_FEATURE.md) - 邮件功能详细文档

## MCP 配置

项目使用 awesome-copilot MCP 服务器，配置位于 [.vscode/mcp.json](.vscode/mcp.json)。

该服务器提供：
- GitHub Copilot 的增强提示和指令
- 自定义代理（agents）
- 代码模板和最佳实践
- 多种编程语言的支持

### 可用的工具和资源

awesome-copilot MCP 服务器提供以下功能：

- **搜索指令**: 搜索预定义的提示、指令和代理
- **加载集合**: 加载特定的工具和资源集合
- **自定义提示**: 访问各种开发场景的专业提示

## 项目结构

```
BioCSweb/
├── .github/
│   └── copilot/
│       ├── instructions/      # Copilot 编码指令
│       │   ├── python.instructions.md
│       │   ├── vuejs3.instructions.md
│       │   ├── python-mcp-server.instructions.md
│       │   ├── langchain-python.instructions.md
│   GitHub Copilot 增强功能

本项目配置了丰富的 GitHub Copilot 自定义资源，涵盖 Python、Django、PostgreSQL、Vue.js 等技术栈：

#### 自动应用的编码指令
- **Python 文件** (`.py`): 自动应用 PEP 8、类型提示、文档字符串规范
- **Vue 文件** (`.vue`, `.ts`, `.js`): 自动应用 Vue 3 Composition API 最佳实践
- **MCP 项目**: 自动应用 FastMCP 和 Python SDK 指南

#### 专业化的 AI 代理
- **@python-mcp-expert**: Python MCP 服务器开发专家
- **@postgresql-dba**: PostgreSQL 数据库管理和优化

#### 任务特定提示
- 使用 `/postgresql-optimization` 优化数据库查询
- 使用 `/postgresql-code-review` 审查 SQL 代码质量
- 使用 `/python-mcp-server-generator` 生成 MCP 服务器项目

### 使用 awesome-copilot MCP 服务器

在 GitHub Copilot Chat 中，您可以使用以下命令：

```bash
# 搜索相关的指令和提示
/mcp.awesome-copilot.search_instructions python django postgres vue

# 获取搜索提示
/mcp.awesome-copilot.get_search_prompt <关键词>

# 列出可用集合
/mcp.awesome-copilot.list_collections

# 加载特定集合
/mcp.awesome-copilot.load_collection <collection-id>
```

详细的 Copilot 资源使用说明，请参阅 [.github/copilot/INDEX.md](.github/copilot/INDEX.md)          # Copilot 专业代理
│       │   ├── python-mcp-expert.agent.md
│       │   └── postgresql-dba.agent.md
│       └── INDEX.md           # Copilot 资源索引
├── .vscode/
│   └── mcp.json              # MCP 服务器配置
└── README.md                 # 项目文档
```

## 开发指南

### 使用 awesome-copilot

在 GitHub Copilot Chat 中，您可以使用以下命令：

- `/awesome-copilot <command>` - 访问 awesome-copilot 功能
- 使用 MCP 工具搜索相关的提示和指令

### 贡献指南

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 资源

- [Model Context Protocol (MCP) 文档](https://modelcontextprotocol.io/)
- [awesome-copilot GitHub 仓库](https://github.com/microsoft/mcp-dotnet-samples)
- [GitHub Copilot 文档](https://docs.github.com/en/copilot)

## 许可证

待定

## 联系方式

如有问题或建议，请创建 Issue 或 Pull Request。
