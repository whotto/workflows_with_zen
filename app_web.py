import streamlit as st
import subprocess
import tempfile
import os
from datetime import datetime
from dotenv import load_dotenv
import yaml

# 导入新模块
from session_manager import SessionManager
from context_manager import ContextManager

# Get the directory of the current script (必须在最前面定义)
current_dir = os.path.dirname(os.path.abspath(__file__))

# 页面配置
st.set_page_config(
    page_title="Workflows with Zen - AI 文本处理工作流",
    page_icon="☯️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 引入 Font Awesome 图标库
st.markdown("""
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
""", unsafe_allow_html=True)

# 加载CSS样式
def load_css():
    """加载外部CSS文件"""
    css_file = os.path.join(current_dir, 'static', 'styles.css')
    if os.path.exists(css_file):
        with open(css_file, 'r', encoding='utf-8') as f:
            return f.read()
    return ""

st.markdown(f"<style>{load_css()}</style>", unsafe_allow_html=True)

# Load environment variables
load_dotenv()

# 初始化管理器
session_manager = SessionManager()
context_manager = ContextManager()

def create_api_key_input(key_name, env_var_name):
    """创建API key输入框并处理其逻辑"""
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    env_value = ""
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                if line.strip().startswith(f"{env_var_name} ="):
                    env_value = line.split('=')[1].strip()
                    break

    api_key = st.text_input(
        f"{key_name} API密钥",
        value=env_value,
        type="password"
    )

    if api_key and api_key != env_value:
        if os.path.exists(env_path):
            with open(env_path, 'r') as f:
                lines = f.readlines()

            key_found = False
            for i, line in enumerate(lines):
                if line.strip().startswith(f"{env_var_name} ="):
                    lines[i] = f"{env_var_name} = {api_key}\n"
                    key_found = True
                    break

            if not key_found:
                lines.append(f"{env_var_name} = {api_key}\n")

            with open(env_path, 'w') as f:
                f.writelines(lines)
        else:
            with open(env_path, 'w') as f:
                f.write(f"{env_var_name} = {api_key}\n")

        os.environ[env_var_name] = api_key

    return api_key

def load_workflows():
    workflows = []
    config_dir = os.path.join(current_dir, 'config')
    for file in os.listdir(config_dir):
        if file.endswith('.yaml'):
            workflows.append(file.replace('.yaml', ''))
    return sorted(workflows)

def get_workflow_display_names():
    """获取工作流的中英文显示名称映射"""
    workflow_names = {
        # 原有工作流 - 基础处理
        'text_polish': '文本润色（去AI味）',
        'translation_to_cn': '英译中（三轮优化）',
        'translation_to_eng': '中译英（三轮优化）',
        'add_punctuation_paragraphs': '添加标点和段落',
        'clean_text': '清理文本格式',

        # 原有工作流 - 结构化生成
        'get_mindmap': '生成思维导图',
        'get_outline_detail': '生成详细大纲',

        # 原有工作流 - 音频转录处理
        'correct_and_blog': '纠错并博客化',
        'correct_audio_transcription': '纠正音频转录错误',

        # 原有工作流 - 风格转换
        'convert_zen_style': '转换为禅意风格',

        # 原有工作流 - 文章整理
        'organize_article': '整理文章结构',
        'organize_long_article': '整理长文章结构',

        # 原有工作流 - 搜索+创作
        'search_and_blog_outline': '搜索资料并生成博客大纲',
        'search_and_blog_outline_zen_style': '搜索资料生成禅意风格博客',
        'literature_review_exa_outline': '搜索文献并生成综述大纲',

        # 内容提取类
        'extract_wisdom': '提取智慧精华和洞察',
        'extract_article_wisdom': '提取文章核心智慧',
        'extract_insights': '提取深度洞察',
        'extract_key_points': '提取关键要点',
        'extract_book_ideas': '提取书籍核心思想',
        'extract_book_recommendations': '提取书籍推荐',
        'extract_business_ideas': '提取商业机会',
        'extract_questions': '提取关键问题',

        # 内容总结类
        'summarize': '智能总结（多层次）',
        'create_micro_summary': '生成微型摘要',
        'create_5_sentence_summary': '生成5句话摘要',

        # 创意写作类
        'write_essay': '撰写完整文章',
        'create_keynote': '创作演讲稿',
        'improve_writing': '改善写作质量',
        'create_tutorial_enhanced': '创建图文教程',

        # 分析评估类
        'analyze_claims': '分析论点真实性',
        'rate_content': '评估内容质量',
        'compare_and_contrast': '对比分析差异',
        'check_agreement': '检查内容一致性',

        # 学习辅助类
        'create_quiz': '生成测验题目',
        'create_reading_plan': '制定阅读计划',
        'to_flashcards': '转换为学习卡片',
        'explain_terms': '解释专业术语',

        # 代码相关
        'explain_code': '解释代码逻辑',

        # AI工具类
        'improve_prompt': '优化AI提示词',
    }
    return workflow_names

def get_context_display_names():
    """获取 Context 的显示名称"""
    return {
        'academic_writer': '学术写作',
        'casual_blogger': '轻松博客',
        'technical_writer': '技术文档',
        'creative_writer': '创意写作',
        'data_analyst': '数据分析',
    }

def load_config(workflow):
    config_path = os.path.join(current_dir, 'config', f'{workflow}.yaml')
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

def show_session_history(session_name):
    """显示会话历史"""
    info = session_manager.get_session_info(session_name)

    if info and info['messages']:
        st.markdown(f"### <i class='fas fa-history'></i> 会话历史: {session_name}", unsafe_allow_html=True)
        st.caption(f"创建时间: {info['created_at'][:19]} | 消息数: {info['message_count']}")

        for msg in info['messages']:
            role = msg.get('role', 'unknown')
            content = msg.get('content', '')
            timestamp = msg.get('timestamp', '')[:19] if msg.get('timestamp') else ''

            if role == 'user':
                st.markdown(f"""
                <div class="chat-message-user">
                    <strong><i class="fas fa-user"></i> 用户</strong> <small>{timestamp}</small>
                    <p>{content}</p>
                </div>
                """, unsafe_allow_html=True)
            elif role == 'assistant':
                st.markdown(f"""
                <div class="chat-message-assistant">
                    <strong><i class="fas fa-robot"></i> 助手</strong> <small>{timestamp}</small>
                    <p>{content[:500]}{'...' if len(content) > 500 else ''}</p>
                </div>
                """, unsafe_allow_html=True)

# ============ 主界面 ============

# 专业简洁的标题 - 阿里巴巴风格
st.markdown("""
<div class="main-title">
    <h1>智能工作流</h1>
    <p class="subtitle">AI-Powered Workflow Engine</p>
</div>
""", unsafe_allow_html=True)

# ============ 侧边栏 ============

with st.sidebar:
    # 侧边栏标题
    st.markdown("""
    <div style="text-align: center; padding: 0.8rem 0; margin-bottom: 1rem;">
        <h2 style="margin: 0; color: #FF6A00; font-size: 1.3rem;">
            <i class="fas fa-cog"></i> 设置
        </h2>
    </div>
    """, unsafe_allow_html=True)

    # API 密钥
    with st.expander('API 密钥配置', expanded=False):
        openrouter_api_key = create_api_key_input("OpenRouter", "OPENROUTER_API_KEY")
        st.caption("推荐使用")
        exa_api_key = create_api_key_input("EXA", "EXA_API_KEY")
        st.caption("可选")
        openai_api_key = create_api_key_input("OpenAI", "OPENAI_API_KEY")
        st.caption("可选")

    st.divider()

    # 会话管理
    st.markdown("### <i class='fas fa-comments'></i> 会话管理", unsafe_allow_html=True)
    st.caption("保留对话上下文")

    sessions_list = session_manager.list_sessions()
    session_options = ['新建会话'] + [s['name'] for s in sessions_list]

    selected_session_display = st.selectbox(
        '会话',
        session_options,
        help='选择已有会话或创建新会话',
        label_visibility="collapsed"
    )

    # 新建会话名称
    if selected_session_display == '新建会话':
        new_session_name = st.text_input(
            '会话名称',
            placeholder='输入会话名',
            label_visibility="collapsed"
        )
        selected_session = new_session_name if new_session_name else None
    else:
        selected_session = selected_session_display

    # 会话操作按钮
    if selected_session and selected_session != '新建会话':
        col1, col2 = st.columns(2)
        with col1:
            if st.button('查看历史', use_container_width=True):
                st.session_state.show_history = selected_session
        with col2:
            if st.button('删除', use_container_width=True):
                session_manager.delete_session(selected_session)
                st.success(f'已删除: {selected_session}')
                st.rerun()

    # 显示会话统计
    if sessions_list:
        st.caption(f'{len(sessions_list)} 个会话')

# ============ 多标签页 ============

tab1, tab2, tab3 = st.tabs(['文本处理', '会话历史', '使用说明'])

with tab1:
    # ===== Context 选择 =====
    st.markdown("### <i class='fas fa-palette'></i> 写作风格", unsafe_allow_html=True)

    contexts_list = context_manager.list_contexts()
    context_options = ['不使用'] + [c['name'] for c in contexts_list]
    context_display_names = get_context_display_names()

    selected_context = st.selectbox(
        'Context',
        context_options,
        format_func=lambda x: context_display_names.get(x, x) if x != '不使用' else '不使用（默认）',
        help='选择预定义的写作风格，让输出符合特定场景需求',
        label_visibility="collapsed"
    )

    st.divider()

    # ===== 工作流选择 =====
    st.markdown("### <i class='fas fa-project-diagram'></i> 选择工作流", unsafe_allow_html=True)

    workflows = load_workflows()
    workflow_display_names = get_workflow_display_names()

    # 按分类组织工作流
    workflow_categories = {
        '基础处理': ['text_polish', 'translation_to_cn', 'translation_to_eng', 'add_punctuation_paragraphs', 'clean_text'],
        '搜索+创作': ['search_and_blog_outline', 'search_and_blog_outline_zen_style', 'literature_review_exa_outline'],
        '内容提取': ['extract_wisdom', 'extract_article_wisdom', 'extract_insights', 'extract_key_points',
                   'extract_book_ideas', 'extract_book_recommendations', 'extract_business_ideas', 'extract_questions'],
        '内容总结': ['summarize', 'create_micro_summary', 'create_5_sentence_summary'],
        '创意写作': ['write_essay', 'create_keynote', 'improve_writing', 'create_tutorial_enhanced'],
        '分析评估': ['analyze_claims', 'rate_content', 'compare_and_contrast', 'check_agreement'],
        '结构化生成': ['get_mindmap', 'get_outline_detail', 'create_quiz', 'create_reading_plan'],
        '学习辅助': ['to_flashcards', 'explain_terms'],
        '其他工具': ['correct_and_blog', 'correct_audio_transcription', 'convert_zen_style',
                   'organize_article', 'organize_long_article', 'explain_code', 'improve_prompt']
    }

    # 创建分类选项
    all_workflows_organized = []
    for category, wf_list in workflow_categories.items():
        all_workflows_organized.append(f"━━━━ {category} ━━━━")
        for wf in wf_list:
            if wf in workflows:
                all_workflows_organized.append(wf)

    # 创建显示映射（添加默认选项）
    display_options = ['-- 请选择工作流 --']
    workflow_mapping = {}

    for item in all_workflows_organized:
        if item.startswith('━━━━'):
            display_options.append(item)
        else:
            display_name = workflow_display_names.get(item, item)
            display_options.append(f"  {display_name}")
            workflow_mapping[f"  {display_name}"] = item

    selected_display = st.selectbox(
        '工作流',
        display_options,
        help='选择要执行的工作流，已按功能分类',
        label_visibility="collapsed",
        index=0
    )

    # 获取实际的工作流名称
    if selected_display == '-- 请选择工作流 --' or selected_display.startswith('━━━━'):
        selected_workflow = None
        if selected_display.startswith('━━━━'):
            st.info("请从上方分类中选择具体的工作流")
    else:
        selected_workflow = workflow_mapping.get(selected_display)

    st.divider()

    # ===== 文本输入 =====
    st.markdown("### <i class='fas fa-edit'></i> 输入文本", unsafe_allow_html=True)

    # 检查是否需要清空
    if 'clear_trigger' not in st.session_state:
        st.session_state.clear_trigger = 0

    # 使用clear_trigger作为key的一部分，每次清空时改变key
    input_text = st.text_area(
        '输入内容',
        height=300,
        placeholder="在此输入要处理的文本...\n\n支持粘贴长文本、代码、文章等各类内容",
        label_visibility='collapsed',
        key=f'input_text_area_{st.session_state.clear_trigger}'
    )

    # ===== 操作按钮 =====
    col1, col2, col3 = st.columns([2, 2, 1])

    with col1:
        process_button = st.button('开始处理', type='primary', use_container_width=True,
                                   disabled=(not selected_workflow or not input_text))

    with col2:
        # 提示信息
        if not input_text:
            st.caption("请先输入文本内容")
        elif not selected_workflow:
            st.caption("请先选择工作流")
        else:
            st.caption("")

    with col3:
        if st.button('清空', use_container_width=True, key='clear_input'):
            # 增加clear_trigger计数，导致text_area重新创建（从而清空内容）
            st.session_state.clear_trigger += 1
            if 'output_content' in st.session_state:
                del st.session_state['output_content']
            st.rerun()

    # ===== 处理逻辑 =====
    if process_button:
        if input_text:
            with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt', encoding='utf-8') as temp_file:
                temp_file.write(input_text)
                temp_file_path = temp_file.name

            app_path = os.path.join(current_dir, 'app.py')
            cmd = ['poetry', '--directory', current_dir, 'run', 'python', app_path, temp_file_path, '--workflow', selected_workflow]

            # 添加会话参数
            if selected_session:
                cmd.extend(['--session', selected_session])

            # 添加 Context 参数
            if selected_context != '不使用':
                # 加载context内容并创建临时文件
                context_content = context_manager.load_context(selected_context)
                if context_content:
                    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.md', encoding='utf-8') as context_file:
                        context_file.write(context_content)
                        context_file_path = context_file.name
                    cmd.extend(['--context', selected_context])
                    st.info(f'✨ 使用 {context_display_names.get(selected_context)} 风格')
                else:
                    st.warning(f'⚠️ Context "{selected_context}" 内容为空')
            else:
                context_file_path = None

            try:
                with st.spinner('处理中...'):
                    result = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=600)

                output_file = os.path.join(os.path.dirname(temp_file_path), f'{selected_workflow}-output.md')

                if os.path.exists(output_file):
                    with open(output_file, 'r', encoding='utf-8') as f:
                        output_content = f.read()

                    # 保存到session state
                    st.session_state['output_content'] = output_content

                    st.success('处理完成')

                    # 显示结果
                    st.markdown('### <i class="fas fa-check-circle"></i> 处理结果', unsafe_allow_html=True)
                    st.text_area(
                        '结果',
                        output_content,
                        height=400,
                        label_visibility='collapsed',
                        key='result_display'
                    )

                    # 操作按钮 - 统一美化
                    st.markdown('<div style="margin-top: 1rem;"></div>', unsafe_allow_html=True)

                    col1, col2, col3, col4 = st.columns(4)

                    with col1:
                        st.download_button(
                            '📥 下载结果',
                            output_content,
                            file_name=f'{selected_workflow}-{datetime.now().strftime("%Y%m%d_%H%M%S")}.md',
                            mime='text/markdown',
                            use_container_width=True,
                            type='primary'
                        )

                    with col2:
                        # 使用隐藏 textarea + JS 实现复制功能
                        import json
                        copy_id = f"copy_content_{hash(output_content) % 10000}"
                        st.markdown(f"""
                        <div>
                            <textarea id="{copy_id}" style="position: absolute; left: -9999px;">{output_content}</textarea>
                            <button onclick="
                                const text = document.getElementById('{copy_id}').value;
                                navigator.clipboard.writeText(text).then(() => {{
                                    alert('✅ 已复制到剪贴板');
                                }}).catch(() => {{
                                    alert('❌ 复制失败');
                                }});
                            " style="width: 100%; padding: 0.5rem; background: #FF6A00; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 1rem;">
                                📋 复制结果
                            </button>
                        </div>
                        """, unsafe_allow_html=True)

                    with col3:
                        if st.button('📄 显示完整', use_container_width=True, type='primary', key='show_full'):
                            st.code(output_content, language='markdown')

                    with col4:
                        # 再次处理按钮
                        if st.button('🔄 再次处理', use_container_width=True, type='primary', key='reprocess'):
                            st.rerun()

                    # 会话信息
                    if selected_session:
                        st.info(f'💾 结果已保存到会话: {selected_session}')
                else:
                    st.warning('输出文件未找到')
                    if result.stderr:
                        st.error(result.stderr)

            except subprocess.TimeoutExpired:
                st.error('处理超时（超过10分钟），请检查网络连接或稍后重试')
            except subprocess.CalledProcessError as e:
                st.error('处理失败')
                if e.stderr:
                    with st.expander('查看错误详情'):
                        st.code(e.stderr)
            finally:
                # 清理临时文件
                os.unlink(temp_file_path)
                if 'context_file_path' in locals() and context_file_path and os.path.exists(context_file_path):
                    os.unlink(context_file_path)
        else:
            st.warning('请输入要处理的文本')

