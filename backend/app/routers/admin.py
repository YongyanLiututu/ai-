"""
管理员路由：知识库管理、规则管理
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from typing import List
from pathlib import Path
from datetime import datetime
import shutil
from app.config import settings
from app.storage_utils import (
    get_kb_pdf_list, load_kb_chunks, save_kb_chunks,
    generate_id, save_uploaded_file, load_rules, save_rules
)
from app.routers.auth import get_current_user
from app.parsing import DocumentParser
from app.embedding import get_embedding_model
from app.retrieval import BM25Retriever, FAISSRetriever

router = APIRouter(prefix="/admin", tags=["admin"])


def require_admin(current_user: dict = Depends(get_current_user)):
    """要求管理员权限"""
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


@router.post("/kb/upload")
async def upload_kb_pdf(
    file: UploadFile = File(...),
    admin: dict = Depends(require_admin)
):
    """
    上传知识库PDF
    """
    if not file.filename.endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are allowed"
        )
    
    # 生成文件ID和保存路径
    pdf_id = generate_id("kb_pdf")
    file_path = settings.KB_PDFS_DIR / f"{pdf_id}.pdf"
    
    # 保存文件
    content = await file.read()
    await save_uploaded_file(content, file_path)
    
    # 记录到元数据（暂不解析，等build时再解析）
    chunks = load_kb_chunks()
    # 这里只是占位，实际解析在build时进行
    # 可以添加一个元数据记录
    
    return {
        "pdf_id": pdf_id,
        "pdf_name": file.filename,
        "file_path": str(file_path),
        "uploaded_at": datetime.now().isoformat()
    }


@router.post("/kb/build")
async def build_knowledge_base(admin: dict = Depends(require_admin)):
    """
    构建知识库：解析所有PDF → 切段 → 向量化 → 构建索引
    """
    # 1. 获取所有PDF文件
    pdf_files = list(settings.KB_PDFS_DIR.glob("*.pdf"))
    if not pdf_files:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No PDF files found in knowledge base"
        )
    
    # 2. 解析所有PDF
    parser = DocumentParser()
    all_chunks = []
    
    for pdf_file in pdf_files:
        pdf_id = pdf_file.stem
        pdf_name = pdf_file.name
        
        # 解析PDF
        parsed = parser.parse_pdf(pdf_file)
        chunks = parser.chunk_text(parsed["text"], chunk_size=500, chunk_overlap=100)
        
        # 为每个chunk添加元数据
        for i, chunk in enumerate(chunks):
            chunk_id = f"{pdf_id}_chunk_{i}"
            chunk.update({
                "chunk_id": chunk_id,
                "pdf_id": pdf_id,
                "pdf_name": pdf_name,
                "uploaded_at": datetime.now().isoformat()
            })
            all_chunks.append(chunk)
    
    # 3. 保存chunks到JSONL
    save_kb_chunks(all_chunks)
    
    # 4. 生成embeddings
    embedding_model = get_embedding_model()
    chunk_texts = [chunk.get("text", "") for chunk in all_chunks]
    embeddings = embedding_model.encode(chunk_texts)
    
    # 5. 构建BM25索引
    bm25 = BM25Retriever()
    bm25.build_index(all_chunks)
    
    # 6. 构建FAISS索引
    faiss_retriever = FAISSRetriever()
    faiss_retriever.build_index(all_chunks, embeddings)
    
    return {
        "status": "success",
        "total_pdfs": len(pdf_files),
        "total_chunks": len(all_chunks),
        "built_at": datetime.now().isoformat()
    }


@router.get("/kb/list")
async def list_kb_pdfs(admin: dict = Depends(require_admin)):
    """
    获取知识库PDF列表
    """
    pdf_list = get_kb_pdf_list()
    return {
        "pdfs": pdf_list,
        "total": len(pdf_list)
    }


@router.get("/rules")
async def get_rules(admin: dict = Depends(require_admin)):
    """
    获取规则配置
    """
    rules = load_rules()
    return rules


@router.post("/rules")
async def update_rules(
    rules: dict,
    admin: dict = Depends(require_admin)
):
    """
    更新规则配置
    """
    save_rules(rules)
    return {"status": "success", "message": "Rules updated"}

