"""
用户路由：文档上传、审理任务、报告查看
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from fastapi.responses import StreamingResponse
from typing import List, Optional
from pathlib import Path
from datetime import datetime
import json
import asyncio
from app.config import settings
from app.storage_utils import (
    append_user_doc, get_user_doc, load_user_docs,
    append_task, get_task, load_tasks,
    get_report_by_doc_id, load_reports,
    generate_id, save_uploaded_file
)
from app.routers.auth import get_current_user
from app.pipeline import run_review_async

router = APIRouter(prefix="/user", tags=["user"])


@router.post("/docs/upload")
async def upload_document(
    file: Optional[UploadFile] = File(None),
    qa_data: Optional[str] = None,  # JSON字符串格式的QA数据
    current_user: dict = Depends(get_current_user)
):
    """
    上传用户文档（PDF或QA模板）
    
    Args:
        file: PDF文件（如果上传PDF）
        qa_data: QA模板JSON字符串（如果上传QA）
    """
    user_id = current_user["id"]
    doc_id = generate_id("doc")
    
    if file:
        # 上传PDF
        if not file.filename.endswith(".pdf"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only PDF files are allowed"
            )
        
        file_path = settings.USER_PDFS_DIR / f"{doc_id}.pdf"
        content = await file.read()
        await save_uploaded_file(content, file_path)
        
        doc = {
            "doc_id": doc_id,
            "user_id": user_id,
            "doc_name": file.filename,
            "doc_type": "pdf",
            "file_path": str(file_path),
            "status": "uploaded",
            "uploaded_at": datetime.now().isoformat()
        }
    
    elif qa_data:
        # 上传QA模板
        try:
            qa_json = json.loads(qa_data)
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid QA JSON format"
            )
        
        doc = {
            "doc_id": doc_id,
            "user_id": user_id,
            "doc_name": qa_json.get("title", "QA Template"),
            "doc_type": "qa",
            "qa_data": qa_json,
            "status": "uploaded",
            "uploaded_at": datetime.now().isoformat()
        }
    
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either file or qa_data must be provided"
        )
    
    append_user_doc(doc)
    
    return {
        "doc_id": doc_id,
        "status": "uploaded",
        "message": "Document uploaded successfully"
    }


@router.post("/docs/{doc_id}/review")
async def start_review(
    doc_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    开始审理文档
    """
    # 检查文档是否存在
    doc = get_user_doc(doc_id)
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # 检查是否属于当前用户
    if doc.get("user_id") != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # 检查是否已经在审理中
    if doc.get("status") == "reviewing":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Document is already under review"
        )
    
    # 创建审理任务
    task_id = generate_id("task")
    task = {
        "task_id": task_id,
        "doc_id": doc_id,
        "user_id": current_user["id"],
        "status": "running",
        "stage": "parsing",
        "progress": 0,
        "message": "任务已创建",
        "created_at": datetime.now().isoformat()
    }
    append_task(task)
    
    # 更新文档状态
    from app.storage_utils import update_user_doc
    update_user_doc(doc_id, {"status": "reviewing"})
    
    # 启动后台审理任务
    run_review_async(doc_id, task_id)
    
    return {
        "task_id": task_id,
        "status": "started",
        "message": "Review task started"
    }


@router.get("/tasks/{task_id}/stream")
async def stream_task_progress(
    task_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    SSE流式推送任务进度
    """
    async def event_generator():
        last_stage = None
        last_progress = -1
        
        while True:
            task = get_task(task_id)
            if not task:
                yield f"data: {json.dumps({'error': 'Task not found'})}\n\n"
                break
            
            # 检查权限
            if task.get("user_id") != current_user["id"]:
                yield f"data: {json.dumps({'error': 'Access denied'})}\n\n"
                break
            
            stage = task.get("stage", "")
            progress = task.get("progress", 0)
            status = task.get("status", "")
            message = task.get("message", "")
            
            # 只在状态变化时推送
            if stage != last_stage or progress != last_progress:
                data = {
                    "task_id": task_id,
                    "stage": stage,
                    "progress": progress,
                    "status": status,
                    "message": message
                }
                yield f"data: {json.dumps(data)}\n\n"
                last_stage = stage
                last_progress = progress
            
            # 如果任务完成或失败，结束流
            if status in ["completed", "failed"]:
                break
            
            await asyncio.sleep(1)  # 每秒检查一次
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )


@router.get("/docs/{doc_id}/report")
async def get_report(
    doc_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    获取审理报告
    """
    # 检查文档
    doc = get_user_doc(doc_id)
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # 检查权限
    if doc.get("user_id") != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # 获取报告
    report = get_report_by_doc_id(doc_id)
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    return report


@router.get("/docs")
async def list_user_docs(
    current_user: dict = Depends(get_current_user)
):
    """
    获取用户文档列表
    """
    all_docs = load_user_docs()
    user_docs = [
        doc for doc in all_docs
        if doc.get("user_id") == current_user["id"]
    ]
    return {
        "docs": user_docs,
        "total": len(user_docs)
    }


@router.get("/history")
async def get_review_history(
    current_user: dict = Depends(get_current_user)
):
    """
    获取用户历史审理记录
    """
    all_reports = load_reports()
    user_reports = []
    
    for report in all_reports:
        doc_id = report.get("doc_id", "")
        doc = get_user_doc(doc_id)
        if doc and doc.get("user_id") == current_user["id"]:
            user_reports.append(report)
    
    return {
        "reports": user_reports,
        "total": len(user_reports)
    }

