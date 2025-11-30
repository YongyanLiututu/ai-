@echo off
REM Windows后端启动脚本

echo ========================================
echo AI文档审理系统 - 后端启动脚本
echo ========================================
echo.

REM 检查是否在backend目录
if not exist "app" (
    echo [错误] 请在backend目录下运行此脚本
    echo 当前目录: %CD%
    pause
    exit /b 1
)

REM 检查虚拟环境
if not exist "venv" (
    echo [信息] 虚拟环境不存在，正在创建...
    python -m venv venv
    if errorlevel 1 (
        echo [错误] 创建虚拟环境失败，请检查Python是否已安装
        pause
        exit /b 1
    )
    echo [成功] 虚拟环境创建成功
    echo.
)

REM 激活虚拟环境
echo [信息] 激活虚拟环境...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [错误] 激活虚拟环境失败
    pause
    exit /b 1
)

REM 检查依赖
echo [信息] 检查依赖包...
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo [信息] 依赖包未安装，正在安装...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [错误] 依赖安装失败
        echo [提示] 可以尝试使用国内镜像: pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
        pause
        exit /b 1
    )
    echo [成功] 依赖安装完成
    echo.
)

REM 创建存储目录
if not exist "storage" (
    echo [信息] 创建存储目录...
    mkdir storage\kb\pdfs
    mkdir storage\user_docs\pdfs
    mkdir storage\reviews
    mkdir storage\kb\bm25_index
    echo [成功] 存储目录创建完成
    echo.
)

REM 启动服务
echo ========================================
echo [信息] 启动后端服务...
echo [信息] 服务地址: http://localhost:8000
echo [信息] API文档: http://localhost:8000/docs
echo ========================================
echo.
echo 按 Ctrl+C 停止服务
echo.

python run.py

pause

