@echo off
echo ========================================
echo ERP API 快速启动脚本
echo ========================================
echo.
echo 重要提示：本项目使用老师提供的Docker容器数据库
echo 容器名称：erp-api-postgres, erp-api-mongo
echo.

echo [1/6] 检查Python环境...
python --version
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)
echo.

echo [2/6] 检查Docker容器状态...
docker ps | findstr erp-api-postgres >nul 2>&1
if errorlevel 1 (
    echo [警告] PostgreSQL容器未运行，正在启动...
    docker start erp-api-postgres
    timeout /t 3 >nul
) else (
    echo [✓] PostgreSQL容器已运行
)

docker ps | findstr erp-api-mongo >nul 2>&1
if errorlevel 1 (
    echo [警告] MongoDB容器未运行，正在启动...
    docker start erp-api-mongo
    timeout /t 3 >nul
) else (
    echo [✓] MongoDB容器已运行
)
echo.

echo [3/6] 检查Redis服务...
redis-cli PING >nul 2>&1
if errorlevel 1 (
    echo [警告] Redis服务未启动！
    echo 请手动启动Redis服务：redis-server
    echo 或使用Docker：docker run -d -p 6379:6379 redis
    echo.
    echo 按任意键继续（如果Redis已在其他方式运行）...
    pause >nul
) else (
    echo [✓] Redis服务已运行
)
echo.

echo [4/6] 安装依赖包...
pip install -r requirements.txt
if errorlevel 1 (
    echo 警告: 依赖安装可能有问题，但继续尝试启动...
)
echo.

echo [5/6] 检查环境变量文件...
if not exist .env (
    echo [提示] 未找到.env文件，使用默认配置
    echo 默认配置已设置好连接老师的数据库，通常无需修改
    echo 如需自定义配置，请复制.env.example为.env并修改
)
echo.

echo [6/6] 启动Flask应用...
echo ========================================
echo 服务地址: http://localhost:5000
echo 健康检查: http://localhost:5000/health
echo 按 Ctrl+C 停止服务
echo ========================================
echo.

python run.py

pause
