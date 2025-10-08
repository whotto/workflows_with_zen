"""
上下文管理模块 - Context Manager
用于管理可重用的角色设定、背景知识等上下文信息
"""

import os
from pathlib import Path
from typing import Dict, List, Optional


class ContextManager:
    """上下文管理器 - 管理可重用的 Context"""

    def __init__(self, context_dir: str = "contexts"):
        """
        初始化上下文管理器

        Args:
            context_dir: Context 文件目录，默认为项目根目录的 contexts/
        """
        # 获取项目根目录
        current_file = Path(__file__)
        project_root = current_file.parent

        self.context_dir = project_root / context_dir
        self.context_dir.mkdir(parents=True, exist_ok=True)

    def load_context(self, name: str) -> str:
        """
        加载指定的 Context

        Args:
            name: Context 名称（不含 .md 后缀）

        Returns:
            Context 内容字符串，如果不存在返回空字符串
        """
        context_file = self.context_dir / f"{name}.md"

        if not context_file.exists():
            print(f"Warning: Context '{name}' not found at {context_file}")
            return ""

        with open(context_file, 'r', encoding='utf-8') as f:
            return f.read()

    def list_contexts(self) -> List[Dict[str, str]]:
        """
        列出所有可用的 Contexts

        Returns:
            Context 信息列表 [{"name": "...", "description": "..."}, ...]
        """
        contexts = []

        for context_file in self.context_dir.glob("*.md"):
            name = context_file.stem
            description = self._extract_description(context_file)

            contexts.append({
                "name": name,
                "description": description,
                "file": str(context_file)
            })

        # 按名称排序
        contexts.sort(key=lambda x: x['name'])
        return contexts

    def _extract_description(self, file_path: Path) -> str:
        """
        从 Context 文件中提取描述（第一行或第一段）

        Args:
            file_path: Context 文件路径

        Returns:
            描述文本
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()

                # 尝试找到第一个非空行作为描述
                for line in lines:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        # 限制长度
                        return line[:100] + "..." if len(line) > 100 else line

                return "No description available"
        except Exception:
            return "Error reading description"

    def create_context(self, name: str, content: str) -> Path:
        """
        创建新的 Context 文件

        Args:
            name: Context 名称
            content: Context 内容

        Returns:
            创建的文件路径
        """
        context_file = self.context_dir / f"{name}.md"

        with open(context_file, 'w', encoding='utf-8') as f:
            f.write(content)

        return context_file

    def get_context_info(self, name: str) -> Optional[Dict]:
        """
        获取 Context 的详细信息

        Args:
            name: Context 名称

        Returns:
            Context 信息字典，包含名称、内容、文件路径等
        """
        context_file = self.context_dir / f"{name}.md"

        if not context_file.exists():
            return None

        content = context_file.read_text(encoding='utf-8')

        return {
            "name": name,
            "file": str(context_file),
            "content": content,
            "description": self._extract_description(context_file),
            "size": len(content)
        }


# 使用示例
if __name__ == "__main__":
    cm = ContextManager()

    # 列出所有 Contexts
    print("可用的 Contexts:")
    for ctx in cm.list_contexts():
        print(f"  - {ctx['name']}: {ctx['description']}")

    # 加载特定 Context
    if cm.list_contexts():
        first_context = cm.list_contexts()[0]['name']
        content = cm.load_context(first_context)
        print(f"\n{first_context} 的内容:")
        print(content[:200] + "..." if len(content) > 200 else content)
