@echo off
echo ====================================
echo BioCS 本地开发环境启动
echo ====================================
echo.

echo 提示: 请确保 PostgreSQL 已在本地运行
echo.
pause

cd backend

echo [后端] 激活虚拟环境...
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo 虚拟环境不存在，正在创建...
    python -m venv venv
    call venv\Scripts\activate.bat
    echo 安装依赖...
    pip install -r requirements.txt
)

echo [后端] 运行数据库迁移...
python manage.py makemigrations
python manage.py migrate

echo [后端] 启动服务器...
start "BioCS Backend" cmd /k python manage.py runserver

cd ..\frontend

echo [前端] 安装依赖...
if not exist node_modules (
    npm install
)

echo [前端] 启动开发服务器...
start "BioCS Frontend" cmd /k npm run dev

echo.
echo ====================================
echo 开发环境已启动！
echo ====================================
echo.
echo 前端: http://localhost:5173
echo 后端: http://localhost:8000
echo.
