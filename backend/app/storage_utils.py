"""
本地文件存储工具：所有数据读写操作
不使用数据库，全部通过JSON/JSONL文件存储
"""
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import hashlib
import aiofiles
from app.config import settings


# ==================== 用户管理 ====================

def init_default_users():
    """初始化默认用户（如果users.json不存在）"""
    if not settings.USERS_FILE.exists():
        # 生成真实的密码哈希
        from passlib.context import CryptContext
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        
        default_users = {
            "admin": {
                "email": "admin@example.com",
                "password_hash": pwd_context.hash("admin123"),
                "role": "admin",
                "created_at": datetime.now().isoformat()
            },
            "user1": {
                "email": "user@example.com",
                "password_hash": pwd_context.hash("user123"),
                "role": "user",
                "created_at": datetime.now().isoformat()
            }
        }
        save_users(default_users)
        return default_users
    return load_users()


def load_users() -> Dict[str, Dict[str, Any]]:
    """加载用户数据"""
    if not settings.USERS_FILE.exists():
        return init_default_users()
    with open(settings.USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_users(users: Dict[str, Dict[str, Any]]):
    """保存用户数据"""
    with open(settings.USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2, ensure_ascii=False)


def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    """根据邮箱获取用户"""
    users = load_users()
    for user_id, user_data in users.items():
        if user_data.get("email") == email:
            return {"id": user_id, **user_data}
    return None


# ==================== 知识库管理 ====================

def load_kb_chunks() -> List[Dict[str, Any]]:
    """加载知识库chunks"""
    if not settings.KB_CHUNKS_FILE.exists():
        return []
    chunks = []
    with open(settings.KB_CHUNKS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                chunks.append(json.loads(line))
    return chunks


def save_kb_chunks(chunks: List[Dict[str, Any]]):
    """保存知识库chunks（JSONL格式）"""
    with open(settings.KB_CHUNKS_FILE, "w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")


def append_kb_chunk(chunk: Dict[str, Any]):
    """追加一个chunk到知识库"""
    with open(settings.KB_CHUNKS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(chunk, ensure_ascii=False) + "\n")


def get_kb_pdf_list() -> List[Dict[str, Any]]:
    """获取知识库PDF列表（统计每个PDF的chunk数）"""
    chunks = load_kb_chunks()
    pdf_stats = {}
    for chunk in chunks:
        pdf_id = chunk.get("pdf_id")
        if pdf_id:
            if pdf_id not in pdf_stats:
                pdf_stats[pdf_id] = {
                    "pdf_id": pdf_id,
                    "pdf_name": chunk.get("pdf_name", ""),
                    "chunk_count": 0,
                    "uploaded_at": chunk.get("uploaded_at", "")
                }
            pdf_stats[pdf_id]["chunk_count"] += 1
    return list(pdf_stats.values())


# ==================== 用户文档管理 ====================

def load_user_docs() -> List[Dict[str, Any]]:
    """加载用户文档列表"""
    if not settings.DOCS_FILE.exists():
        return []
    docs = []
    with open(settings.DOCS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                docs.append(json.loads(line))
    return docs


def save_user_docs(docs: List[Dict[str, Any]]):
    """保存用户文档列表"""
    with open(settings.DOCS_FILE, "w", encoding="utf-8") as f:
        for doc in docs:
            f.write(json.dumps(doc, ensure_ascii=False) + "\n")


def append_user_doc(doc: Dict[str, Any]):
    """追加一个用户文档"""
    with open(settings.DOCS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(doc, ensure_ascii=False) + "\n")


def get_user_doc(doc_id: str) -> Optional[Dict[str, Any]]:
    """根据doc_id获取用户文档"""
    docs = load_user_docs()
    for doc in docs:
        if doc.get("doc_id") == doc_id:
            return doc
    return None


def update_user_doc(doc_id: str, updates: Dict[str, Any]):
    """更新用户文档"""
    docs = load_user_docs()
    for i, doc in enumerate(docs):
        if doc.get("doc_id") == doc_id:
            docs[i].update(updates)
            save_user_docs(docs)
            return
    raise ValueError(f"Document {doc_id} not found")


# ==================== 审理任务管理 ====================

def load_tasks() -> List[Dict[str, Any]]:
    """加载审理任务列表"""
    if not settings.TASKS_FILE.exists():
        return []
    tasks = []
    with open(settings.TASKS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                tasks.append(json.loads(line))
    return tasks


def save_tasks(tasks: List[Dict[str, Any]]):
    """保存审理任务列表"""
    with open(settings.TASKS_FILE, "w", encoding="utf-8") as f:
        for task in tasks:
            f.write(json.dumps(task, ensure_ascii=False) + "\n")


def append_task(task: Dict[str, Any]):
    """追加一个审理任务"""
    with open(settings.TASKS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(task, ensure_ascii=False) + "\n")


def get_task(task_id: str) -> Optional[Dict[str, Any]]:
    """根据task_id获取任务"""
    tasks = load_tasks()
    for task in tasks:
        if task.get("task_id") == task_id:
            return task
    return None


def update_task(task_id: str, updates: Dict[str, Any]):
    """更新任务状态"""
    tasks = load_tasks()
    for i, task in enumerate(tasks):
        if task.get("task_id") == task_id:
            tasks[i].update(updates)
            save_tasks(tasks)
            return
    raise ValueError(f"Task {task_id} not found")


# ==================== 审理报告管理 ====================

def load_reports() -> List[Dict[str, Any]]:
    """加载审理报告列表"""
    if not settings.REPORTS_FILE.exists():
        return []
    reports = []
    with open(settings.REPORTS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                reports.append(json.loads(line))
    return reports


def save_reports(reports: List[Dict[str, Any]]):
    """保存审理报告列表"""
    with open(settings.REPORTS_FILE, "w", encoding="utf-8") as f:
        for report in reports:
            f.write(json.dumps(report, ensure_ascii=False) + "\n")


def append_report(report: Dict[str, Any]):
    """追加一个审理报告"""
    with open(settings.REPORTS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(report, ensure_ascii=False) + "\n")


def get_report_by_doc_id(doc_id: str) -> Optional[Dict[str, Any]]:
    """根据doc_id获取审理报告"""
    reports = load_reports()
    for report in reports:
        if report.get("doc_id") == doc_id:
            return report
    return None


# ==================== 规则管理 ====================

def load_rules() -> Dict[str, Any]:
    """加载规则配置"""
    if not settings.RULES_FILE.exists():
        default_rules = {
            "sensitive_keywords": [
                {"pattern": "密码", "severity": "high"},
                {"pattern": "密钥", "severity": "high"},
                {"pattern": "token", "severity": "medium"},
            ],
            "regex_patterns": [
                {"pattern": r"\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}", "description": "信用卡号", "severity": "high"},
            ],
            "domain_rules": {
                "医疗": ["患者隐私", "HIPAA"],
                "金融": ["PCI-DSS", "SOX"],
            }
        }
        save_rules(default_rules)
        return default_rules
    with open(settings.RULES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_rules(rules: Dict[str, Any]):
    """保存规则配置"""
    with open(settings.RULES_FILE, "w", encoding="utf-8") as f:
        json.dump(rules, f, indent=2, ensure_ascii=False)


# ==================== 工具函数 ====================

def generate_id(prefix: str = "") -> str:
    """生成唯一ID"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")
    random_part = hashlib.md5(f"{timestamp}{prefix}".encode()).hexdigest()[:8]
    return f"{prefix}_{timestamp}_{random_part}" if prefix else f"{timestamp}_{random_part}"


async def save_uploaded_file(file_content: bytes, file_path: Path) -> Path:
    """异步保存上传的文件"""
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(file_content)
    return file_path

