#!/bin/bash
# Linux/Mac后端启动脚本

echo "========================================"
echo "AI文档审理系统 - 后端启动脚本"
echo "========================================"
echo ""

# 检查是否在backend目录
if [ ! -d "app" ]; then
    echo "[错误] 请在backend目录下运行此脚本"
    echo "当前目录: $(pwd)"
    exit 1
fi

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "[信息] 虚拟环境不存在，正在创建..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "[错误] 创建虚拟环境失败，请检查Python是否已安装"
        exit 1
    fi
    echo "[成功] 虚拟环境创建成功"
    echo ""
fi

# 激活虚拟环境
echo "[信息] 激活虚拟环境..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "[错误] 激活虚拟环境失败"
    exit 1
fi

# 检查依赖
echo "[信息] 检查依赖包..."
if ! pip show fastapi > /dev/null 2>&1; then
    echo "[信息] 依赖包未安装，正在安装..."
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "[错误] 依赖安装失败"
        echo "[提示] 可以尝试使用国内镜像: pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple"
        exit 1
    fi
    echo "[成功] 依赖安装完成"
    echo ""
fi

# 创建存储目录
if [ ! -d "storage" ]; then
    echo "[信息] 创建存储目录..."
    mkdir -p storage/kb/pdfs
    mkdir -p storage/user_docs/pdfs
    mkdir -p storage/reviews
    mkdir -p storage/kb/bm25_index
    echo "[成功] 存储目录创建完成"
    echo ""
fi

# 启动服务
echo "========================================"
echo "[信息] 启动后端服务..."
echo "[信息] 服务地址: http://localhost:8000"
echo "[信息] API文档: http://localhost:8000/docs"
echo "========================================"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

python run.py

