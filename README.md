# AI文档审理系统

基于RAG和多Agent的AI文档风险分析平台

## 📁 项目结构

```
AI评审/
├── backend/              # 后端（FastAPI）
│   ├── app/             # 应用代码
│   ├── storage/         # 数据存储（自动创建）
│   ├── requirements.txt # Python依赖
│   └── run.py          # 启动脚本
│
├── frontend/            # 前端（React + TypeScript）
│   ├── src/            # 源代码
│   ├── package.json    # Node.js依赖
│   └── vite.config.ts  # Vite配置
│
├── 运行指南.md          # 详细运行文档
├── 快速开始.md          # 快速启动指南
├── start-backend.bat    # Windows后端启动脚本
├── start-backend.sh     # Linux/Mac后端启动脚本
├── start-frontend.bat   # Windows前端启动脚本
└── start-frontend.sh    # Linux/Mac前端启动脚本
```

## 🚀 快速开始

### 方式1：使用启动脚本（推荐）

**Windows:**
1. 双击 `start-backend.bat` 启动后端
2. 双击 `start-frontend.bat` 启动前端（新窗口）

**Linux/Mac:**
```bash
chmod +x start-backend.sh start-frontend.sh
./start-backend.sh    # 终端1
./start-frontend.sh    # 终端2
```

### 方式2：手动启动

**后端：**
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
# 或 source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
python run.py
```

**前端：**
```bash
cd frontend
npm install
npm run dev
```

## 📖 详细文档

- **快速开始**：查看 `快速开始.md`
- **完整指南**：查看 `运行指南.md`
- **后端文档**：查看 `backend/README.md`
- **前端文档**：查看 `frontend/README.md`

## 🔑 测试账号

- **管理员**：`admin@example.com` / `admin123`
- **普通用户**：`user@example.com` / `user123`

## 🌐 访问地址

- **前端**：http://localhost:3000
- **后端API**：http://localhost:8000
- **API文档**：http://localhost:8000/docs

## ⚙️ 环境要求

- Python 3.8+
- Node.js 18+
- npm 或 yarn

## 📝 主要功能

### 用户端
- 📄 上传技术文档（PDF/QA模板）
- ⏳ 实时查看审理进度
- 📊 查看结构化审理报告
- 📚 查看历史记录

### 管理员端
- 📚 知识库管理（上传PDF、构建索引）
- ⚙️ 规则管理（敏感词、正则表达式）

## 🛠️ 技术栈

**后端：**
- FastAPI
- FAISS（向量检索）
- Whoosh（BM25检索）
- 本地文件存储（无数据库）

**前端：**
- React + TypeScript
- Vite
- TailwindCSS + shadcn/ui
- Zustand + React Query

## 📞 获取帮助

遇到问题？查看 `运行指南.md` 中的"常见问题"部分。

---

**祝您使用愉快！** 🎉

