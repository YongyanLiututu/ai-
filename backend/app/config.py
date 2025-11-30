"""
配置文件：存储路径、模型路径等常量
"""
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置"""
    
    # 基础路径
    BASE_DIR: Path = Path(__file__).parent.parent
    STORAGE_DIR: Path = BASE_DIR / "storage"
    
    # 存储子目录
    KB_DIR: Path = STORAGE_DIR / "kb"
    KB_PDFS_DIR: Path = KB_DIR / "pdfs"
    USER_DOCS_DIR: Path = STORAGE_DIR / "user_docs"
    USER_PDFS_DIR: Path = USER_DOCS_DIR / "pdfs"
    REVIEWS_DIR: Path = STORAGE_DIR / "reviews"
    BM25_INDEX_DIR: Path = KB_DIR / "bm25_index"
    
    # 数据文件
    USERS_FILE: Path = STORAGE_DIR / "users.json"
    KB_CHUNKS_FILE: Path = KB_DIR / "kb_chunks.jsonl"
    DOCS_FILE: Path = USER_DOCS_DIR / "docs.jsonl"
    TASKS_FILE: Path = REVIEWS_DIR / "tasks.jsonl"
    REPORTS_FILE: Path = REVIEWS_DIR / "reports.jsonl"
    RULES_FILE: Path = STORAGE_DIR / "rules.json"
    
    # FAISS索引文件
    FAISS_INDEX_FILE: Path = KB_DIR / "faiss.index"
    
    # 模型配置（本地HuggingFace模型）
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    LLM_MODEL: str = "Qwen/Qwen-7B-Chat"  # 可根据实际情况调整
    EMBEDDING_DIM: int = 384  # all-MiniLM-L6-v2的维度
    
    # 检索配置
    BM25_TOP_K: int = 20
    FAISS_TOP_K: int = 20
    RERANK_TOP_K: int = 5
    
    # Agent配置
    ENABLE_CRITIC_AGENT: bool = True
    
    # 融合权重
    FUSION_RAG_WEIGHT: float = 0.4
    FUSION_AGENT_WEIGHT: float = 0.4
    FUSION_RULE_WEIGHT: float = 0.2
    
    # JWT配置
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24小时
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

# 确保所有目录存在
for dir_path in [
    settings.STORAGE_DIR,
    settings.KB_DIR,
    settings.KB_PDFS_DIR,
    settings.USER_DOCS_DIR,
    settings.USER_PDFS_DIR,
    settings.REVIEWS_DIR,
    settings.BM25_INDEX_DIR,
]:
    dir_path.mkdir(parents=True, exist_ok=True)

