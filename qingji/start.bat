@echo off
chcp 65001 >nul
title 轻记 - 智能个人记账应用

echo.
echo ========================================
echo   轻记 - 智能个人记账应用
echo ========================================
echo.

:: 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

:: 检查并安装依赖
echo [1/3] 检查依赖...
pip show flask >nul 2>&1
if errorlevel 1 (
    echo [提示] 正在安装依赖...
    pip install flask flask-sqlalchemy flask-login flask-cors
)

:: 创建必要的目录
if not exist "instance" mkdir instance
if not exist "uploads" mkdir uploads

:: 启动应用
echo [2/3] 启动服务器...
echo [3/3] 打开浏览器访问: http://127.0.0.1:5000
echo.
echo 按 Ctrl+C 停止服务器
echo.

python app.py

pause