with tab2:
    st.subheader('会话历史管理')

    if sessions_list:
        # 会话选择器（用于查看历史）
        view_session = st.selectbox(
            '选择要查看的会话',
            [s['name'] for s in sessions_list],
            key='view_session'
        )

        if view_session:
            show_session_history(view_session)

            st.divider()

            # 会话操作
            col1, col2 = st.columns(2)
            with col1:
                if st.button('刷新', use_container_width=True):
                    st.rerun()
            with col2:
                if st.button('删除此会话', use_container_width=True):
                    session_manager.delete_session(view_session)
                    st.success(f'已删除会话: {view_session}')
                    st.rerun()
    else:
        st.info('暂无会话记录，开始处理文本后会自动创建')

with tab3:
    st.subheader('使用说明')

    st.markdown("""
    ### 核心功能

    #### 1. 会话管理
    - **创建会话**：在侧边栏输入新会话名称
    - **继续会话**：选择已有会话，AI 会记住之前的对话
    - **查看历史**：在"会话历史"标签页查看完整对话记录

    #### 2. Context 风格
    - **学术写作**：严谨客观的学术风格
    - **轻松博客**：生动幽默的博客风格
    - **技术文档**：清晰准确的技术文档
    - **创意写作**：富有感染力的创意表达
    - **数据分析**：数据驱动的专业分析

    #### 3. 工作流选择
    - 40+ 种预置工作流覆盖各类文本处理需求
    - 支持翻译、润色、大纲生成、思维导图等

    ### 使用技巧

    **场景1：写长文章**
    ```
    1. 创建会话："my_article"
    2. 选择工作流："生成详细大纲"
    3. 输入主题，生成大纲
    4. 继续会话，输入"展开第一章"
    5. AI 会记住大纲，展开内容
    ```

    **场景2：切换风格**
    ```
    1. 选择 Context："学术写作"
    2. 处理文本，得到学术版
    3. 切换 Context："轻松博客"
    4. 再次处理，得到博客版
    ```

    **场景3：持续优化**
    ```
    1. 创建会话进行初稿处理
    2. 查看结果，继续对话
    3. 输入"润色一下"、"改得更生动"
    4. AI 基于上下文持续优化
    ```

    ### 版本信息

    - **版本**: v2.0
    - **新功能**:
      - 会话管理系统
      - Context 风格切换
      - 多标签页设计
      - 会话历史查看
      - 深色主题界面

    ### 相关资源

    - [GitHub 仓库](https://github.com/your-repo)
    - [使用文档](https://docs.your-site.com)
    - [问题反馈](https://github.com/your-repo/issues)
    """)

