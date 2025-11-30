"""
检索模块：两阶段检索（BM25 + FAISS） + Rerank
实现RRF融合和LLM rerank
"""
import numpy as np
from typing import List, Dict, Any, Tuple
from pathlib import Path
import faiss
from whoosh.index import create_index, open_dir, exists_in
from whoosh.fields import Schema, TEXT, ID
from whoosh.qparser import QueryParser
from app.config import settings
from app.storage_utils import load_kb_chunks
from app.embedding import get_embedding_model


class BM25Retriever:
    """BM25检索器（使用Whoosh）"""
    
    def __init__(self, index_dir: Path = None):
        self.index_dir = index_dir or settings.BM25_INDEX_DIR
        self.schema = Schema(
            chunk_id=ID(stored=True),
            text=TEXT(stored=True),
            pdf_id=ID(stored=True),
            pdf_name=TEXT(stored=True)
        )
        self.index = None
        self._ensure_index()
    
    def _ensure_index(self):
        """确保索引存在"""
        if not exists_in(self.index_dir):
            self.index = create_index(self.index_dir, self.schema)
        else:
            self.index = open_dir(self.index_dir)
    
    def build_index(self, chunks: List[Dict[str, Any]]):
        """
        构建BM25索引
        
        Args:
            chunks: 知识库chunks列表
        """
        writer = self.index.writer()
        for chunk in chunks:
            chunk_id = chunk.get("chunk_id", "")
            text = chunk.get("text", "")
            pdf_id = chunk.get("pdf_id", "")
            pdf_name = chunk.get("pdf_name", "")
            
            writer.add_document(
                chunk_id=chunk_id,
                text=text,
                pdf_id=pdf_id,
                pdf_name=pdf_name
            )
        writer.commit()
    
    def search(self, query: str, top_k: int = None) -> List[Dict[str, Any]]:
        """
        BM25检索
        
        Args:
            query: 查询文本
            top_k: 返回top k结果
        
        Returns:
            List[Dict]: 检索结果，包含chunk_id、text、score等
        """
        top_k = top_k or settings.BM25_TOP_K
        searcher = self.index.searcher()
        query_parser = QueryParser("text", self.index.schema)
        parsed_query = query_parser.parse(query)
        
        results = searcher.search(parsed_query, limit=top_k)
        
        ret = []
        for hit in results:
            ret.append({
                "chunk_id": hit["chunk_id"],
                "text": hit["text"],
                "pdf_id": hit["pdf_id"],
                "pdf_name": hit["pdf_name"],
                "score": hit.score,
                "rank": hit.rank
            })
        
        searcher.close()
        return ret


