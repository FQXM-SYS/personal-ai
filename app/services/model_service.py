"""模型服务 - 支持多模型自由切换"""

import httpx
import json
from typing import Dict, Any, Optional, List
from datetime import datetime
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class ModelService:
    """模型服务 - 支持多模型切换"""
    
    def __init__(self):
        self.current_model = settings.DEFAULT_MODEL
        self.model_configs = settings.AVAILABLE_MODELS
        self.conversation_history: Dict[str, List[Dict]] = {}
    
    def get_available_models(self) -> List[Dict[str, Any]]:
        """获取可用模型列表"""
        models = []
        for model_id, config in self.model_configs.items():
            models.append({
                "id": model_id,
                "name": config["name"],
                "provider": config["provider"],
                "description": config["description"],
                "is_current": model_id == self.current_model
            })
        return models
    
    def switch_model(self, model_id: str) -> Dict[str, Any]:
        """切换模型"""
        if model_id not in self.model_configs:
            raise ValueError(f"不支持的模型: {model_id}")
        
        old_model = self.current_model
        self.current_model = model_id
        
        return {
            "success": True,
            "old_model": old_model,
            "new_model": model_id,
            "model_info": self.model_configs[model_id]
        }
    
    def get_current_model(self) -> Dict[str, Any]:
        """获取当前模型信息"""
        return {
            "id": self.current_model,
            **self.model_configs[self.current_model]
        }
    
    async def generate_response(
        self,
        query: str,
        user_id: str,
        context: str = None,
        model_id: str = None,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> Dict[str, Any]:
        """生成响应"""
        # 使用指定模型或当前模型
        model = model_id or self.current_model
        model_config = self.model_configs.get(model)
        
        if not model_config:
            return {
                "response": f"不支持的模型: {model}",
                "confidence": 0.0,
                "model": model,
                "error": True
            }
        
        # 根据模型提供商调用不同的 API
        provider = model_config["provider"]
        
        try:
            if provider == "xiaomi":
                return await self._call_xiaomi_api(query, user_id, context, model, temperature, max_tokens)
            elif provider == "openai":
                return await self._call_openai_api(query, user_id, context, model, temperature, max_tokens)
            elif provider == "anthropic":
                return await self._call_anthropic_api(query, user_id, context, model, temperature, max_tokens)
            elif provider == "local":
                return await self._call_local_model(query, user_id, context, model, temperature, max_tokens)
            else:
                return {
                    "response": f"不支持的提供商: {provider}",
                    "confidence": 0.0,
                    "model": model,
                    "error": True
                }
        except Exception as e:
            logger.error(f"模型调用失败: {e}")
            return {
                "response": f"模型调用失败: {str(e)}",
                "confidence": 0.0,
                "model": model,
                "error": True
            }
    
    async def _call_xiaomi_api(
        self,
        query: str,
        user_id: str,
        context: str,
        model: str,
        temperature: float,
        max_tokens: int
    ) -> Dict[str, Any]:
        """调用小米模型 API"""
        # 构建消息历史
        messages = self._build_messages(user_id, query, context)
        
        # 小米 API 请求
        headers = {
            "Authorization": f"Bearer {settings.XIAOMI_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{settings.XIAOMI_API_URL}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            result = response.json()
        
        # 提取响应
        ai_response = result["choices"][0]["message"]["content"]
        
        # 更新对话历史
        self._update_history(user_id, query, ai_response)
        
        return {
            "response": ai_response,
            "confidence": 0.9,
            "model": model,
            "usage": result.get("usage", {}),
            "timestamp": datetime.now().isoformat()
        }
    
    async def _call_openai_api(
        self,
        query: str,
        user_id: str,
        context: str,
        model: str,
        temperature: float,
        max_tokens: int
    ) -> Dict[str, Any]:
        """调用 OpenAI API"""
        # 需要配置 OPENAI_API_KEY
        openai_key = getattr(settings, 'OPENAI_API_KEY', None)
        if not openai_key:
            return {
                "response": "OpenAI API Key 未配置",
                "confidence": 0.0,
                "model": model,
                "error": True
            }
        
        messages = self._build_messages(user_id, query, context)
        
        headers = {
            "Authorization": f"Bearer {openai_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            result = response.json()
        
        ai_response = result["choices"][0]["message"]["content"]
        self._update_history(user_id, query, ai_response)
        
        return {
            "response": ai_response,
            "confidence": 0.95,
            "model": model,
            "usage": result.get("usage", {}),
            "timestamp": datetime.now().isoformat()
        }
    
    async def _call_anthropic_api(
        self,
        query: str,
        user_id: str,
        context: str,
        model: str,
        temperature: float,
        max_tokens: int
    ) -> Dict[str, Any]:
        """调用 Anthropic Claude API"""
        anthropic_key = getattr(settings, 'ANTHROPIC_API_KEY', None)
        if not anthropic_key:
            return {
                "response": "Anthropic API Key 未配置",
                "confidence": 0.0,
                "model": model,
                "error": True
            }
        
        messages = self._build_messages(user_id, query, context)
        
        headers = {
            "x-api-key": anthropic_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers=headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            result = response.json()
        
        ai_response = result["content"][0]["text"]
        self._update_history(user_id, query, ai_response)
        
        return {
            "response": ai_response,
            "confidence": 0.95,
            "model": model,
            "usage": result.get("usage", {}),
            "timestamp": datetime.now().isoformat()
        }
    
    async def _call_local_model(
        self,
        query: str,
        user_id: str,
        context: str,
        model: str,
        temperature: float,
        max_tokens: int
    ) -> Dict[str, Any]:
        """调用本地模型"""
        # 本地模型的简单实现
        # 可以集成 Ollama、llama.cpp 等
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "http://localhost:11434/api/generate",
                    json={
                        "model": "llama2",
                        "prompt": query,
                        "stream": False
                    },
                    timeout=60
                )
                result = response.json()
            
            ai_response = result.get("response", "本地模型无响应")
            self._update_history(user_id, query, ai_response)
            
            return {
                "response": ai_response,
                "confidence": 0.7,
                "model": model,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "response": f"本地模型调用失败: {str(e)}",
                "confidence": 0.0,
                "model": model,
                "error": True
            }
    
    def _build_messages(self, user_id: str, query: str, context: str = None) -> List[Dict]:
        """构建消息列表"""
        messages = []
        
        # 系统提示
        system_prompt = """你是一个个人化 AI 助手，能够学习用户偏好并提供定制化服务。
请用友好、专业的方式回答用户的问题。"""
        
        if context:
            system_prompt += f"\n\n上下文信息：{context}"
        
        messages.append({"role": "system", "content": system_prompt})
        
        # 添加历史对话
        history = self.conversation_history.get(user_id, [])
        for msg in history[-5:]:  # 只保留最近 5 条
            messages.append(msg)
        
        # 添加当前查询
        messages.append({"role": "user", "content": query})
        
        return messages
    
    def _update_history(self, user_id: str, query: str, response: str):
        """更新对话历史"""
        if user_id not in self.conversation_history:
            self.conversation_history[user_id] = []
        
        self.conversation_history[user_id].append({
            "role": "user",
            "content": query
        })
        self.conversation_history[user_id].append({
            "role": "assistant",
            "content": response
        })
        
        # 只保留最近 10 条消息
        if len(self.conversation_history[user_id]) > 10:
            self.conversation_history[user_id] = self.conversation_history[user_id][-10:]
    
    def clear_history(self, user_id: str):
        """清除对话历史"""
        if user_id in self.conversation_history:
            del self.conversation_history[user_id]


# 全局模型服务实例
model_service = ModelService()