@echo off
echo ====================================
echo BioCS 应用启动脚本
echo ====================================
echo.

echo [1/4] 检查 Docker...
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到 Docker，请先安装 Docker
    pause
    exit /b 1
)
echo Docker 已安装 ✓
echo.

echo [2/4] 配置环境变量...
if not exist backend\.env (
    echo 创建 backend\.env 文件...
    copy backend\.env.example backend\.env >nul
    echo backend\.env 已创建 ✓
) else (
    echo backend\.env 已存在 ✓
)

if not exist frontend\.env (
    echo 创建 frontend\.env 文件...
    copy frontend\.env.example frontend\.env >nul
    echo frontend\.env 已创建 ✓
) else (
    echo frontend\.env 已存在 ✓
)
echo.

echo [3/4] 启动 Docker 容器...
docker-compose up -d
echo.

echo [4/4] 等待服务启动...
timeout /t 5 /nobreak >nul
echo.

echo ====================================
echo 应用已成功启动！
echo ====================================
echo.
echo 前端地址: http://localhost:5173
echo 后端 API: http://localhost:8000/api
echo 管理后台: http://localhost:8000/admin
echo.
echo 默认管理员账户:
echo 用户名: admin
echo 密码: admin123
echo.
echo 查看日志: docker-compose logs -f
echo 停止服务: docker-compose down
echo ====================================
pause
