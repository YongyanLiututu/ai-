"""
文档解析模块：PDF解析、QA模板解析、语义切段
预留hook：可切换为更强的Layout模型（如Qwen-VL、LayoutLMv3）
"""
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
import pdfplumber
import fitz  # PyMuPDF
from app.config import settings


class DocumentParser:
    """文档解析器"""
    
    def __init__(self, use_pymupdf: bool = False):
        """
        Args:
            use_pymupdf: True使用PyMuPDF，False使用pdfplumber
        """
        self.use_pymupdf = use_pymupdf
    
    def parse_pdf(self, pdf_path: Path) -> Dict[str, Any]:
        """
        解析PDF文件，提取文本和元数据
        
        Returns:
            {
                "text": str,  # 完整文本
                "pages": List[Dict],  # 每页文本和元数据
                "metadata": Dict  # PDF元数据
            }
        """
        if self.use_pymupdf:
            return self._parse_pymupdf(pdf_path)
        else:
            return self._parse_pdfplumber(pdf_path)
    
    def _parse_pdfplumber(self, pdf_path: Path) -> Dict[str, Any]:
        """使用pdfplumber解析"""
        text_parts = []
        pages = []
        
        with pdfplumber.open(pdf_path) as pdf:
            metadata = pdf.metadata or {}
            for i, page in enumerate(pdf.pages):
                page_text = page.extract_text() or ""
                text_parts.append(page_text)
                pages.append({
                    "page_num": i + 1,
                    "text": page_text,
                    "bbox": page.bbox if hasattr(page, 'bbox') else None
                })
        
        return {
            "text": "\n\n".join(text_parts),
            "pages": pages,
            "metadata": metadata
        }
    
    def _parse_pymupdf(self, pdf_path: Path) -> Dict[str, Any]:
        """使用PyMuPDF解析（更好的布局保持）"""
        doc = fitz.open(pdf_path)
        text_parts = []
        pages = []
        
        for i, page in enumerate(doc):
            page_text = page.get_text()
            text_parts.append(page_text)
            pages.append({
                "page_num": i + 1,
                "text": page_text,
                "bbox": None  # PyMuPDF可以获取更详细的布局信息
            })
        
        metadata = doc.metadata
        
        doc.close()
        
        return {
            "text": "\n\n".join(text_parts),
            "pages": pages,
            "metadata": metadata
        }
    
    def parse_qa_template(self, qa_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        解析QA模板（JSON格式）
        
        Args:
            qa_data: {
                "questions": [
                    {"q": "问题1", "a": "回答1"},
                    ...
                ]
            }
        
        Returns:
            {
                "text": str,  # 组合后的文本
                "qa_pairs": List[Dict]  # 原始QA对
            }
        """
        qa_pairs = qa_data.get("questions", [])
        text_parts = []
        
        for qa in qa_pairs:
            q = qa.get("q", "")
            a = qa.get("a", "")
            combined = f"问题：{q}\n回答：{a}"
            text_parts.append(combined)
        
        return {
            "text": "\n\n".join(text_parts),
            "qa_pairs": qa_pairs
        }
    
    def chunk_text(
        self,
        text: str,
        chunk_size: int = 500,
        chunk_overlap: int = 100,
        method: str = "semantic"
    ) -> List[Dict[str, Any]]:
        """
        将文本切分为chunks
        
        Args:
            text: 原始文本
            chunk_size: chunk大小（字符数或token数）
            chunk_overlap: 重叠大小
            method: "semantic"（语义切分，按段落/句子）或 "fixed"（固定长度）
        
        Returns:
            List[Dict]: 每个chunk包含text和元数据
        """
        if method == "fixed":
            return self._chunk_fixed(text, chunk_size, chunk_overlap)
        else:
            return self._chunk_semantic(text, chunk_size, chunk_overlap)
    
    def _chunk_fixed(
        self,
        text: str,
        chunk_size: int,
        chunk_overlap: int
    ) -> List[Dict[str, Any]]:
        """固定长度切分"""
        chunks = []
        start = 0
        text_len = len(text)
        
        while start < text_len:
            end = min(start + chunk_size, text_len)
            chunk_text = text[start:end]
            
            chunks.append({
                "text": chunk_text,
                "start": start,
                "end": end,
                "chunk_index": len(chunks)
            })
            
            start = end - chunk_overlap
            if start >= text_len:
                break
        
        return chunks
    
    def _chunk_semantic(
        self,
        text: str,
        chunk_size: int,
        chunk_overlap: int
    ) -> List[Dict[str, Any]]:
        """
        语义切分：优先按段落，其次按句子
        预留：可接入更强的语义切分模型
        """
        # 按双换行符分割段落
        paragraphs = text.split("\n\n")
        chunks = []
        current_chunk = ""
        current_start = 0
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            # 如果当前chunk加上新段落不超过限制，则合并
            if len(current_chunk) + len(para) + 2 <= chunk_size:
                if current_chunk:
                    current_chunk += "\n\n" + para
                else:
                    current_chunk = para
            else:
                # 保存当前chunk
                if current_chunk:
                    chunks.append({
                        "text": current_chunk,
                        "start": current_start,
                        "end": current_start + len(current_chunk),
                        "chunk_index": len(chunks)
                    })
                
                # 如果单个段落就超过限制，则按句子切分
                if len(para) > chunk_size:
                    sentences = self._split_sentences(para)
                    temp_chunk = ""
                    temp_start = current_start + len(current_chunk) if current_chunk else current_start
                    
                    for sent in sentences:
                        if len(temp_chunk) + len(sent) + 1 <= chunk_size:
                            temp_chunk += (sent + " " if temp_chunk else sent)
                        else:
                            if temp_chunk:
                                chunks.append({
                                    "text": temp_chunk.strip(),
                                    "start": temp_start,
                                    "end": temp_start + len(temp_chunk),
                                    "chunk_index": len(chunks)
                                })
                            temp_chunk = sent
                            temp_start = temp_start + len(temp_chunk) if temp_chunk else temp_start
                    
                    current_chunk = temp_chunk
                    current_start = temp_start
                else:
                    current_chunk = para
                    current_start = chunks[-1]["end"] if chunks else 0
        
        # 保存最后一个chunk
        if current_chunk:
            chunks.append({
                "text": current_chunk,
                "start": current_start,
                "end": current_start + len(current_chunk),
                "chunk_index": len(chunks)
            })
        
        return chunks
    
    def _split_sentences(self, text: str) -> List[str]:
        """简单句子分割（可替换为更智能的NLP工具）"""
        import re
        # 简单按句号、问号、感叹号分割
        sentences = re.split(r'[。！？.!?]\s*', text)
        return [s.strip() for s in sentences if s.strip()]


# ==================== Hook接口：未来可接入Layout模型 ====================

class AdvancedLayoutParser:
    """
    预留：高级布局解析器
    可接入Qwen-VL、LayoutLMv3等模型进行复杂排版解析
    """
    
    def parse_with_layout(self, pdf_path: Path) -> Dict[str, Any]:
        """
        使用Layout模型解析PDF（保留表格、图片、多栏布局等）
        当前为占位实现
        """
        # TODO: 接入Layout模型
        # 示例：使用Qwen-VL或LayoutLMv3
        raise NotImplementedError("Layout parsing not implemented yet")


# 全局解析器实例
default_parser = DocumentParser(use_pymupdf=False)

