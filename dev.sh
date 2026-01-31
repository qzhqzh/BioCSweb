#!/bin/bash

echo "===================================="
echo "BioCS 本地开发环境启动"
echo "===================================="
echo ""

echo "提示: 请确保 PostgreSQL 已在本地运行"
echo ""
read -p "按回车键继续..."

cd backend

echo "[后端] 激活虚拟环境..."
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "虚拟环境不存在，正在创建..."
    python3 -m venv venv
    source venv/bin/activate
    echo "安装依赖..."
    pip install -r requirements.txt
fi

echo "[后端] 运行数据库迁移..."
python manage.py makemigrations
python manage.py migrate

echo "[后端] 启动服务器..."
gnome-terminal -- bash -c "python manage.py runserver; exec bash" 2>/dev/null || \
xterm -e "python manage.py runserver" 2>/dev/null || \
python manage.py runserver &

cd ../frontend

echo "[前端] 安装依赖..."
if [ ! -d "node_modules" ]; then
    npm install
fi

echo "[前端] 启动开发服务器..."
gnome-terminal -- bash -c "npm run dev; exec bash" 2>/dev/null || \
xterm -e "npm run dev" 2>/dev/null || \
npm run dev &

echo ""
echo "===================================="
echo "开发环境已启动！"
echo "===================================="
echo ""
echo "前端: http://localhost:5173"
echo "后端: http://localhost:8000"
echo ""
