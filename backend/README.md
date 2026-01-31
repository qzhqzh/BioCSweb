# BioCS 项目

## 项目说明
完整的 AI Chat 应用，包含用户认证、对话管理、Markdown 渲染等功能。

## 后端设置

### 1. 创建虚拟环境并安装依赖
```bash
cd backend
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

### 2. 配置环境变量
创建 `backend/.env` 文件：
```env
DEBUG=True
SECRET_KEY=your-secret-key-here
DB_NAME=biocs_db
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432
BIOCS_AI_API_URL=http://localhost:8810/process
CORS_ALLOWED_ORIGINS=http://localhost:5173
```

### 3. 初始化数据库
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 4. 运行后端服务
```bash
python manage.py runserver
```

## 前端设置

### 1. 安装依赖
```bash
cd frontend
npm install
```

### 2. 创建环境变量
创建 `frontend/.env` 文件：
```env
VITE_API_BASE_URL=/api
```

### 3. 运行前端服务
```bash
npm run dev
```

## 访问应用
- 前端：http://localhost:5173
- 后端 API：http://localhost:8000
- Django Admin：http://localhost:8000/admin

## 功能特性
- ✅ 用户注册/登录/登出
- ✅ JWT 认证
- ✅ 对话管理（创建、列表、详情、删除）
- ✅ AI 消息发送和接收
- ✅ Markdown 渲染
- ✅ 代码高亮
- ✅ 结果文件下载
- ✅ 响应式设计

## 技术栈
- **后端**：Django 5.0 + DRF + PostgreSQL
- **前端**：Vue 3 + TypeScript + Element Plus
- **认证**：JWT (djangorestframework-simplejwt)
- **样式**：SCSS
- **Markdown**：markdown-it + highlight.js