class FAISSRetriever:
    """FAISS向量检索器"""
    
    def __init__(self, index_file: Path = None):
        self.index_file = index_file or settings.FAISS_INDEX_FILE
        self.index = None
        self.chunk_ids = []  # 索引位置对应的chunk_id
        self.dimension = settings.EMBEDDING_DIM
    
    def build_index(self, chunks: List[Dict[str, Any]], embeddings: np.ndarray):
        """
        构建FAISS索引
        
        Args:
            chunks: 知识库chunks列表
            embeddings: 对应的向量矩阵 (n, dim)
        """
        n = len(chunks)
        if n == 0:
            return
        
        # 创建FAISS索引（L2距离）
        self.index = faiss.IndexFlatL2(self.dimension)
        
        # 归一化向量（用于余弦相似度）
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        normalized_embeddings = embeddings / (norms + 1e-8)
        
        # 添加向量到索引
        self.index.add(normalized_embeddings.astype(np.float32))
        
        # 保存chunk_id映射
        self.chunk_ids = [chunk.get("chunk_id", "") for chunk in chunks]
        
        # 保存索引到文件
        faiss.write_index(self.index, str(self.index_file))
        
        # 保存chunk_id映射
        import json
        mapping_file = self.index_file.parent / "faiss_chunk_ids.json"
        with open(mapping_file, "w", encoding="utf-8") as f:
            json.dump(self.chunk_ids, f, ensure_ascii=False)
    
    def load_index(self):
        """加载FAISS索引"""
        if not self.index_file.exists():
            return False
        
        self.index = faiss.read_index(str(self.index_file))
        
        # 加载chunk_id映射
        mapping_file = self.index_file.parent / "faiss_chunk_ids.json"
        if mapping_file.exists():
            import json
            with open(mapping_file, "r", encoding="utf-8") as f:
                self.chunk_ids = json.load(f)
        return True
    
    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = None,
        chunks: List[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        FAISS向量检索
        
        Args:
            query_embedding: 查询向量 (dim,)
            top_k: 返回top k结果
            chunks: 可选的chunks列表（用于获取完整信息）
        
        Returns:
            List[Dict]: 检索结果
        """
        if self.index is None:
            if not self.load_index():
                return []
        
        top_k = top_k or settings.FAISS_TOP_K
        
        # 归一化查询向量
        norm = np.linalg.norm(query_embedding)
        if norm > 0:
            query_embedding = query_embedding / norm
        
        query_embedding = query_embedding.reshape(1, -1).astype(np.float32)
        
        # 搜索
        distances, indices = self.index.search(query_embedding, top_k)
        
        ret = []
        for i, (dist, idx) in enumerate(zip(distances[0], indices[0])):
            if idx < 0 or idx >= len(self.chunk_ids):
                continue
            
            chunk_id = self.chunk_ids[idx]
            similarity = 1.0 / (1.0 + dist)  # 将L2距离转换为相似度
            
            # 如果提供了chunks，获取完整信息
            chunk_info = {}
            if chunks:
                for chunk in chunks:
                    if chunk.get("chunk_id") == chunk_id:
                        chunk_info = chunk
                        break
            
            ret.append({
                "chunk_id": chunk_id,
                "text": chunk_info.get("text", ""),
                "pdf_id": chunk_info.get("pdf_id", ""),
                "pdf_name": chunk_info.get("pdf_name", ""),
                "score": float(similarity),
                "rank": i
            })
        
        return ret


class HybridRetriever:
    """混合检索器：BM25 + FAISS + RRF融合"""
    
    def __init__(self):
        self.bm25 = BM25Retriever()
        self.faiss = FAISSRetriever()
        self.embedding_model = get_embedding_model()
    
    def search(
        self,
        query: str,
        top_k: int = None
    ) -> List[Dict[str, Any]]:
        """
        混合检索：BM25 + FAISS + RRF
        
        Args:
            query: 查询文本
            top_k: 返回top k结果
        
        Returns:
            List[Dict]: 融合后的检索结果
        """
        top_k = top_k or settings.RERANK_TOP_K
        
        # Stage 1: BM25检索
        bm25_results = self.bm25.search(query, top_k=settings.BM25_TOP_K)
        
        # Stage 2: FAISS向量检索
        query_embedding = self.embedding_model.encode_single(query)
        chunks = load_kb_chunks()
        faiss_results = self.faiss.search(query_embedding, top_k=settings.FAISS_TOP_K, chunks=chunks)
        
        # RRF融合（Reciprocal Rank Fusion）
        fused_results = self._rrf_fusion(bm25_results, faiss_results, k=60)
        
        # 返回top_k
        return fused_results[:top_k]
    
    def _rrf_fusion(
        self,
        results1: List[Dict[str, Any]],
        results2: List[Dict[str, Any]],
        k: int = 60
    ) -> List[Dict[str, Any]]:
        """
        Reciprocal Rank Fusion
        
        Args:
            results1: 第一组检索结果
            results2: 第二组检索结果
            k: RRF参数（通常60）
        
        Returns:
            融合后的排序结果
        """
        scores = {}
        
        # 处理第一组结果
        for rank, result in enumerate(results1, start=1):
            chunk_id = result.get("chunk_id")
            if chunk_id:
                scores[chunk_id] = scores.get(chunk_id, {})
                scores[chunk_id]["rrf_score"] = scores[chunk_id].get("rrf_score", 0) + 1.0 / (k + rank)
                scores[chunk_id]["data"] = result
        
        # 处理第二组结果
        for rank, result in enumerate(results2, start=1):
            chunk_id = result.get("chunk_id")
            if chunk_id:
                scores[chunk_id] = scores.get(chunk_id, {})
                scores[chunk_id]["rrf_score"] = scores[chunk_id].get("rrf_score", 0) + 1.0 / (k + rank)
                if "data" not in scores[chunk_id]:
                    scores[chunk_id]["data"] = result
        
        # 按RRF分数排序
        sorted_results = sorted(
            scores.values(),
            key=lambda x: x["rrf_score"],
            reverse=True
        )
        
        return [item["data"] for item in sorted_results]


class Reranker:
    """
    Rerank模块：使用LLM对候选evidence打分
    预留：可替换为CrossEncoder模型
    """
    
    def __init__(self, llm_model=None):
        """
        Args:
            llm_model: LLM模型实例（用于rerank）
        """
        self.llm_model = llm_model
    
    def rerank(
        self,
        query: str,
        candidates: List[Dict[str, Any]],
        top_k: int = None
    ) -> List[Dict[str, Any]]:
        """
        对候选结果进行rerank
        
        Args:
            query: 查询文本
            candidates: 候选结果列表
            top_k: 返回top k结果
        
        Returns:
            rerank后的结果列表
        """
        top_k = top_k or settings.RERANK_TOP_K
        
        if not candidates:
            return []
        
        # TODO: 使用LLM或CrossEncoder进行rerank
        # 当前简单实现：保持原顺序（后续替换为真实rerank）
        
        # Dummy实现：基于文本长度和已有score的简单调整
        for candidate in candidates:
            text = candidate.get("text", "")
            base_score = candidate.get("score", 0.5)
            # 简单启发式：文本长度适中的优先
            length_bonus = 1.0 if 50 <= len(text) <= 500 else 0.9
            candidate["rerank_score"] = base_score * length_bonus
        
        # 按rerank_score排序
        sorted_candidates = sorted(
            candidates,
            key=lambda x: x.get("rerank_score", 0),
            reverse=True
        )
        
        return sorted_candidates[:top_k]


# 全局检索器实例
_hybrid_retriever = None


def get_retriever() -> HybridRetriever:
    """获取全局检索器实例"""
    global _hybrid_retriever
    if _hybrid_retriever is None:
        _hybrid_retriever = HybridRetriever()
    return _hybrid_retriever

