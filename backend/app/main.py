"""
FastAPI主应用
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, admin, user
from app.config import settings
from app.storage_utils import init_default_users

app = FastAPI(
    title="AI Document Review Platform",
    description="AI文档审理系统 - 基于RAG和多Agent的文档风险分析平台",
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(user.router)


@app.on_event("startup")
async def startup_event():
    """应用启动时初始化"""
    # 初始化默认用户
    init_default_users()
    print("Application started")
    print(f"Storage directory: {settings.STORAGE_DIR}")


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "AI Document Review Platform API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

