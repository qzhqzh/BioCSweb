#!/bin/bash

# 等待数据库就绪
echo "Waiting for PostgreSQL..."
while ! nc -z db 5432; do
  sleep 0.1
done
echo "PostgreSQL is ready!"

# 运行数据库迁移
echo "Running migrations..."
python manage.py makemigrations
python manage.py migrate

# 创建超级用户（如果不存在）
echo "Creating superuser..."
python manage.py shell <<EOF
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print('Superuser created successfully')
else:
    print('Superuser already exists')
EOF

# 启动服务器
echo "Starting server..."
python manage.py runserver 0.0.0.0:8000
