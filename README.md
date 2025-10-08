<div align="center">

# 🌊 Workflows with Zen

### AI 文本处理工作流框架

*在禅意中探索 AI 的无限可能*

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Version](https://img.shields.io/badge/Version-0.1.1-green.svg)](https://github.com/whotto/workflows_with_zen)
[![License](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)
[![GitHub](https://img.shields.io/badge/GitHub-whotto-black.svg)](https://github.com/whotto)

[功能介绍](#-功能介绍) • [快速开始](#-快速开始) • [使用指南](#-使用指南) • [工作流](#-内置工作流40) • [应用场景](#-应用场景) • [联系方式](#-联系方式)

</div>

---

## 📖 项目简介

**Workflows with Zen** 是一个简洁而强大的 AI 工作流框架，基于 YAML 配置的模块化文本处理系统。它将复杂的 AI 能力封装成 40+ 个开箱即用的工作流，让每个人都能轻松驾驭最新的 AI 模型。

### 🎯 核心理念

- **简洁即力量** - 去除冗余，保留精华
- **禅意表达** - 将技术转化为优雅易懂的语言
- **开箱即用** - 无需编程，配置即可使用
- **持续进化** - 紧跟最新 AI 模型和技术

### 📊 版本信息

- **当前版本**: v0.1.1
- **发布日期**: 2025-10-08
- **Python 版本**: 3.11+
- **支持平台**: macOS / Linux / Windows

---

## ✨ 功能介绍

### 核心特性

- 🎯 **40+ 专业工作流** - 覆盖翻译、总结、分析、创作等多种场景
- 🚀 **最新 AI 模型** - 集成 Claude Sonnet 4.5、GPT-5 系列等 2025 年最新模型
- 🎨 **Zen 风格写作** - 禅意转换，将技术内容转化为优雅表达
- 💻 **双重界面** - 简洁的 Web 界面 + 强大的命令行工具
- 🔧 **高度灵活** - 基于 YAML 配置，无需编程即可自定义
- 📚 **Fabric 风格** - 借鉴 Fabric 项目的 Pattern 设计理念
- 🔍 **智能搜索** - 集成 EXA 搜索，支持实时信息检索
- 💾 **会话管理** - 支持多轮对话和上下文管理
- 🎭 **风格模板** - 预设多种写作风格（学术、技术、创意等）
- 🌐 **多语言支持** - 完美支持中英文输入输出

### 技术亮点

- ⚡ **智能成本优化** - 根据任务复杂度自动选择最优模型
- 🔄 **三轮优化翻译** - 初译 → 评估 → 优化，确保翻译质量
- 🧹 **去 AI 味润色** - 让 AI 生成的文字更自然、更有人情味
- 📊 **结构化输出** - 支持 Markdown、JSON、TXT 多种格式
- 🎯 **精准提取** - 从长文本中提取核心洞察和关键信息
- 🔗 **工作流编排** - 支持多步骤串联，构建复杂处理流程

---

## 🎬 应用场景

### 📝 内容创作者

- **博客写作** - 从草稿到成稿，一键生成优质博客
- **文章润色** - 去除 AI 味，让文字更自然
- **风格转换** - 技术文档转 Zen 风格，深入浅出
- **多语言翻译** - 三轮优化，确保翻译质量

### 🎓 学术研究者

- **文献综述** - 快速提取论文核心观点
- **知识提取** - 从大量文献中提炼关键信息
- **思维导图** - 自动生成结构化知识图谱
- **学术写作** - 使用学术风格模板辅助写作

### 💼 职场人士

- **会议纪要** - 音频转录后自动整理要点
- **报告生成** - 从数据到洞察，快速成文
- **邮件润色** - 让商务邮件更专业
- **演讲稿创作** - 生成结构清晰的演讲内容

### 👨‍💻 开发者

- **代码解释** - 理解复杂代码逻辑
- **技术文档** - 将代码转换为易懂的文档
- **教程创作** - 生成图文并茂的技术教程
- **API 文档** - 自动生成规范的接口文档

### 📚 知识管理

- **读书笔记** - 提取书籍核心思想
- **知识卡片** - 生成 Anki 闪卡
- **阅读计划** - 制定系统的学习路径
- **问题提取** - 从内容中提炼思考问题

---

## 🔄 创作流程图概览

```mermaid
graph TB
    Start[📄 输入内容] --> Choice{选择工作流}

    Choice -->|提取类| Extract[💎 提取智慧/洞察/要点]
    Choice -->|总结类| Summary[📋 智能总结/微型摘要]
    Choice -->|翻译类| Translate[🌐 三轮优化翻译]
    Choice -->|创作类| Create[✍️ 写作/润色/风格转换]
    Choice -->|分析类| Analyze[🔍 分析论断/评估内容]
    Choice -->|结构化| Structure[🏗️ 思维导图/大纲]

    Extract --> Process[⚙️ AI 处理]
    Summary --> Process
    Translate --> Process
    Create --> Process
    Analyze --> Process
    Structure --> Process

    Process --> Model{选择模型}
    Model -->|简单任务| Nano[GPT-5 Nano<br/>$0.05/$0.4]
    Model -->|中等任务| Mini[GPT-5 Mini<br/>$0.25/$2]
    Model -->|创意任务| GPT5[GPT-5<br/>$1.25/$10]
    Model -->|复杂推理| Claude[Claude Sonnet 4.5<br/>$3/$15]

    Nano --> Output[📤 输出结果]
    Mini --> Output
    GPT5 --> Output
    Claude --> Output

    Output --> Format{输出格式}
    Format -->|Markdown| MD[📝 .md 文件]
    Format -->|JSON| JSON[📊 .json 文件]
    Format -->|Text| TXT[📄 .txt 文件]

    MD --> End[✅ 完成]
    JSON --> End
    TXT --> End

    style Start fill:#4CAF50,stroke:#2E7D32,color:#fff
    style End fill:#4CAF50,stroke:#2E7D32,color:#fff
    style Process fill:#2196F3,stroke:#1565C0,color:#fff
    style Nano fill:#FFC107,stroke:#F57C00,color:#000
    style Mini fill:#FF9800,stroke:#E65100,color:#fff
    style GPT5 fill:#FF5722,stroke:#BF360C,color:#fff
    style Claude fill:#9C27B0,stroke:#4A148C,color:#fff
```

### 工作流程说明

1. **输入内容** - 支持文件、剪贴板、管道输入
2. **选择工作流** - 40+ 预设工作流，覆盖各种场景
3. **AI 处理** - 根据任务自动选择最优模型
4. **输出结果** - 支持多种格式，自动保存和复制

---

## 🚀 快速开始

### 系统要求

- **Python**: 3.11 或更高版本
- **操作系统**: macOS / Linux / Windows
- **内存**: 建议 4GB 以上
- **网络**: 需要访问 OpenRouter/OpenAI API

### 🛠️ 使用工具及链接

本项目基于以下优秀的开源工具和服务构建：

#### 核心框架
- **[LiteLLM](https://github.com/BerriAI/litellm)** - 统一的 LLM API 接口
- **[LangChain](https://github.com/langchain-ai/langchain)** - LLM 应用开发框架
- **[Streamlit](https://streamlit.io/)** - 快速构建 Web 界面

#### AI 模型服务
- **[OpenRouter](https://openrouter.ai/)** - 统一访问多个 AI 模型（推荐）
- **[OpenAI](https://platform.openai.com/)** - GPT 系列模型
- **[Anthropic](https://www.anthropic.com/)** - Claude 系列模型

#### 搜索服务
- **[EXA](https://exa.ai/)** - 智能搜索 API

#### 设计灵感
- **[Fabric](https://github.com/danielmiessler/fabric)** - Pattern 设计理念来源

---

### 安装步骤

#### 方法一：使用虚拟环境（推荐）

```bash
# 1. 克隆项目
git clone https://github.com/whotto/workflows_with_zen.git
cd workflows_with_zen

# 2. Linux 用户需要先安装系统依赖（重要！）
# Ubuntu/Debian:
sudo apt-get install xclip
# Fedora/RHEL:
sudo dnf install xclip
# Arch:
sudo pacman -S xclip

# 3. 创建虚拟环境
python3 -m venv .venv

# 4. 激活虚拟环境
# macOS/Linux:
source .venv/bin/activate
# Windows:
.venv\Scripts\activate

# 5. 安装依赖
pip install -r requirements.txt

# 6. 配置 API 密钥（见下方）
```

> 📖 **详细安装指南**: 遇到问题？查看 [INSTALL.md](INSTALL.md) 获取针对不同操作系统的详细说明。

#### 方法二：使用 Poetry

```bash
# 1. 安装 Poetry（如果未安装）
curl -sSL https://install.python-poetry.org | python3 -

# 2. 克隆项目
git clone https://github.com/whotto/workflows_with_zen.git
cd workflows_with_zen

# 3. 安装依赖
poetry install

# 4. 配置 API 密钥（见下方）
```

### 配置 API 密钥

创建 `.env` 文件并添加你的 API 密钥：

```bash
# OpenRouter API Key（必需，用于访问各种 AI 模型）
OPENROUTER_API_KEY=your_openrouter_api_key_here

# EXA API Key（可选，用于智能搜索功能）
EXA_API_KEY=your_exa_api_key_here

# OpenAI API Key（可选，如果直接使用 OpenAI）
OPENAI_API_KEY=your_openai_api_key_here
```

**获取 API 密钥**：
- OpenRouter: https://openrouter.ai/ （推荐，一个密钥访问多个模型）
- EXA: https://exa.ai/
- OpenAI: https://platform.openai.com/

---

## 📖 使用指南

### Web 界面（推荐新手）

启动 Web 界面：

```bash
# 使用虚拟环境
source .venv/bin/activate  # macOS/Linux
python -m streamlit run app_web.py

# 使用 Poetry
poetry run streamlit run app_web.py
```

浏览器访问：http://localhost:8501

**Web 界面功能**：
- 📝 文本处理：粘贴文本或上传文件
- 🔄 工作流选择：40+ 内置工作流
- 💬 会话管理：多轮对话和历史记录
- 🎨 风格模板：预设写作风格
- ⚙️ API 配置：界面内直接配置密钥

### 命令行（适合高级用户）

基本用法：

```bash
# 使用虚拟环境
source .venv/bin/activate  # macOS/Linux
python app.py input.txt --workflow extract_wisdom

# 使用 Poetry
poetry run python app.py input.txt --workflow extract_wisdom
```

常用命令：

```bash
# 查看所有可用工作流
python app.py --list-workflows

# 查看特定工作流配置
python app.py --show-workflow extract_wisdom

# 使用会话管理（多轮对话）
python app.py input.txt --workflow improve_writing --session my_session

# 查看会话历史
python app.py --list-sessions
python app.py --show-session my_session

# 指定输出格式
python app.py input.txt --workflow summarize --output_format json

# 启用详细日志
python app.py input.txt --workflow text_polish --verbose
```

---

## 📚 内置工作流（40+）

### 💎 提取类（8个）

| 工作流 | 功能 | 模型 |
|--------|------|------|
| `extract_wisdom` | 提取智慧精华 | GPT-5 Mini |
| `extract_article_wisdom` | 提取文章智慧 | GPT-5 Nano |
| `extract_insights` | 提取洞察 | GPT-5 Mini |
| `extract_key_points` | 提取关键点 | GPT-5 Nano |
| `extract_book_ideas` | 提取书籍想法 | GPT-5 Nano |
| `extract_book_recommendations` | 提取书籍推荐 | GPT-5 Nano |
| `extract_business_ideas` | 提取商业想法 | GPT-5 Nano |
| `extract_questions` | 提取问题 | GPT-5 Nano |

### 📋 总结类（3个）

| 工作流 | 功能 | 模型 |
|--------|------|------|
| `summarize` | 智能总结 | GPT-5 Nano |
| `create_micro_summary` | 微型摘要 | GPT-5 Nano |
| `create_5_sentence_summary` | 5句话摘要 | GPT-5 Nano |

### 🌐 翻译类（2个）

| 工作流 | 功能 | 模型 |
|--------|------|------|
| `translation_to_cn` | 翻译为中文（三轮优化） | GPT-5 Mini |
| `translation_to_eng` | 翻译为英文（三轮优化） | GPT-5 Mini |

### ✍️ 创意写作类（5个）

| 工作流 | 功能 | 模型 |
|--------|------|------|
| `write_essay` | 写文章 | GPT-5 |
| `create_keynote` | 创建演讲稿 | GPT-5 |
| `improve_writing` | 改善写作 | GPT-4o |
| `text_polish` | 文本润色 | GPT-4o |
| `convert_zen_style` | 转换 Zen 风格 | GPT-5 |

### 🔍 分析推理类（3个）

| 工作流 | 功能 | 模型 |
|--------|------|------|
| `analyze_claims` | 分析论断 | Claude Sonnet 4.5 |
| `rate_content` | 评估内容 | Claude Sonnet 4.5 |
| `compare_and_contrast` | 对比分析 | Claude Sonnet 4.5 |

### 🏗️ 结构化生成（4个）

| 工作流 | 功能 | 模型 |
|--------|------|------|
| `get_mindmap` | 生成思维导图 | Claude Sonnet 4.5 |
| `get_outline_detail` | 生成详细大纲 | Claude Sonnet 4.5 |
| `create_quiz` | 创建测验 | GPT-5 Mini |
| `create_reading_plan` | 创建阅读计划 | GPT-5 Mini |

### 🔧 工具类（5个）

| 工作流 | 功能 | 模型 |
|--------|------|------|
| `clean_text` | 清理文本 | GPT-5 Nano |
| `add_punctuation_paragraphs` | 添加标点段落 | GPT-5 Nano |
| `check_agreement` | 检查一致性 | GPT-5 Nano |
| `explain_terms` | 解释术语 | GPT-5 Nano |
| `to_flashcards` | 转换闪卡 | GPT-5 Nano |

### 💻 代码类（1个）

| 工作流 | 功能 | 模型 |
|--------|------|------|
| `explain_code` | 解释代码 | Claude Sonnet 4.5 |

### 🎯 专用类（2个）

| 工作流 | 功能 | 模型 |
|--------|------|------|
| `improve_prompt` | 改进提示词 | Claude Sonnet 4.5 |
| `create_tutorial_enhanced` | 创建完善教程 | Claude Sonnet 4.5 |

### 📝 写作处理类（7个）

包含博客生成、文章整理、音频转录等专业工作流，详见 Web 界面。

---

## 🎯 核心概念

### 工作流配置（YAML）

每个工作流由 YAML 文件定义，位于 `config/` 目录：

```yaml
strategies:
  - model: openrouter/anthropic/claude-sonnet-4.5
    prompt_name: extract_wisdom
    params:
      temperature: 0.3
    input_format: '{{text}}'
    output_name: wisdom_extracted
```

**关键字段**：
- `model`: 使用的 AI 模型
- `prompt_name`: 对应的 Pattern 名称
- `temperature`: 创意度（0-1）
- `input_format`: 输入模板
- `output_name`: 输出变量名

### Pattern 系统（提示词模板）

每个 Pattern 是一个 Markdown 文件，位于 `patterns/` 目录：

```
patterns/
├── extract_wisdom/
│   └── system.md          # 提取智慧的提示词
├── convert_zen_style/
│   └── system.md          # Zen 风格转换
└── create_tutorial_enhanced/
    └── system.md          # 教程创作
```

**Pattern 结构**（Fabric 风格）：

```markdown
# IDENTITY and PURPOSE
你是一位...

# CORE PRINCIPLES
**原则1**
- 说明

# OUTPUT SECTIONS
## 输出部分1
## 输出部分2

# OUTPUT INSTRUCTIONS
- 要求1
- 要求2

# INPUT
INPUT:
```

### 占位符系统

- `{{variable}}` - 需要分块处理（适合长文本）
- `<<variable>>` - 完整内容，不分块
- `((variable))` - 按 Markdown 层级分块
- `{{memory_xxx}}` - 引用 memory/ 目录下的文件

### 会话管理

支持多轮对话：

```bash
# 创建会话
python app.py input.txt --workflow improve_writing --session my_writing

# 继续会话
python app.py more_input.txt --workflow improve_writing --session my_writing

# 查看会话历史
python app.py --show-session my_writing

# 删除会话
python app.py --delete-session my_writing
```

### 上下文模板

预设多种写作风格，位于 `contexts/` 目录：

- `academic_writer.md` - 学术写作
- `casual_blogger.md` - 轻松博客
- `technical_writer.md` - 技术文档
- `creative_writer.md` - 创意写作
- `data_analyst.md` - 数据分析

使用方法：

```bash
python app.py input.txt --workflow write_essay --context academic_writer
```

---

## 🛠️ 创建自定义工作流

### 步骤 1：创建 Pattern

在 `patterns/your_workflow/` 目录创建 `system.md`：

```markdown
# IDENTITY and PURPOSE

你是一位专业的文本分析师，擅长...

# CORE PRINCIPLES

**准确性第一**
- 确保分析准确无误

**简洁明了**
- 用简洁语言表达复杂观点

# OUTPUT SECTIONS

## 核心观点
[列出3-5个核心观点]

## 详细分析
[深度分析]

# OUTPUT INSTRUCTIONS

- 用中文输出
- 使用 markdown 格式
- 保持客观中立

# INPUT

INPUT:
```

### 步骤 2：创建配置文件

在 `config/` 目录创建 `your_workflow.yaml`：

```yaml
strategies:
  - model: openrouter/anthropic/claude-sonnet-4.5
    prompt_name: your_workflow
    params:
      temperature: 0.4
    input_format: '{{text}}'
    output_name: analysis_result
```

### 步骤 3：添加到 Web 界面

编辑 `app_web.py`，在 `get_workflow_display_names()` 函数中添加：

```python
'your_workflow': '🎯 你的工作流',
```

### 步骤 4：测试运行

```bash
# 命令行测试
python app.py test.txt --workflow your_workflow

# Web 界面测试
python -m streamlit run app_web.py
```

---

## 📊 项目结构

```
workflows_with_zen/
├── app.py                          # 命令行入口
├── app_web.py                      # Web 界面入口
├── session_manager.py              # 会话管理
├── context_manager.py              # 上下文管理
├── cli_enhancements.py             # CLI 增强功能
├── .env                            # API 密钥配置
├── requirements.txt                # 依赖列表
├── pyproject.toml                  # Poetry 配置
│
├── config/                         # 工作流配置文件（40+ YAML 文件）
│   ├── extract_wisdom.yaml
│   ├── translation_to_cn.yaml
│   ├── convert_zen_style.yaml
│   └── ...
│
├── patterns/                       # Pattern 模板（40+ 提示词）
│   ├── extract_wisdom/
│   │   └── system.md
│   ├── convert_zen_style/
│   │   └── system.md
│   └── ...
│
├── contexts/                       # 上下文模板
│   ├── academic_writer.md
│   ├── casual_blogger.md
│   └── ...
│
├── memory/                         # 可重用内容片段
│   ├── vocab.md
│   ├── blog_example.md
│   └── ...
│
├── sessions/                       # 会话历史（自动生成）
│   └── [session_name]/
│
└── logs/                           # 运行日志（自动生成）
    └── runs/
```

---

## 💡 使用示例

### 示例 1：提取智慧精华

```bash
# 从文章中提取核心洞察
python app.py article.txt --workflow extract_wisdom

# 输出包含：
# - 核心洞察（3-5条）
# - 关键观点（5-10条）
# - 金句摘录（3-5条）
# - 实用建议（3-5条）
```

### 示例 2：三轮优化翻译

```bash
# 高质量中英翻译
python app.py english_text.txt --workflow translation_to_cn

# 工作流程：
# 1. 初始翻译
# 2. 质量评估和改进建议
# 3. 基于反馈的优化翻译
```

### 示例 3：Zen 风格转换

```bash
# 将技术文档转换为优雅易懂的表达
python app.py technical_doc.txt --workflow convert_zen_style

# 特点：
# - 简洁即力量，去除冗余
# - 具象化类比，深入浅出
# - 对话式表达，引导思考
# - 禅意留白，给读者空间
```

### 示例 4：创建完善教程

```bash
# 将原始内容升级为图文教程
python app.py draft.txt --workflow create_tutorial_enhanced

# 输出：
# - 章节结构规划
# - 逐章节完善内容
# - 配图需求标注
# - 实践建议（可直接抄作业）
```

### 示例 5：多轮对话改进写作

```bash
# 第一轮
python app.py draft1.txt --workflow improve_writing --session my_article

# 第二轮（基于上下文继续改进）
python app.py draft2.txt --workflow improve_writing --session my_article

# 查看完整历史
python app.py --show-session my_article
```

---

## 🎨 特色功能

### Zen 风格写作

借鉴禅宗思想，将复杂内容转化为简洁优雅的表力量：去除冗余，保留精华
- ✅ 具象化思维：用生动类比阐释抽象
- ✅ 对话式沟通：像朋友聊天一样表达
- ✅ 禅意留白：适度停顿，引导思考

### 文本润色（去 AI 味）

专业润色功能，让 AI 生成的文字更自然：

- ❌ 去除"随着...的发展"等 AI 常用句式
- ❌ 避免"首先、其次、最后"等机械表达
- ✅ 注入真实情感和个人观点
- ✅ 使用口语化但优雅的表达
- ✅ 保留适度"不完美"，增加真实感

### 三轮优化翻译

多轮迭代的高质量翻译：

1. **初始翻译**：准确传达原文意思
2. **质量评估**：找出翻译不足和改进空间
3. **优化翻译**：基于反馈生成最终译文

### 智能搜索集成

集成 EXA 搜索引擎：

- 实时获取最新信息
- 支持新闻、推文等多种来源
- 自动整合搜索结果到工作流

---

## 🚀 性能优化

### 模型选择策略

本项目采用**成本优化 + 质量保证**策略：

| 任务类型 | 推荐模型 | 成本 | 理由 |
|---------|---------|------|------|
| 简单提取/工具 | GPT-5 Nano | $0.05/$0.4 | 超低成本，400K context |
| 中等推理/翻译 | GPT-5 Mini | $0.25/$2 | 性价比王，推理能力强 |
| 创意写作 | GPT-5 | $1.25/$10 | 最新最强，创意优秀 |
| 复杂推理/代码 | Claude Sonnet 4.5 | $3/$15 | 最强推理，1M context |

### 成本优化

- 简单任务使用 GPT-5 Nano，成本降低 **70%**
- 智能分块处理，避免浪费 tokens
- 会话管理复用上下文

---

## ❓ 常见问题

### Q: 需要哪些 API 密钥？

A: **OpenRouter API Key 是必需的**，可以通过一个密钥访问多个模型。EXA 和 OpenAI 密钥可选。

### Q: 如何获取 OpenRouter API Key？

A: 访问 https://openrouter.ai/ 注册账号，在 Keys 页面创建密钥。新用户通常有免费额度。

### Q: 为什么选择 OpenRouter？

A: OpenRouter 提供统一接口访问多个 AI 模型（Claude、GPT、Gemini 等），价格透明，按使用付费。

### Q: 虚拟环境和 Poetry 有什么区别？

A: 虚拟环境是 Python 内置的依赖隔离方案，Poetry 是更现代的包管理工具。推荐新手使用虚拟环境，开发者使用 Poetry。

### Q: 如何查看运行日志？

A: 日志保存在 `logs/runs/` 目录，每次运行都会创建时间戳文件夹。

### Q: 工作流运行失败怎么办？

A:
1. 检查 API 密钥是否正确
2. 查看 `logs/` 目录中的错误日志
3. 使用 `--verbose` 参数查看详细信息
4. 确认网络连接正常

### Q: 可以离线使用吗？

A: 不可以，所有工作流都需要调用在线 API。

### Q: 支持中文输入吗？

A: 完全支持中文输入输出，大部分工作流都针对中文优化。

---

## 🤝 贡献指南

欢迎贡献新的工作流和 Pattern！

### 贡献步骤

1. Fork 本项目
2. 创建特性分支：`git checkout -b feature/your-workflow`
3. 提交更改：`git commit -am 'Add new workflow'`
4. 推送分支：`git push origin feature/your-workflow`
5. 创建 Pull Request

### 贡献内容

- 🆕 新的工作流和 Pattern
- 🐛 Bug 修复
- 📚 文档改进
- 🎨 界面优化
- 💡 功能建议

---

## 📄 许可证

本项目采用 MIT 许可证，详见 [LICENSE](LICENSE) 文件。

---

## 🙏 致谢

- [Fabric](https://github.com/danielmiessler/fabric) - Pattern 设计理念
- [OpenRouter](https://openrouter.ai/) - 统一 AI 模型接口
- [Streamlit](https://streamlit.io/) - Web 界面框架

---

## 🔗 相关资源

### 教程文档

- [基础操作教程](https://mp.weixin.qq.com/s/tHIbczDuVfNdbmJlN6Xs9A)
- [进阶学术用途](https://mp.weixin.qq.com/s/Xbfhh0w6-iNBpE7FExrRrA)

### 视频教程

- [macOS 安装视频](https://www.bilibili.com/video/BV1Gs1GY5EUE/)
- [Windows 安装视频](https://www.bilibili.com/video/BV18vS8YNEdw/)

### 技术文档

- [模型升级报告](FINAL_UPGRADE_REPORT.md)
- [工作流优化记录](WORKFLOWS_OPTIMIZATION_COMPLETED.md)

---

## 🔮 未来计划

### 近期计划（v0.2.0）

- [ ] **更多工作流** - 新增 20+ 专业工作流
- [ ] **本地模型支持** - 支持 Ollama 等本地模型
- [ ] **批量处理** - 支持文件夹批量处理
- [ ] **工作流市场** - 社区共享工作流平台
- [ ] **可视化编辑器** - 拖拽式工作流设计器

### 中期计划（v0.3.0）

- [ ] **插件系统** - 支持第三方插件扩展
- [ ] **API 服务** - 提供 RESTful API 接口
- [ ] **Docker 镜像** - 一键部署容器化版本
- [ ] **多用户支持** - 团队协作功能
- [ ] **数据分析** - 使用统计和成本分析

### 长期愿景

- [ ] **AI Agent 集成** - 支持自主决策的 AI 代理
- [ ] **知识库系统** - 构建个人/团队知识库
- [ ] **移动端应用** - iOS/Android 原生应用
- [ ] **企业版** - 私有部署和定制化服务

---

## 📬 联系方式

### 作者信息

- **作者**: 玄清
- **博客**: [https://yuedu.biz](https://yuedu.biz)
- **AI 工作流**: [https://huanwang.org](https://huanwang.org)
- **Email**: [grow8org@gmail.com](mailto:grow8org@gmail.com)
- **GitHub**: [@whotto](https://github.com/whotto)

### 项目链接

- **GitHub 仓库**: [https://github.com/whotto/workflows_with_zen](https://github.com/whotto/workflows_with_zen)
- **Issues**: [提交问题](https://github.com/whotto/workflows_with_zen/issues)
- **Discussions**: [参与讨论](https://github.com/whotto/workflows_with_zen/discussions)

### 社区支持

- 💬 **问题反馈** - 通过 GitHub Issues 提交 Bug 或建议
- 🤝 **参与贡献** - 欢迎提交 Pull Request
- 📖 **文档改进** - 帮助完善文档和教程
- ⭐ **Star 支持** - 如果觉得有用，请给个 Star

---

## 🙏 致谢

感谢以下项目和服务的支持：

- [Fabric](https://github.com/danielmiessler/fabric) - Pattern 设计理念的灵感来源
- [OpenRouter](https://openrouter.ai/) - 提供统一的 AI 模型接口
- [Streamlit](https://streamlit.io/) - 优秀的 Web 界面框架
- [LiteLLM](https://github.com/BerriAI/litellm) - 强大的 LLM 统一接口
- [LangChain](https://github.com/langchain-ai/langchain) - 完善的 LLM 应用框架

特别感谢所有使用和反馈的用户，你们的支持是项目持续改进的动力！

---

## 📄 许可证

本项目采用 MIT 许可证，详见 [LICENSE](LICENSE) 文件。

你可以自由地：
- ✅ 使用本项目进行商业或非商业用途
- ✅ 修改和分发本项目
- ✅ 在你的项目中使用本项目的代码

但需要：
- 📝 保留原作者的版权声明
- 📝 在衍生作品中包含许可证副本

---

<div align="center">

## ✨ 让 AI 文本处理变得简单而强大

**Workflows with Zen** - *在禅意中探索 AI 的无限可能*

---



</div>
