"""
CLI 增强功能模块 - CLI Enhancements
提供命令行界面的辅助功能，如列表显示、工作流管理等
"""

import os
import json
import yaml
from pathlib import Path
from typing import Dict, List, Optional

from session_manager import SessionManager
from context_manager import ContextManager


class CLIHelper:
    """CLI 辅助工具类"""

    def __init__(self):
        """初始化 CLI 辅助工具"""
        self.project_root = Path(__file__).parent
        self.config_dir = self.project_root / 'config'
        self.patterns_dir = self.project_root / 'patterns'
        self.contexts_dir = self.project_root / 'contexts'

        self.session_manager = SessionManager()
        self.context_manager = ContextManager()

    def list_workflows(self) -> None:
        """列出所有可用的工作流"""
        workflows = []

        if not self.config_dir.exists():
            print("❌ 配置目录不存在")
            return

        for config_file in self.config_dir.glob("*.yaml"):
            workflow_name = config_file.stem

            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = yaml.safe_load(f)

                # 提取工作流描述
                description = self._extract_workflow_description(config)

                workflows.append({
                    'name': workflow_name,
                    'description': description,
                    'file': str(config_file)
                })
            except Exception as e:
                print(f"⚠️  读取工作流 {workflow_name} 失败: {e}")

        # 按名称排序
        workflows.sort(key=lambda x: x['name'])

        print("\n📚 可用工作流:")
        print("=" * 80)

        for workflow in workflows:
            print(f"\n🔧 {workflow['name']}")
            print(f"   📝 {workflow['description']}")
            print(f"   📁 {workflow['file']}")

        print(f"\n📊 总计: {len(workflows)} 个工作流")

    def show_workflow(self, workflow_name: str) -> None:
        """显示特定工作流的详细配置"""
        config_file = self.config_dir / f"{workflow_name}.yaml"

        if not config_file.exists():
            print(f"❌ 工作流 '{workflow_name}' 不存在")
            return

        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)

            print(f"\n🔧 工作流: {workflow_name}")
            print("=" * 60)

            # 显示配置详情
            print("\n📋 配置详情:")
            print(json.dumps(config, indent=2, ensure_ascii=False))

            # 检查对应的 Pattern 是否存在
            pattern_dir = self.patterns_dir / workflow_name
            if pattern_dir.exists():
                system_file = pattern_dir / 'system.md'
                if system_file.exists():
                    print(f"\n✅ Pattern 存在: {system_file}")
                else:
                    print(f"\n⚠️  Pattern 目录存在但缺少 system.md")
            else:
                print(f"\n❌ Pattern 目录不存在: {pattern_dir}")

        except Exception as e:
            print(f"❌ 读取工作流配置失败: {e}")

    def list_contexts(self) -> None:
        """列出所有可用的上下文模板"""
        contexts = self.context_manager.list_contexts()

        print("\n🎭 可用上下文模板:")
        print("=" * 60)

        if not contexts:
            print("❌ 没有找到上下文模板")
            return

        for ctx in contexts:
            print(f"\n📄 {ctx['name']}")
            print(f"   📝 {ctx['description']}")
            print(f"   📁 {ctx['file']}")

        print(f"\n📊 总计: {len(contexts)} 个上下文模板")

    def list_sessions(self) -> None:
        """列出所有会话"""
        sessions = self.session_manager.list_sessions()

        print("\n💬 所有会话:")
        print("=" * 60)

        if not sessions:
            print("❌ 没有找到会话")
            return

        for session in sessions:
            print(f"\n🗣️  {session['name']}")
            print(f"   📅 创建时间: {session['created_at']}")
            print(f"   📅 更新时间: {session['updated_at']}")
            print(f"   💬 消息数量: {session['message_count']} 条")

        print(f"\n📊 总计: {len(sessions)} 个会话")

    def show_session(self, session_name: str) -> None:
        """显示会话详情"""
        session_info = self.session_manager.get_session_info(session_name)

        if not session_info:
            print(f"❌ 会话 '{session_name}' 不存在")
            return

        print(f"\n🗣️  会话: {session_name}")
        print("=" * 60)

        print(f"\n📅 创建时间: {session_info['created_at']}")
        print(f"📅 更新时间: {session_info['updated_at']}")
        print(f"💬 消息数量: {session_info['message_count']} 条")

        if session_info['metadata']:
            print(f"\n📋 元数据:")
            print(json.dumps(session_info['metadata'], indent=2, ensure_ascii=False))

        print(f"\n💭 对话历史:")
        for i, message in enumerate(session_info['messages'], 1):
            role_emoji = "👤" if message['role'] == 'user' else "🤖"
            print(f"\n{role_emoji} {message['role'].upper()} ({i}):")
            content = message['content'][:200] + "..." if len(message['content']) > 200 else message['content']
            print(f"   {content}")

    def list_patterns(self) -> None:
        """列出所有可用的 Pattern"""
        patterns = []

        if not self.patterns_dir.exists():
            print("❌ Pattern 目录不存在")
            return

        for pattern_dir in self.patterns_dir.iterdir():
            if pattern_dir.is_dir():
                system_file = pattern_dir / 'system.md'
                if system_file.exists():
                    try:
                        with open(system_file, 'r', encoding='utf-8') as f:
                            content = f.read()

                        # 提取 Pattern 描述（第一行或标题）
                        description = self._extract_pattern_description(content)

                        patterns.append({
                            'name': pattern_dir.name,
                            'description': description,
                            'file': str(system_file)
                        })
                    except Exception as e:
                        print(f"⚠️  读取 Pattern {pattern_dir.name} 失败: {e}")

        # 按名称排序
        patterns.sort(key=lambda x: x['name'])

        print("\n📝 可用 Pattern:")
        print("=" * 80)

        for pattern in patterns:
            print(f"\n🎯 {pattern['name']}")
            print(f"   📝 {pattern['description']}")
            print(f"   📁 {pattern['file']}")

        print(f"\n📊 总计: {len(patterns)} 个 Pattern")

    def _extract_workflow_description(self, config: Dict) -> str:
        """从工作流配置中提取描述"""
        if not config or 'strategies' not in config:
            return "无描述"

        # 尝试从第一个策略中提取信息
        first_strategy = config['strategies'][0] if config['strategies'] else {}

        if 'model' in first_strategy:
            model = first_strategy['model']
            prompt_name = first_strategy.get('prompt_name', '未知')
            return f"使用 {model} 模型，基于 {prompt_name} 模式"
        elif 'tool_name' in first_strategy:
            return f"使用工具: {first_strategy['tool_name']}"
        else:
            return "配置信息不完整"

    def _extract_pattern_description(self, content: str) -> str:
        """从 Pattern 内容中提取描述"""
        lines = content.split('\n')

        # 查找 IDENTITY and PURPOSE 部分
        for i, line in enumerate(lines):
            if 'IDENTITY and PURPOSE' in line:
                # 取下一行作为描述
                if i + 1 < len(lines):
                    desc = lines[i + 1].strip()
                    if desc and not desc.startswith('#'):
                        return desc[:100] + "..." if len(desc) > 100 else desc

        # 如果没有找到，取第一行非注释内容
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                return line[:100] + "..." if len(line) > 100 else line

        return "无描述"


# 使用示例
if __name__ == "__main__":
    cli = CLIHelper()

    print("🔧 CLI 增强功能测试")
    print("=" * 60)

    # 测试工作流列表
    cli.list_workflows()

    print("\n" + "=" * 60)

    # 测试 Pattern 列表
    cli.list_patterns()

    print("\n" + "=" * 60)

    # 测试上下文列表
    cli.list_contexts()