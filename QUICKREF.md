# BioCS 快速参考

## 快速启动

### Windows
```bash
# Docker 方式
start.bat

# 本地开发
dev.bat
```

### Linux/Mac
```bash
# Docker 方式
chmod +x start.sh
./start.sh

# 本地开发
chmod +x dev.sh
./dev.sh
```

## 访问地址

- 前端: http://localhost:5173
- 后端 API: http://localhost:8000/api
- 管理后台: http://localhost:8000/admin

## 默认账户

- 用户名: admin
- 密码: admin123

## 常用命令

### Docker

```bash
# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down

# 重启服务
docker-compose restart

# 重新构建
docker-compose up -d --build
```

### Django

```bash
# 进入虚拟环境
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate

# 运行迁移
python manage.py makemigrations
python manage.py migrate

# 创建超级用户
python manage.py createsuperuser

# 启动开发服务器
python manage.py runserver

# 进入 Shell
python manage.py shell

# 收集静态文件
python manage.py collectstatic
```

### Vue

```bash
cd frontend

# 安装依赖
npm install

# 开发模式
npm run dev

# 构建生产版本
npm run build

# 预览生产版本
npm run preview

# 代码检查
npm run lint
```

## API 端点速查

### 认证

```bash
# 注册
POST /api/accounts/register/
{
  "username": "user",
  "email": "user@example.com",
  "password": "password123"
}

# 登录
POST /api/accounts/login/
{
  "username": "user",
  "password": "password123"
}

# 刷新令牌
POST /api/accounts/refresh/
{
  "refresh": "refresh_token"
}

# 获取个人资料
GET /api/accounts/profile/
Authorization: Bearer <access_token>

# 更新个人资料
PUT /api/accounts/profile/
Authorization: Bearer <access_token>
{
  "email": "new@example.com",
  "bio": "新的个人简介"
}
```

### 聊天

```bash
# 获取对话列表
GET /api/chat/conversations/
Authorization: Bearer <access_token>

# 创建对话
POST /api/chat/conversations/
Authorization: Bearer <access_token>
{
  "title": "新对话"
}

# 获取对话详情
GET /api/chat/conversations/{id}/
Authorization: Bearer <access_token>

# 删除对话
DELETE /api/chat/conversations/{id}/
Authorization: Bearer <access_token>

# 发送消息
POST /api/chat/send/
Authorization: Bearer <access_token>
{
  "message": "你好，请帮我分析这段代码",
  "conversation_id": 1  # 可选，不提供则创建新对话
}
```

## 目录结构

```
BioCSweb/
├── backend/                    # Django 后端
│   ├── biocs/                 # 项目配置
│   │   ├── settings.py       # 主配置文件
│   │   ├── urls.py           # URL 路由
│   │   └── wsgi.py           # WSGI 入口
│   ├── accounts/              # 用户认证
│   │   ├── models.py         # User 模型
│   │   ├── views.py          # 认证视图
│   │   ├── serializers.py    # 序列化器
│   │   └── urls.py           # 认证路由
│   ├── chat/                  # 聊天功能
│   │   ├── models.py         # 聊天模型
│   │   ├── views.py          # 聊天视图
│   │   ├── serializers.py    # 序列化器
│   │   └── urls.py           # 聊天路由
│   ├── requirements.txt       # Python 依赖
│   ├── manage.py             # Django CLI
│   ├── Dockerfile            # Docker 配置
│   ├── entrypoint.sh         # 启动脚本
│   ├── .env.example          # 环境变量模板
│   └── .gitignore
│
├── frontend/                  # Vue 3 前端
│   ├── src/
│   │   ├── main.ts           # 应用入口
│   │   ├── App.vue           # 根组件
│   │   ├── router/           # 路由配置
│   │   │   └── index.ts
│   │   ├── stores/           # Pinia 状态管理
│   │   │   ├── auth.ts      # 认证状态
│   │   │   └── chat.ts      # 聊天状态
│   │   ├── services/         # API 服务
│   │   │   ├── api.ts       # Axios 配置
│   │   │   ├── auth.ts      # 认证 API
│   │   │   └── chat.ts      # 聊天 API
│   │   ├── views/            # 页面组件
│   │   │   ├── LoginView.vue
│   │   │   ├── RegisterView.vue
│   │   │   ├── ChatView.vue
│   │   │   └── ProfileView.vue
│   │   ├── utils/            # 工具函数
│   │   │   ├── markdown.ts  # Markdown 渲染
│   │   │   └── format.ts    # 格式化工具
│   │   └── assets/           # 静态资源
│   │       └── main.scss    # 全局样式
│   ├── package.json          # NPM 依赖
│   ├── vite.config.ts        # Vite 配置
│   ├── tsconfig.json         # TypeScript 配置
│   ├── Dockerfile            # Docker 配置
│   ├── nginx.conf            # Nginx 配置
│   ├── .env.example          # 环境变量模板
│   └── .gitignore
│
├── docker-compose.yml         # Docker Compose 配置
├── start.bat                  # Windows 启动脚本
├── start.sh                   # Linux/Mac 启动脚本
├── dev.bat                    # Windows 开发脚本
├── dev.sh                     # Linux/Mac 开发脚本
├── README.md                  # 项目说明
└── DEVELOPMENT.md             # 开发文档
```

## 关键配置文件

### backend/.env
```env
SECRET_KEY=django-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=biocs_db
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

AI_API_ENDPOINT=http://localhost:8810/process
AI_API_TIMEOUT=300
```

### frontend/.env
```env
VITE_API_BASE_URL=http://localhost:8000
```

## 问题排查

### 数据库问题
```bash
# 检查 PostgreSQL 状态
docker ps | grep postgres

# 进入数据库容器
docker exec -it biocsweb_db_1 psql -U postgres -d biocs_db

# 查看表
\dt

# 退出
\q
```

### 后端问题
```bash
# 查看后端日志
docker-compose logs backend

# 进入后端容器
docker exec -it biocsweb_backend_1 bash

# 运行 Django Shell
python manage.py shell
```

### 前端问题
```bash
# 查看前端日志
docker-compose logs frontend

# 清除缓存
rm -rf frontend/node_modules frontend/.vite
npm install
```

## 开发技巧

### 数据库迁移
```bash
# 创建迁移文件
python manage.py makemigrations

# 查看 SQL
python manage.py sqlmigrate chat 0001

# 应用迁移
python manage.py migrate

# 回滚迁移
python manage.py migrate chat 0001
```

### 测试 API
```bash
# 使用 curl
curl -X POST http://localhost:8000/api/accounts/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@example.com","password":"test123"}'

# 使用 httpie
http POST localhost:8000/api/accounts/login/ \
  username=test password=test123
```

### Vue DevTools
- 安装 Vue DevTools 浏览器扩展
- 在开发者工具中查看 Pinia 状态
- 实时调试组件和路由

## 生产部署清单

- [ ] 修改 SECRET_KEY
- [ ] 设置 DEBUG=False
- [ ] 配置 ALLOWED_HOSTS
- [ ] 使用强密码
- [ ] 启用 HTTPS
- [ ] 配置 nginx 反向代理
- [ ] 设置环境变量
- [ ] 配置日志记录
- [ ] 启用数据库备份
- [ ] 设置速率限制
- [ ] 配置 CDN（静态资源）
- [ ] 监控和告警

## 相关资源

- [Django 文档](https://docs.djangoproject.com/)
- [Vue 3 文档](https://vuejs.org/)
- [Element Plus 文档](https://element-plus.org/)
- [Pinia 文档](https://pinia.vuejs.org/)
- [Docker 文档](https://docs.docker.com/)
