"""AI 服务 - 个人化 AI 推理引擎"""

import os
from typing import Optional, Dict, Any, List
from datetime import datetime
import logging

from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
from sentence_transformers import SentenceTransformer
import torch

from app.core.config import settings

logger = logging.getLogger(__name__)


class AIService:
    """个人化 AI 服务"""
    
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.embedding_model = None
        self.user_memories: Dict[str, List[Dict]] = {}
        self._initialize_models()
    
    def _initialize_models(self):
        """初始化 AI 模型"""
        try:
            logger.info(f"正在加载模型: {settings.MODEL_NAME}")
            
            # 加载文本生成模型
            self.tokenizer = AutoTokenizer.from_pretrained(
                settings.MODEL_NAME,
                cache_dir=settings.MODEL_CACHE_DIR
            )
            self.model = AutoModelForCausalLM.from_pretrained(
                settings.MODEL_NAME,
                cache_dir=settings.MODEL_CACHE_DIR
            )
            
            # 加载嵌入模型用于语义搜索
            self.embedding_model = SentenceTransformer(
                settings.EMBEDDING_MODEL,
                cache_dir=settings.MODEL_CACHE_DIR
            )
            
            # 设置填充标记
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            logger.info("模型加载完成")
            
        except Exception as e:
            logger.error(f"模型加载失败: {e}")
            raise
    
    def generate_response(
        self,
        query: str,
        user_id: str,
        context: Optional[str] = None,
        use_memory: bool = True,
        max_length: int = 200
    ) -> Dict[str, Any]:
        """生成个人化响应"""
        try:
            # 构建包含用户记忆的提示
            prompt = self._build_prompt(query, user_id, context, use_memory)
            
            # 编码输入
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                max_length=512,
                truncation=True,
                padding=True
            )
            
            # 生成响应
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_length=max_length,
                    num_return_sequences=1,
                    temperature=0.7,
                    top_p=0.9,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            # 解码响应
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # 提取生成的部分（移除提示）
            response = response[len(prompt):].strip()
            
            # 计算置信度（简化版本）
            confidence = self._calculate_confidence(query, response)
            
            return {
                "response": response,
                "confidence": confidence,
                "metadata": {
                    "model": settings.MODEL_NAME,
                    "timestamp": datetime.utcnow().isoformat(),
                    "used_memory": use_memory
                }
            }
            
        except Exception as e:
            logger.error(f"生成响应失败: {e}")
            return {
                "response": "抱歉，处理您的请求时出现错误。",
                "confidence": 0.0,
                "metadata": {"error": str(e)}
            }
    
    def _build_prompt(
        self,
        query: str,
        user_id: str,
        context: Optional[str],
        use_memory: bool
    ) -> str:
        """构建包含上下文的提示"""
        parts = []
        
        # 添加系统提示
        parts.append("你是一个个人化 AI 助手，能够学习用户偏好并提供定制化服务。")
        
        # 添加用户记忆
        if use_memory and user_id in self.user_memories:
            memories = self.user_memories[user_id]
            if memories:
                memory_text = "用户偏好和历史：\n"
                for mem in memories[-5:]:  # 只使用最近5条记忆
                    memory_text += f"- {mem.get('summary', '')}\n"
                parts.append(memory_text)
        
        # 添加上下文
        if context:
            parts.append(f"上下文信息：{context}")
        
        # 添加用户查询
        parts.append(f"用户问题：{query}")
        parts.append("AI 回答：")
        
        return "\n\n".join(parts)
    
    def _calculate_confidence(self, query: str, response: str) -> float:
        """计算响应置信度"""
        # 简化的置信度计算
        # 实际应用中可以使用更复杂的方法
        
        if not response or len(response) < 10:
            return 0.3
        
        # 基于响应长度和相关性
        length_score = min(len(response) / 100, 1.0)
        
        # 检查是否包含查询关键词
        query_words = set(query.lower().split())
        response_words = set(response.lower().split())
        overlap = len(query_words.intersection(response_words))
        relevance_score = min(overlap / max(len(query_words), 1), 1.0)
        
        return (length_score * 0.4 + relevance_score * 0.6)
    
    def update_user_memory(
        self,
        user_id: str,
        interaction: Dict[str, Any]
    ):
        """更新用户记忆"""
        if user_id not in self.user_memories:
            self.user_memories[user_id] = []
        
        # 提取关键信息作为记忆
        memory = {
            "timestamp": datetime.utcnow().isoformat(),
            "query": interaction.get("content", ""),
            "response": interaction.get("response", ""),
            "summary": self._extract_summary(interaction)
        }
        
        self.user_memories[user_id].append(memory)
        
        # 保持记忆数量在合理范围
        if len(self.user_memories[user_id]) > 100:
            self.user_memories[user_id] = self.user_memories[user_id][-100:]
    
    def _extract_summary(self, interaction: Dict[str, Any]) -> str:
        """从交互中提取摘要"""
        content = interaction.get("content", "")
        # 简化版本：取前50个字符
        return content[:50] + "..." if len(content) > 50 else content
    
    def get_user_context(self, user_id: str) -> str:
        """获取用户上下文"""
        if user_id not in self.user_memories:
            return ""
        
        memories = self.user_memories[user_id]
        if not memories:
            return ""
        
        context_parts = []
        for mem in memories[-3:]:  # 最近3条记忆
            context_parts.append(f"之前讨论过：{mem.get('summary', '')}")
        
        return "\n".join(context_parts)
    
    def search_similar_interactions(
        self,
        query: str,
        user_id: str,
        top_k: int = 3
    ) -> List[Dict]:
        """搜索相似的交互历史"""
        if user_id not in self.user_memories:
            return []
        
        # 使用嵌入模型进行语义搜索
        query_embedding = self.embedding_model.encode(query)
        
        similarities = []
        for mem in self.user_memories[user_id]:
            mem_text = mem.get("query", "")
            if mem_text:
                mem_embedding = self.embedding_model.encode(mem_text)
                similarity = torch.nn.functional.cosine_similarity(
                    torch.tensor(query_embedding).unsqueeze(0),
                    torch.tensor(mem_embedding).unsqueeze(0)
                ).item()
                similarities.append((similarity, mem))
        
        # 按相似度排序
        similarities.sort(key=lambda x: x[0], reverse=True)
        
        return [mem for _, mem in similarities[:top_k]]


# 全局 AI 服务实例
ai_service = AIService()