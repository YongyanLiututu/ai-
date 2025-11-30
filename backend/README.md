# AI Document Review Platform - Backend

AI文档审理系统后端，基于FastAPI + RAG + 多Agent架构。

## 特性

- ✅ 无数据库设计：所有数据存储在本地文件（JSON/JSONL）
- ✅ RAG检索：BM25 + FAISS两阶段检索 + Rerank
- ✅ 多Agent协作：敏感词、技术风险、政策对齐、领域规则、批判性检查
- ✅ 决策融合：加权融合多个决策源
- ✅ SSE实时进度推送
- ✅ 本地模型支持：HuggingFace模型本地推理

## 项目结构

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI主应用
│   ├── config.py            # 配置管理
│   ├── storage_utils.py     # 文件存储工具
│   ├── parsing.py           # 文档解析模块
│   ├── embedding.py         # 向量表示模块
│   ├── retrieval.py         # 检索模块
│   ├── rules.py             # 规则匹配模块
│   ├── agents.py            # 多Agent模块
│   ├── fusion.py            # 决策融合模块
│   ├── pipeline.py          # 审理Pipeline
│   └── routers/
│       ├── __init__.py
│       ├── auth.py          # 认证路由
│       ├── admin.py         # 管理员路由
│       └── user.py          # 用户路由
├── storage/                 # 数据存储目录（自动创建）
│   ├── kb/                  # 知识库
│   ├── user_docs/           # 用户文档
│   └── reviews/             # 审理报告
├── requirements.txt
└── README.md
```

## 安装与运行

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 配置环境变量（可选）

```bash
cp .env.example .env
# 编辑 .env 文件
```

### 3. 运行服务

```bash
# 开发模式
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 或使用Python直接运行
python -m app.main
```

### 4. 访问API文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 默认账号

系统启动时会自动创建默认用户：

- **管理员**: `admin@example.com` / `admin123`
- **普通用户**: `user@example.com` / `user123`

> 注意：默认密码哈希是占位符，实际使用时需要重新生成。

## API端点

### 认证
- `POST /auth/login` - 用户登录
- `GET /auth/me` - 获取当前用户信息

### 管理员
- `POST /admin/kb/upload` - 上传知识库PDF
- `POST /admin/kb/build` - 构建知识库索引
- `GET /admin/kb/list` - 获取知识库列表
- `GET /admin/rules` - 获取规则配置
- `POST /admin/rules` - 更新规则配置

### 用户
- `POST /user/docs/upload` - 上传文档（PDF或QA）
- `POST /user/docs/{doc_id}/review` - 开始审理
- `GET /user/tasks/{task_id}/stream` - SSE流式获取进度
- `GET /user/docs/{doc_id}/report` - 获取审理报告
- `GET /user/docs` - 获取文档列表
- `GET /user/history` - 获取历史记录

## 数据存储

所有数据存储在 `storage/` 目录：

- `storage/users.json` - 用户信息
- `storage/kb/kb_chunks.jsonl` - 知识库chunks
- `storage/kb/faiss.index` - FAISS向量索引
- `storage/kb/bm25_index/` - BM25索引目录
- `storage/user_docs/docs.jsonl` - 用户文档元数据
- `storage/reviews/tasks.jsonl` - 审理任务状态
- `storage/reviews/reports.jsonl` - 审理报告
- `storage/rules.json` - 规则配置

## 模型配置

当前使用dummy实现，后续需要替换为真实模型：

### Embedding模型
在 `app/embedding.py` 中替换 `EmbeddingModel._load_model()` 方法：

```python
from sentence_transformers import SentenceTransformer
self.model = SentenceTransformer(self.model_name)
```

### LLM模型
在 `app/agents.py` 中替换 `LLMModel.generate()` 方法：

```python
from transformers import pipeline
self.model = pipeline("text-generation", model=self.model_name)
```

## 开发说明

### 模块说明

1. **parsing.py**: 文档解析，支持PDF和QA模板，预留Layout模型接口
2. **embedding.py**: 向量表示，预留领域专用encoder接口
3. **retrieval.py**: 两阶段检索（BM25 + FAISS）+ Rerank
4. **rules.py**: 规则匹配（关键词、正则、Pattern-LM）
5. **agents.py**: 多Agent协作，每个Agent独立分析
6. **fusion.py**: 决策融合，加权融合多个决策源
7. **pipeline.py**: 完整审理流程编排

### 调优点

- **文档解析准确度**: 可接入Qwen-VL、LayoutLMv3等Layout模型
- **向量表示质量**: 可替换为领域专用embedding模型
- **检索效果**: 调整BM25/FAISS权重、rerank策略
- **Agent Prompt**: 优化各Agent的提示词
- **融合权重**: 在 `config.py` 中调整 `FUSION_*_WEIGHT`

## 注意事项

1. 当前LLM和Embedding使用dummy实现，需要替换为真实模型
2. 默认密码哈希是占位符，生产环境需要重新生成
3. CORS配置允许所有来源，生产环境应限制具体域名
4. 文件存储无备份机制，建议定期备份 `storage/` 目录

## License

MIT

