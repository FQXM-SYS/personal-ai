"""自我学习服务 - 从用户交互中学习并更新用户画像"""

import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from collections import Counter

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.db.models import User, Interaction, UserPreference, LearningLog
from app.services.ai_service import ai_service
from app.core.config import settings

logger = logging.getLogger(__name__)


class LearningService:
    """自我学习服务"""
    
    def __init__(self):
        self.learning_strategies = {
            "topic_extraction": self._extract_topics,
            "sentiment_analysis": self._analyze_sentiment,
            "preference_detection": self._detect_preferences,
            "behavior_pattern": self._analyze_behavior_patterns,
        }
    
    async def learn_from_interaction(
        self,
        db: AsyncSession,
        user_id: str,
        interaction: Interaction
    ) -> Dict[str, Any]:
        """从交互中学习"""
        try:
            learning_results = []
            
            # 执行各种学习策略
            for strategy_name, strategy_func in self.learning_strategies.items():
                try:
                    result = await strategy_func(db, user_id, interaction)
                    if result:
                        learning_results.append({
                            "strategy": strategy_name,
                            "result": result
                        })
                except Exception as e:
                    logger.error(f"学习策略 {strategy_name} 执行失败: {e}")
            
            # 记录学习日志
            await self._log_learning(
                db, user_id, "interaction_learning",
                {"interaction_id": interaction.id, "content": interaction.content},
                {"results": learning_results}
            )
            
            # 更新 AI 服务的用户记忆
            ai_service.update_user_memory(user_id, {
                "content": interaction.content,
                "response": interaction.response
            })
            
            return {
                "success": True,
                "learned_items": len(learning_results),
                "results": learning_results
            }
            
        except Exception as e:
            logger.error(f"学习失败: {e}")
            return {"success": False, "error": str(e)}
    
    async def _extract_topics(
        self,
        db: AsyncSession,
        user_id: str,
        interaction: Interaction
    ) -> Optional[Dict[str, Any]]:
        """提取主题"""
        content = interaction.content.lower()
        
        # 简化的主题提取（实际应用中使用 NLP 模型）
        topic_keywords = {
            "技术": ["编程", "代码", "开发", "python", "javascript", "api", "数据库"],
            "工作": ["项目", "任务", "会议", "报告", "截止日期"],
            "学习": ["学习", "教程", "课程", "知识", "理解"],
            "生活": ["吃饭", "睡觉", "运动", "娱乐", "休息"],
            "创意": ["想法", "创意", "设计", "艺术", "写作"],
        }
        
        detected_topics = []
        for topic, keywords in topic_keywords.items():
            if any(keyword in content for keyword in keywords):
                detected_topics.append(topic)
        
        if detected_topics:
            # 更新用户偏好
            for topic in detected_topics:
                await self._update_preference(
                    db, user_id, "topic", topic, 0.6
                )
            return {"topics": detected_topics}
        
        return None
    
    async def _analyze_sentiment(
        self,
        db: AsyncSession,
        user_id: str,
        interaction: Interaction
    ) -> Optional[Dict[str, Any]]:
        """情感分析"""
        content = interaction.content
        
        # 简化的情感分析
        positive_words = ["好", "棒", "喜欢", "感谢", "满意", "优秀", "完美"]
        negative_words = ["差", "糟", "讨厌", "失望", "问题", "错误", "失败"]
        
        positive_count = sum(1 for word in positive_words if word in content)
        negative_count = sum(1 for word in negative_words if word in content)
        
        if positive_count > negative_count:
            sentiment = "positive"
            score = 0.7
        elif negative_count > positive_count:
            sentiment = "negative"
            score = 0.3
        else:
            sentiment = "neutral"
            score = 0.5
        
        # 更新情感偏好
        await self._update_preference(
            db, user_id, "sentiment", sentiment, score
        )
        
        return {"sentiment": sentiment, "score": score}
    
    async def _detect_preferences(
        self,
        db: AsyncSession,
        user_id: str,
        interaction: Interaction
    ) -> Optional[Dict[str, Any]]:
        """检测用户偏好"""
        content = interaction.content.lower()
        preferences = []
        
        # 检测响应风格偏好
        if any(word in content for word in ["详细", "解释", "说明"]):
            preferences.append(("style", "detailed", 0.7))
        elif any(word in content for word in ["简洁", "简短", "快速"]):
            preferences.append(("style", "concise", 0.7))
        
        # 检测格式偏好
        if any(word in content for word in ["列表", "要点", "步骤"]):
            preferences.append(("format", "list", 0.6))
        elif any(word in content for word in ["代码", "示例", "例子"]):
            preferences.append(("format", "code", 0.6))
        
        # 更新偏好
        for category, key, confidence in preferences:
            await self._update_preference(
                db, user_id, category, key, confidence
            )
        
        return {"preferences": preferences} if preferences else None
    
    async def _analyze_behavior_patterns(
        self,
        db: AsyncSession,
        user_id: str,
        interaction: Interaction
    ) -> Optional[Dict[str, Any]]:
        """分析行为模式"""
        # 获取用户最近的交互
        result = await db.execute(
            select(Interaction)
            .where(Interaction.user_id == user_id)
            .order_by(Interaction.created_at.desc())
            .limit(10)
        )
        recent_interactions = result.scalars().all()
        
        if len(recent_interactions) < 3:
            return None
        
        # 分析交互时间模式
        interaction_hours = [
            i.created_at.hour for i in recent_interactions
        ]
        hour_counter = Counter(interaction_hours)
        peak_hours = hour_counter.most_common(2)
        
        # 分析查询长度模式
        query_lengths = [len(i.content) for i in recent_interactions]
        avg_length = sum(query_lengths) / len(query_lengths)
        
        patterns = {
            "peak_hours": [h for h, _ in peak_hours],
            "avg_query_length": avg_length,
            "interaction_frequency": len(recent_interactions)
        }
        
        # 更新行为模式偏好
        await self._update_preference(
            db, user_id, "behavior", "peak_hours",
            str(patterns["peak_hours"]), 0.8
        )
        
        return patterns
    
    async def _update_preference(
        self,
        db: AsyncSession,
        user_id: str,
        category: str,
        key: str,
        value: Any,
        confidence: float = 0.5
    ):
        """更新用户偏好"""
        # 查找现有偏好
        result = await db.execute(
            select(UserPreference).where(
                UserPreference.user_id == user_id,
                UserPreference.category == category,
                UserPreference.key == key
            )
        )
        preference = result.scalar_one_or_none()
        
        if preference:
            # 更新现有偏好
            preference.value = str(value)
            preference.confidence = max(preference.confidence, confidence)
            preference.updated_at = datetime.utcnow()
        else:
            # 创建新偏好
            new_preference = UserPreference(
                user_id=user_id,
                category=category,
                key=key,
                value=str(value),
                confidence=confidence
            )
            db.add(new_preference)
    
    async def _log_learning(
        self,
        db: AsyncSession,
        user_id: str,
        learning_type: str,
        input_data: Dict,
        output_data: Dict
    ):
        """记录学习日志"""
        log = LearningLog(
            user_id=user_id,
            learning_type=learning_type,
            input_data=input_data,
            output_data=output_data,
            model_version=settings.MODEL_NAME
        )
        db.add(log)
    
    async def get_user_profile(
        self,
        db: AsyncSession,
        user_id: str
    ) -> Dict[str, Any]:
        """获取用户画像"""
        # 获取用户偏好
        result = await db.execute(
            select(UserPreference).where(
                UserPreference.user_id == user_id
            )
        )
        preferences = result.scalars().all()
        
        # 组织偏好数据
        profile = {
            "topics": {},
            "styles": {},
            "formats": {},
            "behaviors": {},
            "sentiments": {}
        }
        
        for pref in preferences:
            category = pref.category
            if category in profile:
                profile[category][pref.key] = {
                    "value": pref.value,
                    "confidence": pref.confidence
                }
        
        return profile
    
    async def generate_daily_summary(
        self,
        db: AsyncSession,
        user_id: str
    ) -> Dict[str, Any]:
        """生成每日摘要"""
        # 获取今天的交互
        today = datetime.utcnow().date()
        result = await db.execute(
            select(Interaction).where(
                Interaction.user_id == user_id,
                func.date(Interaction.created_at) == today
            )
        )
        today_interactions = result.scalars().all()
        
        # 统计信息
        total_interactions = len(today_interactions)
        
        # 提取主题
        topics = []
        for interaction in today_interactions:
            content = interaction.content.lower()
            if "技术" in content or "编程" in content:
                topics.append("技术")
            elif "工作" in content or "项目" in content:
                topics.append("工作")
            elif "学习" in content:
                topics.append("学习")
        
        topic_counter = Counter(topics)
        top_topics = [topic for topic, _ in topic_counter.most_common(3)]
        
        # 生成洞察
        insights = []
        if total_interactions > 10:
            insights.append("今天交互频繁，学习效果良好")
        if "技术" in top_topics:
            insights.append("今天主要关注技术话题")
        
        # 生成推荐
        recommendations = []
        if "技术" in top_topics:
            recommendations.append("推荐阅读最新的技术文章")
        if total_interactions > 0:
            recommendations.append("继续保持学习状态")
        
        return {
            "date": today.isoformat(),
            "total_interactions": total_interactions,
            "top_topics": top_topics,
            "insights": insights,
            "recommendations": recommendations
        }


# 全局学习服务实例
learning_service = LearningService()