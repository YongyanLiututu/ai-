#!/bin/bash
# Linux/Mac前端启动脚本

echo "========================================"
echo "AI文档审理系统 - 前端启动脚本"
echo "========================================"
echo ""

# 检查是否在frontend目录
if [ ! -d "src" ]; then
    echo "[错误] 请在frontend目录下运行此脚本"
    echo "当前目录: $(pwd)"
    exit 1
fi

# 检查Node.js
if ! command -v node &> /dev/null; then
    echo "[错误] 未找到Node.js，请先安装Node.js"
    echo "下载地址: https://nodejs.org/"
    exit 1
fi

# 检查依赖
if [ ! -d "node_modules" ]; then
    echo "[信息] 依赖包未安装，正在安装..."
    echo "[提示] 这可能需要几分钟时间，请耐心等待..."
    npm install
    if [ $? -ne 0 ]; then
        echo "[错误] 依赖安装失败"
        echo "[提示] 可以尝试使用国内镜像: npm install --registry=https://registry.npmmirror.com"
        exit 1
    fi
    echo "[成功] 依赖安装完成"
    echo ""
fi

# 启动服务
echo "========================================"
echo "[信息] 启动前端开发服务器..."
echo "[信息] 服务地址: http://localhost:3000"
echo "========================================"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

npm run dev

