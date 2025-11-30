# 快速启动指南

## 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

## 2. 启动服务

```bash
# 方式1：使用run.py
python run.py

# 方式2：使用uvicorn命令
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 3. 访问API

- API文档（Swagger）: http://localhost:8000/docs
- API文档（ReDoc）: http://localhost:8000/redoc
- 健康检查: http://localhost:8000/health

## 4. 测试登录

使用默认账号登录：

```bash
# 管理员
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@example.com&password=admin123"

# 普通用户
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=user123"
```

## 5. 基本使用流程

### 管理员操作

1. **上传知识库PDF**
   ```bash
   curl -X POST "http://localhost:8000/admin/kb/upload" \
     -H "Authorization: Bearer YOUR_TOKEN" \
     -F "file=@your_policy.pdf"
   ```

2. **构建知识库**
   ```bash
   curl -X POST "http://localhost:8000/admin/kb/build" \
     -H "Authorization: Bearer YOUR_TOKEN"
   ```

3. **查看知识库列表**
   ```bash
   curl -X GET "http://localhost:8000/admin/kb/list" \
     -H "Authorization: Bearer YOUR_TOKEN"
   ```

### 用户操作

1. **上传文档**
   ```bash
   curl -X POST "http://localhost:8000/user/docs/upload" \
     -H "Authorization: Bearer YOUR_TOKEN" \
     -F "file=@your_document.pdf"
   ```

2. **开始审理**
   ```bash
   curl -X POST "http://localhost:8000/user/docs/{doc_id}/review" \
     -H "Authorization: Bearer YOUR_TOKEN"
   ```

3. **查看进度（SSE）**
   ```bash
   curl -N "http://localhost:8000/user/tasks/{task_id}/stream" \
     -H "Authorization: Bearer YOUR_TOKEN"
   ```

4. **获取报告**
   ```bash
   curl -X GET "http://localhost:8000/user/docs/{doc_id}/report" \
     -H "Authorization: Bearer YOUR_TOKEN"
   ```

## 注意事项

1. **模型替换**: 当前使用dummy实现，需要替换为真实模型：
   - `app/embedding.py`: 替换EmbeddingModel._load_model()
   - `app/agents.py`: 替换LLMModel.generate()

2. **密码安全**: 默认密码仅用于开发测试，生产环境请修改

3. **存储目录**: 所有数据存储在 `storage/` 目录，首次运行会自动创建

4. **端口配置**: 默认端口8000，可在 `run.py` 中修改

