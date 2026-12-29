"""
文本Embedding服务 - 基于sentence-transformers的语义向量计算

提供文本向量化和余弦相似度计算功能，用于面试评分中的语义相关性检测。
"""
import logging
from typing import List, Optional
import numpy as np

logger = logging.getLogger(__name__)


class EmbeddingService:
    """
    Embedding服务单例类
    
    使用预训练的多语言模型将文本转换为向量，支持中文语义相似度计算。
    """
    
    _instance: Optional["EmbeddingService"] = None
    _model = None
    _model_name = "paraphrase-multilingual-MiniLM-L12-v2"
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._load_model()
        self._initialized = True
    
    def _load_model(self):
        """加载Embedding模型（懒加载）"""
        try:
            from sentence_transformers import SentenceTransformer
            
            logger.info(f"正在加载Embedding模型: {self._model_name}")
            
            # 设置环境变量使用国内镜像
            import os
            os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
            
            self._model = SentenceTransformer(self._model_name)
            logger.info("Embedding模型加载成功")
            
        except ImportError:
            logger.error(
                "未安装sentence-transformers库，请运行: pip install sentence-transformers torch numpy"
            )
            raise
        except Exception as e:
            logger.warning(f"加载Embedding模型失败: {e}，将使用降级方案（固定相似度0.5）")
            self._model = None  # 标记为不可用，后续使用降级方案
    
    def encode(self, texts: List[str], normalize: bool = True) -> np.ndarray:
        """
        将文本列表转换为向量
        
        Args:
            texts: 待编码的文本列表
            normalize: 是否对向量进行L2归一化（推荐True，便于计算余弦相似度）
            
        Returns:
            形状为 (len(texts), embedding_dim) 的numpy数组
        """
        if not texts:
            return np.array([])
        
        # 如果模型未加载或加载失败，返回随机向量作为降级方案
        if self._model is None:
            logger.warning("Embedding模型不可用，使用降级方案（返回零向量）")
            # 返回全零向量，维度384（paraphrase-multilingual-MiniLM-L12-v2的默认维度）
            return np.zeros((len(texts), 384))
        
        try:
            embeddings = self._model.encode(
                texts,
                convert_to_numpy=True,
                normalize_embeddings=normalize,
                show_progress_bar=False,
            )
            return embeddings
            
        except Exception as e:
            logger.error(f"文本向量化失败: {e}，使用降级方案")
            # 降级方案：返回零向量
            return np.zeros((len(texts), 384))
    
    def encode_single(self, text: str, normalize: bool = True) -> np.ndarray:
        """
        将单个文本转换为向量
        
        Args:
            text: 待编码的文本
            normalize: 是否归一化
            
        Returns:
            形状为 (embedding_dim,) 的一维数组
        """
        embeddings = self.encode([text], normalize=normalize)
        return embeddings[0]
    
    @staticmethod
    def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
        """
        计算两个向量之间的余弦相似度
        
        Args:
            vec1: 第一个向量
            vec2: 第二个向量
            
        Returns:
            相似度分数，范围 [-1, 1]，越接近1越相似
        """
        # 如果已经归一化，直接点积就是余弦相似度
        if np.linalg.norm(vec1) > 0 and np.linalg.norm(vec2) > 0:
            similarity = np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
            return float(similarity)
        return 0.0
    
    def compute_similarity_matrix(
        self, 
        texts_a: List[str], 
        texts_b: List[str]
    ) -> np.ndarray:
        """
        计算两组文本之间的相似度矩阵
        
        Args:
            texts_a: 第一组文本
            texts_b: 第二组文本
            
        Returns:
            形状为 (len(texts_a), len(texts_b)) 的相似度矩阵
        """
        emb_a = self.encode(texts_a, normalize=True)
        emb_b = self.encode(texts_b, normalize=True)
        
        # 计算余弦相似度矩阵
        similarity_matrix = np.dot(emb_a, emb_b.T)
        return similarity_matrix
    
    def semantic_similarity(self, text1: str, text2: str) -> float:
        """
        计算两段文本的语义相似度（便捷方法）
        
        Args:
            text1: 第一段文本
            text2: 第二段文本
            
        Returns:
            相似度分数 [0, 1]
        """
        emb1 = self.encode_single(text1, normalize=True)
        emb2 = self.encode_single(text2, normalize=True)
        
        similarity = self.cosine_similarity(emb1, emb2)
        # 确保返回非负值（某些情况下可能略微为负）
        return max(0.0, min(1.0, similarity))


# 全局单例
_embedding_service: Optional[EmbeddingService] = None


def get_embedding_service() -> EmbeddingService:
    """获取全局Embedding服务实例"""
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
    return _embedding_service


def compute_text_similarity(text1: str, text2: str) -> float:
    """
    便捷函数：计算两段文本的语义相似度
    
    Args:
        text1: 第一段文本
        text2: 第二段文本
        
    Returns:
        相似度分数 [0, 1]
    """
    service = get_embedding_service()
    return service.semantic_similarity(text1, text2)


def encode_texts(texts: List[str]) -> np.ndarray:
    """
    便捷函数：批量编码文本
    
    Args:
        texts: 文本列表
        
    Returns:
        向量数组
    """
    service = get_embedding_service()
    return service.encode(texts)