# ============ 底部信息 ============

st.divider()

# 统计信息卡片
st.markdown("""
<div style="
    background: linear-gradient(135deg, rgba(255,106,0,0.1) 0%, rgba(238,64,0,0.1) 100%);
    border-left: 4px solid #FF6A00;
    padding: 1.5rem;
    border-radius: 8px;
    margin: 1rem 0;
">
""", unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div style="text-align: center;">
        <div style="font-size: 2rem; font-weight: 700; color: #FF6A00;">
            {len(load_workflows())}
        </div>
        <div style="font-size: 0.9rem; color: #888; margin-top: 0.3rem;">
            工作流
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div style="text-align: center;">
        <div style="font-size: 2rem; font-weight: 700; color: #FF6A00;">
            {len(context_manager.list_contexts())}
        </div>
        <div style="font-size: 0.9rem; color: #888; margin-top: 0.3rem;">
            Context 风格
        </div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div style="text-align: center;">
        <div style="font-size: 2rem; font-weight: 700; color: #FF6A00;">
            {len(session_manager.list_sessions())}
        </div>
        <div style="font-size: 0.9rem; color: #888; margin-top: 0.3rem;">
            会话记录
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

# CLI提示
st.markdown("""
<div style="
    text-align: center;
    padding: 1rem;
    margin-top: 2rem;
    color: #666;
    font-size: 0.85rem;
">
    💡 <strong>提示</strong>：CLI 版本支持更多高级功能，使用
    <code style="
        background: #2a2a2a;
        padding: 0.2rem 0.5rem;
        border-radius: 4px;
        color: #FF6A00;
    ">poetry run python app.py --help</code> 查看
</div>
""", unsafe_allow_html=True)
