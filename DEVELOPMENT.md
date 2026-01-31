# BioCS 项目开发文档

## 项目概述

BioCS 是一个功能完整的 AI 聊天网站，提供用户认证、对话管理和 AI 交互功能。

## 核心功能

### 1. 用户认证系统
- 用户注册（用户名、邮箱、密码）
- 用户登录（JWT 令牌）
- 自动令牌刷新
- 用户资料管理

### 2. 对话管理
- 创建新对话
- 查看对话列表
- 选择对话
- 删除对话
- 对话持久化

### 3. AI 交互
- 发送消息到 AI
- 接收 Markdown 格式回复
- 代码语法高亮显示
- 结果文件下载
- 实时加载状态

## 技术架构

### 后端架构

```
backend/
├── biocs/              # Django 项目配置
│   ├── settings.py    # 配置：数据库、JWT、CORS、API
│   ├── urls.py        # 主路由配置
│   ├── wsgi.py        # WSGI 入口
│   └── asgi.py        # ASGI 入口
├── accounts/          # 用户认证应用
│   ├── models.py      # User 模型（扩展 AbstractUser）
│   ├── views.py       # 注册、登录、登出、资料 API
│   ├── serializers.py # 用户序列化器
│   └── urls.py        # 认证路由
├── chat/              # 聊天应用
│   ├── models.py      # Conversation, Message, ResultFile, APIConfiguration
│   ├── views.py       # 发送消息、对话 CRUD API
│   ├── serializers.py # 聊天数据序列化器
│   └── urls.py        # 聊天路由
├── requirements.txt   # Python 依赖
├── Dockerfile         # 后端容器配置
└── entrypoint.sh      # 启动脚本（迁移、超级用户）
```

#### 数据模型

**User (accounts/models.py)**
- 继承 AbstractUser
- 字段: avatar, bio, created_at, updated_at

**Conversation (chat/models.py)**
- user: 外键到 User
- title: 对话标题
- thread_id: AI 对话线程 ID
- message_count: 消息计数
- created_at, updated_at

**Message (chat/models.py)**
- conversation: 外键到 Conversation
- role: user/assistant
- content: 消息内容（支持 Markdown）
- created_at

**ResultFile (chat/models.py)**
- message: 外键到 Message
- name: 文件名
- path: 文件路径
- file_type: 文件类型
- size: 文件大小

#### API 端点

**认证 API (/api/accounts/)**
- POST /register/ - 用户注册
- POST /login/ - 用户登录
- POST /logout/ - 用户登出
- POST /refresh/ - 刷新令牌
- GET /profile/ - 获取用户资料
- PUT /profile/ - 更新用户资料

**聊天 API (/api/chat/)**
- GET /conversations/ - 对话列表
- POST /conversations/ - 创建对话
- GET /conversations/{id}/ - 对话详情
- DELETE /conversations/{id}/ - 删除对话
- POST /send/ - 发送消息

### 前端架构

```
frontend/src/
├── main.ts              # 应用入口
├── App.vue              # 根组件
├── router/
│   └── index.ts         # 路由配置（守卫）
├── stores/
│   ├── auth.ts          # 认证状态管理
│   └── chat.ts          # 聊天状态管理
├── services/
│   ├── api.ts           # Axios 实例（拦截器）
│   ├── auth.ts          # 认证 API 服务
│   └── chat.ts          # 聊天 API 服务
├── views/
│   ├── LoginView.vue    # 登录页面
│   ├── RegisterView.vue # 注册页面
│   ├── ChatView.vue     # 聊天主界面
│   └── ProfileView.vue  # 用户资料页
├── utils/
│   ├── markdown.ts      # Markdown 渲染
│   └── format.ts        # 格式化工具
├── assets/
│   └── main.scss        # 全局样式
└── types/
    └── index.ts         # TypeScript 类型定义
```

#### 状态管理 (Pinia)

**authStore (stores/auth.ts)**
- State: user, accessToken, refreshToken
- Actions: login(), register(), logout(), updateProfile()
- Getters: isAuthenticated
- 持久化: localStorage

**chatStore (stores/chat.ts)**
- State: conversations, currentConversation, sending
- Actions:
  - fetchConversations()
  - fetchConversation(id)
  - createConversation(title)
  - deleteConversation(id)
  - sendMessage(content, conversationId)
  - clearCurrentConversation()

#### 路由守卫

```typescript
router.beforeEach((to, from, next) => {
  const requiresAuth = to.meta.requiresAuth !== false
  
  if (requiresAuth && !authStore.isAuthenticated) {
    // 未登录，重定向到登录页
    next({ name: 'login', query: { redirect: to.fullPath } })
  } else if (!requiresAuth && authStore.isAuthenticated) {
    // 已登录，访问登录/注册页，重定向到首页
    next({ name: 'home' })
  } else {
    next()
  }
})
```

## 关键实现

### JWT 认证流程

