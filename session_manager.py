"""
会话管理模块 - Session Manager
用于持久化存储和管理多轮对话历史
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional


class SessionManager:
    """会话管理器 - 管理多轮对话的持久化"""

    def __init__(self, session_dir: str = None):
        """
        初始化会话管理器

        Args:
            session_dir: 会话存储目录，默认为 ~/.workflows_zen/sessions
        """
        if session_dir is None:
            # 默认存储在用户目录下
            home = Path.home()
            session_dir = home / '.workflows_zen' / 'sessions'

        self.session_dir = Path(session_dir)
        self.session_dir.mkdir(parents=True, exist_ok=True)

    def save_session(self, name: str, messages: List[Dict], metadata: Dict = None) -> None:
        """
        保存会话到文件

        Args:
            name: 会话名称
            messages: 消息历史列表 [{"role": "user", "content": "..."}, ...]
            metadata: 可选的元数据（工作流名称、创建时间等）
        """
        session_file = self.session_dir / f"{name}.json"

        session_data = {
            "name": name,
            "messages": messages,
            "metadata": metadata or {},
            "created_at": metadata.get("created_at") if metadata else datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }

        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)

    def load_session(self, name: str) -> Optional[Dict]:
        """
        加载会话

        Args:
            name: 会话名称

        Returns:
            会话数据字典，如果不存在返回 None
        """
        session_file = self.session_dir / f"{name}.json"

        if not session_file.exists():
            return None

        with open(session_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def get_messages(self, name: str) -> List[Dict]:
        """
        获取会话的消息历史

        Args:
            name: 会话名称

        Returns:
            消息列表，如果会话不存在返回空列表
        """
        session = self.load_session(name)
        return session['messages'] if session else []

    def append_message(self, name: str, role: str, content: str) -> None:
        """
        向会话追加新消息

        Args:
            name: 会话名称
            role: 消息角色 (user/assistant/system)
            content: 消息内容
        """
        session = self.load_session(name)

        if session is None:
            # 创建新会话
            messages = []
            metadata = {"created_at": datetime.now().isoformat()}
        else:
            messages = session['messages']
            metadata = session.get('metadata', {})

        # 追加新消息
        messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })

        self.save_session(name, messages, metadata)

    def list_sessions(self) -> List[Dict]:
        """
        列出所有会话

        Returns:
            会话信息列表 [{"name": "...", "updated_at": "...", "message_count": N}, ...]
        """
        sessions = []

        for session_file in self.session_dir.glob("*.json"):
            try:
                with open(session_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    sessions.append({
                        "name": data.get("name", session_file.stem),
                        "created_at": data.get("created_at", "Unknown"),
                        "updated_at": data.get("updated_at", "Unknown"),
                        "message_count": len(data.get("messages", [])),
                        "metadata": data.get("metadata", {})
                    })
            except Exception:
                continue

        # 按更新时间倒序排序
        sessions.sort(key=lambda x: x.get("updated_at", ""), reverse=True)
        return sessions

    def delete_session(self, name: str) -> bool:
        """
        删除会话

        Args:
            name: 会话名称

        Returns:
            是否成功删除
        """
        session_file = self.session_dir / f"{name}.json"

        if session_file.exists():
            session_file.unlink()
            return True
        return False

    def clear_session(self, name: str) -> bool:
        """
        清空会话消息（保留会话但删除所有消息）

        Args:
            name: 会话名称

        Returns:
            是否成功清空
        """
        session = self.load_session(name)

        if session:
            metadata = session.get('metadata', {})
            self.save_session(name, [], metadata)
            return True
        return False

    def get_session_info(self, name: str) -> Optional[Dict]:
        """
        获取会话详细信息

        Args:
            name: 会话名称

        Returns:
            会话信息字典
        """
        session = self.load_session(name)

        if session:
            return {
                "name": session.get("name"),
                "created_at": session.get("created_at"),
                "updated_at": session.get("updated_at"),
                "message_count": len(session.get("messages", [])),
                "metadata": session.get("metadata", {}),
                "messages": session.get("messages", [])
            }
        return None


# 使用示例
if __name__ == "__main__":
    # 创建会话管理器
    sm = SessionManager()

    # 创建新会话
    sm.append_message("test_chat", "user", "你好，帮我写篇文章")
    sm.append_message("test_chat", "assistant", "好的，请告诉我主题")
    sm.append_message("test_chat", "user", "关于 AI 的文章")

    # 列出所有会话
    print("所有会话:")
    for session in sm.list_sessions():
        print(f"  {session['name']} - {session['message_count']} 条消息")

    # 获取会话消息
    messages = sm.get_messages("test_chat")
    print(f"\n会话消息数: {len(messages)}")

    # 删除会话
    # sm.delete_session("test_chat")
