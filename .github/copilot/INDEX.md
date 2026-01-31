# BioCSweb - Copilot 资源索引

本项目已配置了 GitHub Copilot 的自定义资源，用于支持 Python + Django + PostgreSQL + Vue.js + Agent Chat WebUI 技术栈的开发。

## 📁 项目结构

```
BioCSweb/
├── .github/
│   └── copilot/
│       ├── instructions/     # 编码指南和约定
│       ├── prompts/          # 特定任务的提示
│       └── agents/           # 专业化的 AI 代理
├── .vscode/
│   └── mcp.json             # MCP 服务器配置
└── README.md                # 项目文档
```

## 📚 已加载的资源

### 指令文件 (Instructions)

1. **python.instructions.md**
   - Python 编码规范和最佳实践
   - 类型提示、文档字符串、PEP 8 规范
   - 适用于: `**/*.py`

2. **vuejs3.instructions.md**
   - Vue.js 3 开发标准（Composition API + TypeScript）
   - 组件设计、状态管理、性能优化
   - 适用于: `**/*.vue, **/*.ts, **/*.js, **/*.scss`

3. **python-mcp-server.instructions.md**
   - 使用 Python SDK 构建 MCP 服务器
   - FastMCP、工具定义、传输配置
   - 适用于: `**/*.py, **/pyproject.toml, **/requirements.txt`

4. **langchain-python.instructions.md**
   - LangChain Python 开发指南
   - Runnable 接口、聊天模型、向量存储
   - 适用于: `**/*.py`

5. **agents.instructions.md**
   - 创建自定义 GitHub Copilot 代理
   - 代理设计模式和最佳实践
   - 适用于: `**/*.agent.md`

### 提示文件 (Prompts)

1. **postgresql-optimization.prompt.md**
   - PostgreSQL 性能优化专家
   - JSONB 操作、索引策略、查询调优
   - 工具: changes, search/codebase, edit/editFiles, problems

2. **postgresql-code-review.prompt.md**
   - PostgreSQL 代码审查助手
   - 最佳实践、反模式检测、安全审查
   - 工具: changes, search/codebase, edit/editFiles, problems

3. **python-mcp-server-generator.prompt.md**
   - 生成完整的 Python MCP 服务器项目
   - 项目结构、依赖管理、工具实现

### 代理 (Agents)

1. **python-mcp-expert.agent.md**
   - Python MCP 服务器开发专家
   - 模型: GPT-4.1
   - 专长: FastMCP、类型安全、异步编程

2. **postgresql-dba.agent.md**
   - PostgreSQL 数据库管理员
   - 数据库管理、查询优化、性能监控
   - 需要: `ms-ossdata.vscode-pgsql` 扩展

## 🚀 使用方法

### 在 GitHub Copilot Chat 中使用

1. **使用指令**：指令会自动应用到匹配的文件类型
   - 编辑 `.py` 文件时自动应用 Python 指令
   - 编辑 `.vue` 文件时自动应用 Vue.js 指令

2. **使用提示**：在聊天中引用特定提示
   ```
   @workspace /postgresql-optimization 优化这个查询
   @workspace /postgresql-code-review 审查这段 SQL 代码
   ```

3. **使用代理**：切换到专业代理获取专家建议
   ```
   @python-mcp-expert 帮我创建一个新的 MCP 服务器
   @postgresql-dba 分析这个数据库的性能问题
   ```

### MCP 服务器集成

项目已配置 awesome-copilot MCP 服务器，提供：
- 搜索和发现 Copilot 资源
- 加载预定义的指令和代理
- 访问丰富的开发模板和最佳实践

## 🎯 开发工作流示例

### Python + Django 后端开发

1. 使用 Python 指令编写符合规范的代码
2. 使用 PostgreSQL 优化提示调优数据库查询
3. 使用 Python MCP Expert 创建 API 集成

### Vue.js 前端开发

1. 使用 Vue.js 3 指令开发组件
2. 遵循 Composition API 和 TypeScript 最佳实践
3. 实现响应式状态管理

### 数据库管理

1. 使用 PostgreSQL DBA 代理管理数据库
2. 使用 PostgreSQL 代码审查检查 SQL 质量
3. 使用优化提示提升查询性能

## 📖 相关资源

- [GitHub Copilot 文档](https://docs.github.com/en/copilot)
- [awesome-copilot 仓库](https://github.com/microsoft/mcp-dotnet-samples)
- [Model Context Protocol](https://modelcontextprotocol.io/)

## 🔧 配置详情

所有配置文件位于：
- **指令**: `.github/copilot/instructions/`
- **提示**: `.github/copilot/prompts/`
- **代理**: `.github/copilot/agents/`
- **MCP 配置**: `.vscode/mcp.json`

## 📝 贡献指南

要添加新的 Copilot 资源：

1. 在相应目录创建新文件
2. 遵循 frontmatter 格式要求
3. 提供清晰的描述和使用说明
4. 测试确保资源正常工作
5. 更新此索引文件

## ⚡ 快速命令

```bash
# 搜索可用的 Copilot 资源
/mcp.awesome-copilot.search_instructions <keywords>

# 加载特定集合
/mcp.awesome-copilot.load_collection <collection-id>

# 获取搜索提示
/mcp.awesome-copilot.get_search_prompt <keywords>
```

---

**注意**: 某些代理（如 PostgreSQL DBA）需要安装特定的 VS Code 扩展才能正常工作。请查看各代理文件中的前置要求。