1. 用户登录 → 后端返回 access_token 和 refresh_token
2. 前端存储令牌到 localStorage
3. 每次请求自动添加 Bearer token
4. 令牌过期 (401) → 自动使用 refresh_token 刷新
5. 刷新成功 → 重试原请求
6. 刷新失败 → 清除令牌，重定向登录

### AI 消息处理流程

1. 用户在 ChatView 输入消息
2. 调用 chatStore.sendMessage(content, conversationId)
3. 如果没有 conversationId，先创建新对话
4. 发送 POST /api/chat/send/ 请求
5. 后端调用外部 AI API (http://localhost:8810/process)
6. 解析 AI 响应：message + files
7. 保存用户消息、AI 回复、结果文件到数据库
8. 返回更新后的对话数据
9. 前端更新 UI，渲染 Markdown，显示文件

### Markdown 渲染

```typescript
// utils/markdown.ts
import MarkdownIt from 'markdown-it'
import hljs from 'highlight.js'

const md = new MarkdownIt({
  html: true,
  linkify: true,
  typographer: true,
  highlight: (str, lang) => {
    if (lang && hljs.getLanguage(lang)) {
      return hljs.highlight(str, { language: lang }).value
    }
    return ''
  }
})

export const renderMarkdown = (content: string): string => {
  return md.render(content)
}
```

## 部署指南

### Docker 部署（推荐）

1. **配置环境变量**
```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

2. **构建并启动容器**
```bash
docker-compose up -d
```

3. **查看日志**
```bash
docker-compose logs -f
```

4. **停止服务**
```bash
docker-compose down
```

### 本地开发

#### 后端

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

#### 前端

```bash
cd frontend
npm install
npm run dev
```

## 环境变量配置

### backend/.env

```env
# Django 配置
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# 数据库配置
DB_NAME=biocs_db
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

# AI API 配置
AI_API_ENDPOINT=http://localhost:8810/process
AI_API_TIMEOUT=300
```

### frontend/.env

```env
VITE_API_BASE_URL=http://localhost:8000
```

## 测试

### 手动测试流程

1. **用户注册**
   - 访问 http://localhost:5173/register
   - 填写用户名、邮箱、密码
   - 提交注册

2. **用户登录**
   - 访问 http://localhost:5173/login
   - 输入用户名和密码
   - 成功登录后跳转到聊天页

3. **创建对话**
   - 点击"新对话"按钮
   - 输入第一条消息

4. **发送消息**
   - 在输入框输入问题
   - 按 Enter 或点击"发送"
   - 等待 AI 回复

5. **查看结果**
   - 查看 Markdown 渲染的回复
   - 查看代码高亮
   - 下载结果文件

6. **管理对话**
   - 在侧边栏查看对话列表
   - 切换不同对话
   - 删除对话

7. **更新资料**
   - 点击用户头像
   - 选择"个人资料"
   - 修改邮箱和简介

## 故障排除

### 数据库连接失败
- 检查 PostgreSQL 是否运行: `docker ps` 或 `pg_isready`
- 验证 .env 配置是否正确
- 检查数据库是否已创建: `createdb biocs_db`

### 前端无法连接后端
- 确认后端运行在 8000 端口: `curl http://localhost:8000/api/`
- 检查 VITE_API_BASE_URL 配置
- 查看浏览器控制台 Network 标签的请求

### JWT 令牌问题
- 清除浏览器 localStorage: `localStorage.clear()`
- 检查令牌是否过期
- 验证 SECRET_KEY 配置一致

### AI API 调用失败
- 确认 AI 服务运行在 8810 端口
- 检查 AI_API_ENDPOINT 配置
- 查看后端日志: `docker-compose logs backend`

### CORS 错误
- 检查 settings.py 中的 CORS_ALLOWED_ORIGINS
- 确认前端 URL 在允许列表中
- 验证请求头是否包含 Origin

## 性能优化建议

1. **后端优化**
   - 添加 Redis 缓存（用户会话、对话列表）
   - 使用 Celery 异步处理 AI 请求
   - 启用数据库查询优化（select_related, prefetch_related）

2. **前端优化**
   - 使用虚拟滚动处理长对话
   - 添加消息分页加载
   - 实施代码分割（路由懒加载）
   - 压缩图片和静态资源

3. **数据库优化**
   - 为常用查询字段添加索引
   - 定期清理旧数据
   - 使用连接池

## 安全考虑

1. **认证安全**
   - JWT 令牌设置合理过期时间
   - 使用 HTTPS（生产环境）
   - 实施速率限制

2. **数据验证**
   - 后端严格验证所有输入
   - 使用 DRF 序列化器验证
   - 防止 SQL 注入（使用 ORM）

3. **XSS 防护**
   - Markdown 渲染过滤危险标签
   - CSP 头部配置
   - 输入输出编码

## 扩展功能建议

- [ ] 实时消息推送（WebSocket）
- [ ] 对话分享功能
- [ ] 对话搜索
- [ ] 导出对话历史
- [ ] 多模态支持（图片上传）
- [ ] 对话模板
- [ ] AI 模型选择
- [ ] 用户统计面板
- [ ] 管理后台增强

## 许可证

MIT License
