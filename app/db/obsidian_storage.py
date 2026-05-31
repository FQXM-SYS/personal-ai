"""Obsidian 本地存储服务 - 替代 PostgreSQL 数据库"""

import os
import json
import yaml
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path
import uuid

from app.core.config import settings


class ObsidianStorage:
    """Obsidian 本地存储服务"""
    
    def __init__(self):
        self.vault_path = Path(settings.OBSIDIAN_VAULT_PATH)
        self.ai_folder = self.vault_path / settings.OBSIDIAN_AI_FOLDER
        self._ensure_directories()
    
    def _ensure_directories(self):
        """确保目录结构存在"""
        directories = [
            self.ai_folder,
            self.ai_folder / "users",
            self.ai_folder / "interactions",
            self.ai_folder / "preferences",
            self.ai_folder / "learning",
            self.ai_folder / "memory",
            self.ai_folder / "daily_summaries",
        ]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    def _generate_id(self) -> str:
        """生成唯一 ID"""
        return str(uuid.uuid4())
    
    def _save_markdown(self, file_path: Path, content: str, metadata: Dict = None):
        """保存为 Markdown 文件"""
        # 构建 frontmatter
        frontmatter = ""
        if metadata:
            frontmatter = "---\n" + yaml.dump(metadata, allow_unicode=True, default_flow_style=False) + "---\n\n"
        
        # 写入文件
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(frontmatter + content)
    
    def _read_markdown(self, file_path: Path) -> Dict[str, Any]:
        """读取 Markdown 文件"""
        if not file_path.exists():
            return {"metadata": {}, "content": ""}
        
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        
        # 解析 frontmatter
        metadata = {}
        content = text
        
        if text.startswith("---"):
            parts = text.split("---", 2)
            if len(parts) >= 3:
                try:
                    metadata = yaml.safe_load(parts[1])
                except:
                    metadata = {}
                content = parts[2].strip()
        
        return {"metadata": metadata, "content": content}
    
    # ==================== 用户管理 ====================
    
    def create_user(self, username: str, email: str, hashed_password: str) -> Dict[str, Any]:
        """创建用户"""
        user_id = self._generate_id()
        user_file = self.ai_folder / "users" / f"{username}.md"
        
        if user_file.exists():
            raise ValueError("用户名已存在")
        
        metadata = {
            "user_id": user_id,
            "username": username,
            "email": email,
            "hashed_password": hashed_password,
            "is_active": True,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        content = f"""# {username}

## 用户信息
- **用户 ID**: {user_id}
- **邮箱**: {email}
- **状态**: 活跃
- **创建时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 统计
- 总交互次数: 0
- 最后活跃: 无

## 偏好设置
> 待学习...
"""
        
        self._save_markdown(user_file, content, metadata)
        return metadata
    
    def get_user(self, username: str) -> Optional[Dict[str, Any]]:
        """获取用户"""
        user_file = self.ai_folder / "users" / f"{username}.md"
        if not user_file.exists():
            return None
        
        data = self._read_markdown(user_file)
        return data["metadata"]
    
    def update_user(self, username: str, updates: Dict[str, Any]):
        """更新用户"""
        user_file = self.ai_folder / "users" / f"{username}.md"
        if not user_file.exists():
            raise ValueError("用户不存在")
        
        data = self._read_markdown(user_file)
        metadata = data["metadata"]
        metadata.update(updates)
        metadata["updated_at"] = datetime.now().isoformat()
        
        self._save_markdown(user_file, data["content"], metadata)
    
    # ==================== 交互记录 ====================
    
    def save_interaction(self, user_id: str, interaction_type: str, 
                        content: str, response: str = None, 
                        metadata: Dict = None) -> str:
        """保存交互记录"""
        interaction_id = self._generate_id()
        
        # 按日期组织文件夹
        date_str = datetime.now().strftime('%Y-%m-%d')
        date_folder = self.ai_folder / "interactions" / date_str
        date_folder.mkdir(exist_ok=True)
        
        interaction_file = date_folder / f"{interaction_id}.md"
        
        interaction_metadata = {
            "interaction_id": interaction_id,
            "user_id": user_id,
            "type": interaction_type,
            "timestamp": datetime.now().isoformat(),
            **(metadata or {})
        }
        
        content_text = f"""# 交互记录

## 信息
- **ID**: {interaction_id}
- **类型**: {interaction_type}
- **时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 用户输入
{content}

## AI 响应
{response or '无'}
"""
        
        self._save_markdown(interaction_file, content_text, interaction_metadata)
        return interaction_id
    
    def get_interactions(self, user_id: str, limit: int = 20, 
                        date: str = None) -> List[Dict[str, Any]]:
        """获取交互记录"""
        interactions = []
        interactions_folder = self.ai_folder / "interactions"
        
        # 如果指定日期，只读取该日期的记录
        if date:
            date_folder = interactions_folder / date
            if date_folder.exists():
                for file in date_folder.glob("*.md"):
                    data = self._read_markdown(file)
                    if data["metadata"].get("user_id") == user_id:
                        interactions.append({
                            "id": data["metadata"].get("interaction_id"),
                            "user_id": user_id,
                            "interaction_type": data["metadata"].get("type"),
                            "content": data["content"],
                            "created_at": data["metadata"].get("timestamp"),
                            "metadata": data["metadata"]
                        })
        else:
            # 读取所有日期的记录
            for date_folder in sorted(interactions_folder.iterdir(), reverse=True):
                if date_folder.is_dir():
                    for file in date_folder.glob("*.md"):
                        data = self._read_markdown(file)
                        if data["metadata"].get("user_id") == user_id:
                            interactions.append({
                                "id": data["metadata"].get("interaction_id"),
                                "user_id": user_id,
                                "interaction_type": data["metadata"].get("type"),
                                "content": data["content"],
                                "created_at": data["metadata"].get("timestamp"),
                                "metadata": data["metadata"]
                            })
                    
                    if len(interactions) >= limit:
                        break
        
        return interactions[:limit]
    
    # ==================== 用户偏好 ====================
    
    def save_preference(self, user_id: str, category: str, 
                       key: str, value: Any, confidence: float = 0.5):
        """保存用户偏好"""
        pref_file = self.ai_folder / "preferences" / f"{user_id}.md"
        
        # 读取现有偏好
        existing_prefs = {}
        if pref_file.exists():
            data = self._read_markdown(pref_file)
            try:
                existing_prefs = json.loads(data["content"].split("```json\n")[1].split("\n```")[0])
            except:
                existing_prefs = {}
        
        # 更新偏好
        if category not in existing_prefs:
            existing_prefs[category] = {}
        
        existing_prefs[category][key] = {
            "value": value,
            "confidence": confidence,
            "updated_at": datetime.now().isoformat()
        }
        
        # 保存
        metadata = {
            "user_id": user_id,
            "type": "preferences",
            "updated_at": datetime.now().isoformat()
        }
        
        content = f"""# 用户偏好

## 偏好数据
```json
{json.dumps(existing_prefs, ensure_ascii=False, indent=2)}
```

## 偏好说明
- **topics**: 关注的话题
- **styles**: 响应风格偏好
- **formats**: 内容格式偏好
- **behaviors**: 行为模式
"""
        
        self._save_markdown(pref_file, content, metadata)
    
    def get_preferences(self, user_id: str, category: str = None) -> Dict[str, Any]:
        """获取用户偏好"""
        pref_file = self.ai_folder / "preferences" / f"{user_id}.md"
        
        if not pref_file.exists():
            return {}
        
        data = self._read_markdown(pref_file)
        try:
            prefs = json.loads(data["content"].split("```json\n")[1].split("\n```")[0])
        except:
            prefs = {}
        
        if category:
            return prefs.get(category, {})
        
        return prefs
    
    # ==================== 学习日志 ====================
    
    def save_learning_log(self, user_id: str, learning_type: str,
                         input_data: Dict, output_data: Dict,
                         model_version: str = None):
        """保存学习日志"""
        log_id = self._generate_id()
        date_str = datetime.now().strftime('%Y-%m-%d')
        
        log_file = self.ai_folder / "learning" / f"{date_str}_{log_id}.md"
        
        metadata = {
            "log_id": log_id,
            "user_id": user_id,
            "learning_type": learning_type,
            "model_version": model_version,
            "timestamp": datetime.now().isoformat()
        }
        
        content = f"""# 学习日志

## 信息
- **ID**: {log_id}
- **类型**: {learning_type}
- **时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 输入数据
```json
{json.dumps(input_data, ensure_ascii=False, indent=2)}
```

## 输出数据
```json
{json.dumps(output_data, ensure_ascii=False, indent=2)}
```
"""
        
        self._save_markdown(log_file, content, metadata)
    
    # ==================== 用户记忆 ====================
    
    def save_memory(self, user_id: str, memory_type: str, 
                   content: str, importance: float = 0.5):
        """保存用户记忆"""
        memory_id = self._generate_id()
        memory_file = self.ai_folder / "memory" / f"{user_id}_{memory_id}.md"
        
        metadata = {
            "memory_id": memory_id,
            "user_id": user_id,
            "memory_type": memory_type,
            "importance": importance,
            "created_at": datetime.now().isoformat()
        }
        
        memory_content = f"""# 记忆片段

## 信息
- **ID**: {memory_id}
- **类型**: {memory_type}
- **重要性**: {importance}
- **创建时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 内容
{content}
"""
        
        self._save_markdown(memory_file, memory_content, metadata)
    
    def get_memories(self, user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """获取用户记忆"""
        memories = []
        memory_folder = self.ai_folder / "memory"
        
        for file in sorted(memory_folder.glob(f"{user_id}_*.md"), reverse=True):
            data = self._read_markdown(file)
            memories.append({
                "id": data["metadata"].get("memory_id"),
                "type": data["metadata"].get("memory_type"),
                "content": data["content"],
                "importance": data["metadata"].get("importance"),
                "created_at": data["metadata"].get("created_at")
            })
            
            if len(memories) >= limit:
                break
        
        return memories
    
    # ==================== 每日摘要 ====================
    
    def save_daily_summary(self, user_id: str, summary: Dict[str, Any]):
        """保存每日摘要"""
        date_str = datetime.now().strftime('%Y-%m-%d')
        summary_file = self.ai_folder / "daily_summaries" / f"{user_id}_{date_str}.md"
        
        metadata = {
            "user_id": user_id,
            "date": date_str,
            "created_at": datetime.now().isoformat()
        }
        
        content = f"""# 每日摘要 - {date_str}

## 统计
- **交互次数**: {summary.get('total_interactions', 0)}
- **热门话题**: {', '.join(summary.get('top_topics', []))}

## 洞察
{chr(10).join('- ' + insight for insight in summary.get('insights', []))}

## 推荐
{chr(10).join('- ' + rec for rec in summary.get('recommendations', []))}

## 详细数据
```json
{json.dumps(summary, ensure_ascii=False, indent=2)}
```
"""
        
        self._save_markdown(summary_file, content, metadata)
    
    def get_daily_summary(self, user_id: str, date: str = None) -> Optional[Dict]:
        """获取每日摘要"""
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        summary_file = self.ai_folder / "daily_summaries" / f"{user_id}_{date}.md"
        
        if not summary_file.exists():
            return None
        
        data = self._read_markdown(summary_file)
        return data["metadata"]


# 全局存储实例
obsidian_storage = ObsidianStorage()