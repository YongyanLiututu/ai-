"""
向量表示模块：使用HuggingFace本地embedding模型
预留接口：支持未来换成领域专用encoder（例如法规类模型）
"""
import numpy as np
from typing import List, Union
from pathlib import Path
import json
from app.config import settings


class EmbeddingModel:
    """Embedding模型封装"""
    
    def __init__(self, model_name: str = None):
        """
        Args:
            model_name: HuggingFace模型名称，默认使用配置中的模型
        """
        self.model_name = model_name or settings.EMBEDDING_MODEL
        self.model = None
        self.tokenizer = None
        self.dimension = settings.EMBEDDING_DIM
        self._load_model()
    
    def _load_model(self):
        """
        加载embedding模型
        当前使用dummy实现，后续替换为真实模型
        """
        # TODO: 替换为真实模型加载
        # from sentence_transformers import SentenceTransformer
        # self.model = SentenceTransformer(self.model_name)
        # self.dimension = self.model.get_sentence_embedding_dimension()
        
        # Dummy实现：返回随机向量（用于测试）
        print(f"[Dummy] Loading embedding model: {self.model_name}")
        print(f"[Dummy] Dimension: {self.dimension}")
        self.model = None
    
    def encode(
        self,
        texts: Union[str, List[str]],
        batch_size: int = 32,
        normalize: bool = True
    ) -> np.ndarray:
        """
        将文本编码为向量
        
        Args:
            texts: 单个文本或文本列表
            batch_size: 批处理大小
            normalize: 是否归一化向量
        
        Returns:
            np.ndarray: 形状为 (n, dim) 的向量矩阵
        """
        if isinstance(texts, str):
            texts = [texts]
        
        # TODO: 替换为真实模型推理
        # if self.model is None:
        #     self._load_model()
        # embeddings = self.model.encode(
        #     texts,
        #     batch_size=batch_size,
        #     normalize_embeddings=normalize,
        #     show_progress_bar=False
        # )
        # return np.array(embeddings)
        
        # Dummy实现：返回随机向量
        n = len(texts)
        embeddings = np.random.randn(n, self.dimension).astype(np.float32)
        if normalize:
            norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
            embeddings = embeddings / (norms + 1e-8)
        return embeddings
    
    def encode_single(self, text: str) -> np.ndarray:
        """编码单个文本"""
        return self.encode(text)[0]


# ==================== 领域专用Encoder接口 ====================

class DomainSpecificEncoder(EmbeddingModel):
    """
    预留：领域专用encoder
    例如：法规类模型、医疗类模型等
    """
    
    def __init__(self, domain: str = "legal", model_name: str = None):
        """
        Args:
            domain: 领域类型（legal/medical/financial等）
            model_name: 领域专用模型名称
        """
        if model_name is None:
            # 根据领域选择模型
            domain_models = {
                "legal": "law-bert-base",
                "medical": "biobert-base",
                "financial": "finbert-base"
            }
            model_name = domain_models.get(domain, settings.EMBEDDING_MODEL)
        
        super().__init__(model_name)
        self.domain = domain
    
    def _load_model(self):
        """加载领域专用模型"""
        # TODO: 实现领域模型加载
        super()._load_model()


# 全局embedding模型实例
_embedding_model = None


def get_embedding_model() -> EmbeddingModel:
    """获取全局embedding模型实例（单例）"""
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = EmbeddingModel()
    return _embedding_model


def encode_texts(texts: Union[str, List[str]]) -> np.ndarray:
    """便捷函数：编码文本"""
    model = get_embedding_model()
    return model.encode(texts)

