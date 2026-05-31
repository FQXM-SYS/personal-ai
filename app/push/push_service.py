"""推送服务 - 多渠道信息推送"""

import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any, List, Optional
from datetime import datetime

import httpx
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.core.config import settings
from app.db.models import User
from app.learning.learning_service import learning_service

logger = logging.getLogger(__name__)


class PushService:
    """推送服务"""
    
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.push_channels = {
            "wechat": self._push_to_wechat,
            "email": self._push_to_email,
            "telegram": self._push_to_telegram,
        }
    
    def start_scheduler(self):
        """启动定时任务调度器"""
        try:
            # 添加每日摘要任务
            self.scheduler.add_job(
                self._send_daily_summaries,
                CronTrigger(hour=settings.DAILY_SUMMARY_HOUR, minute=0),
                id="daily_summaries",
                name="每日摘要推送"
            )
            
            # 添加每周总结任务
            self.scheduler.add_job(
                self._send_weekly_summaries,
                CronTrigger(day_of_week=settings.WEEKLY_SUMMARY_DAY, hour=10, minute=0),
                id="weekly_summaries",
                name="每周总结推送"
            )
            
            self.scheduler.start()
            logger.info("推送调度器已启动")
            
        except Exception as e:
            logger.error(f"启动调度器失败: {e}")
    
    def stop_scheduler(self):
        """停止调度器"""
        self.scheduler.shutdown()
        logger.info("推送调度器已停止")
    
    async def send_push(
        self,
        user_id: str,
        message: Dict[str, Any],
        channels: List[str] = None
    ) -> Dict[str, Any]:
        """发送推送"""
        if channels is None:
            channels = ["wechat"]
        
        results = {}
        
        for channel in channels:
            if channel in self.push_channels:
                try:
                    result = await self.push_channels[channel](user_id, message)
                    results[channel] = {"success": True, "result": result}
                except Exception as e:
                    logger.error(f"推送到 {channel} 失败: {e}")
                    results[channel] = {"success": False, "error": str(e)}
            else:
                results[channel] = {"success": False, "error": f"未知渠道: {channel}"}
        
        return results
    
    async def _push_to_wechat(
        self,
        user_id: str,
        message: Dict[str, Any]
    ) -> bool:
        """推送到企业微信"""
        if not settings.WECHAT_WEBHOOK_URL:
            logger.warning("企业微信 Webhook URL 未配置")
            return False
        
        try:
            payload = {
                "msgtype": "markdown",
                "markdown": {
                    "content": self._format_wechat_message(message)
                }
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    settings.WECHAT_WEBHOOK_URL,
                    json=payload,
                    timeout=10
                )
                response.raise_for_status()
                
            logger.info(f"企业微信推送成功: {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"企业微信推送失败: {e}")
            raise
    
    async def _push_to_email(
        self,
        user_id: str,
        message: Dict[str, Any]
    ) -> bool:
        """邮件推送"""
        if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
            logger.warning("邮件配置不完整")
            return False
        
        try:
            # 获取用户邮箱（这里简化处理，实际应从数据库获取）
            user_email = f"{user_id}@example.com"
            
            # 创建邮件
            msg = MIMEMultipart()
            msg["From"] = settings.SMTP_USER
            msg["To"] = user_email
            msg["Subject"] = message.get("title", "AI 助手通知")
            
            # 邮件正文
            body = self._format_email_message(message)
            msg.attach(MIMEText(body, "html"))
            
            # 发送邮件
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                server.starttls()
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.send_message(msg)
            
            logger.info(f"邮件推送成功: {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"邮件推送失败: {e}")
            raise
    
    async def _push_to_telegram(
        self,
        user_id: str,
        message: Dict[str, Any]
    ) -> bool:
        """Telegram 推送"""
        if not settings.TELEGRAM_BOT_TOKEN or not settings.TELEGRAM_CHAT_ID:
            logger.warning("Telegram 配置不完整")
            return False
        
        try:
            text = self._format_telegram_message(message)
            
            url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
            payload = {
                "chat_id": settings.TELEGRAM_CHAT_ID,
                "text": text,
                "parse_mode": "Markdown"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, timeout=10)
                response.raise_for_status()
            
            logger.info(f"Telegram 推送成功: {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Telegram 推送失败: {e}")
            raise
    
    def _format_wechat_message(self, message: Dict[str, Any]) -> str:
        """格式化企业微信消息"""
        title = message.get("title", "AI 助手通知")
        content = message.get("content", "")
        msg_type = message.get("message_type", "info")
        
        # 图标映射
        icons = {
            "info": "ℹ️",
            "warning": "⚠️",
            "summary": "📊",
            "recommendation": "💡"
        }
        icon = icons.get(msg_type, "📢")
        
        return f"""{icon} **{title}**

{content}

---
*Personal AI 助手*"""
    
    def _format_email_message(self, message: Dict[str, Any]) -> str:
        """格式化邮件消息"""
        title = message.get("title", "AI 助手通知")
        content = message.get("content", "")
        
        return f"""
        <html>
        <body>
            <h2>{title}</h2>
            <p>{content}</p>
            <hr>
            <p><em>Personal AI 助手</em></p>
        </body>
        </html>
        """
    
    def _format_telegram_message(self, message: Dict[str, Any]) -> str:
        """格式化 Telegram 消息"""
        title = message.get("title", "AI 助手通知")
        content = message.get("content", "")
        
        return f"*{title}*\n\n{content}"
    
    async def _send_daily_summaries(self):
        """发送每日摘要"""
        try:
            from app.db.database import SessionLocal
            
            async with SessionLocal() as db:
                # 获取所有活跃用户
                from sqlalchemy import select
                from app.db.models import User
                
                result = await db.execute(
                    select(User).where(User.is_active == True)
                )
                users = result.scalars().all()
                
                for user in users:
                    try:
                        # 生成每日摘要
                        summary = await learning_service.generate_daily_summary(
                            db, user.id
                        )
                        
                        # 发送推送
                        message = {
                            "title": f"📊 每日摘要 - {summary['date']}",
                            "content": self._format_daily_summary(summary),
                            "message_type": "summary"
                        }
                        
                        await self.send_push(user.id, message, ["wechat"])
                        
                    except Exception as e:
                        logger.error(f"发送每日摘要失败 {user.id}: {e}")
                        
        except Exception as e:
            logger.error(f"每日摘要任务失败: {e}")
    
    async def _send_weekly_summaries(self):
        """发送每周总结"""
        try:
            from app.db.database import SessionLocal
            
            async with SessionLocal() as db:
                from sqlalchemy import select
                from app.db.models import User
                
                result = await db.execute(
                    select(User).where(User.is_active == True)
                )
                users = result.scalars().all()
                
                for user in users:
                    try:
                        # 获取用户画像
                        profile = await learning_service.get_user_profile(
                            db, user.id
                        )
                        
                        # 发送推送
                        message = {
                            "title": "📈 每周学习总结",
                            "content": self._format_weekly_summary(profile),
                            "message_type": "summary"
                        }
                        
                        await self.send_push(user.id, message, ["wechat"])
                        
                    except Exception as e:
                        logger.error(f"发送每周总结失败 {user.id}: {e}")
                        
        except Exception as e:
            logger.error(f"每周总结任务失败: {e}")
    
    def _format_daily_summary(self, summary: Dict[str, Any]) -> str:
        """格式化每日摘要"""
        total = summary.get("total_interactions", 0)
        topics = summary.get("top_topics", [])
        insights = summary.get("insights", [])
        recommendations = summary.get("recommendations", [])
        
        content = f"今日交互次数: **{total}**\n\n"
        
        if topics:
            content += "**热门话题:**\n"
            for topic in topics:
                content += f"- {topic}\n"
            content += "\n"
        
        if insights:
            content += "**洞察:**\n"
            for insight in insights:
                content += f"- {insight}\n"
            content += "\n"
        
        if recommendations:
            content += "**推荐:**\n"
            for rec in recommendations:
                content += f"- {rec}\n"
        
        return content
    
    def _format_weekly_summary(self, profile: Dict[str, Any]) -> str:
        """格式化每周总结"""
        content = "**本周学习画像:**\n\n"
        
        topics = profile.get("topics", {})
        if topics:
            content += "**关注话题:**\n"
            for topic, data in topics.items():
                confidence = data.get("confidence", 0)
                content += f"- {topic} (置信度: {confidence:.0%})\n"
            content += "\n"
        
        styles = profile.get("styles", {})
        if styles:
            content += "**偏好风格:**\n"
            for style, data in styles.items():
                content += f"- {style}: {data.get('value', '')}\n"
        
        return content


# 全局推送服务实例
push_service = PushService()