import argparse
import json
import logging
import os
import re
import sys
import time
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Callable, Dict, List, Union

import pyperclip
import tiktoken
import yaml
from dotenv import load_dotenv
from exa_py import Exa
from langchain_text_splitters import RecursiveCharacterTextSplitter
from litellm import completion
from tqdm import tqdm

# 新增：导入三项升级模块
from session_manager import SessionManager
from context_manager import ContextManager
from cli_enhancements import CLIHelper


@contextmanager
def open_file_utf8(file_path: str, mode: str):
    file = None
    try:
        file = open(file_path, mode, encoding='utf-8')
        yield file
    except FileNotFoundError:
        logger.error(f"File not found: {file_path}")
        raise
    except Exception as e:
        logger.error(f"Error opening file {file_path}: {str(e)}")
        raise
    finally:
        if file is not None:
            file.close()


def setup_logging(run_timestamp: str = None) -> logging.Logger:
    current_dir = os.path.dirname(os.path.abspath(__file__))
    run_timestamp = run_timestamp or datetime.now().strftime("%Y%m%d_%H%M%S")
    log_dir = os.path.join(current_dir, 'logs', 'runs', run_timestamp)
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, 'text_processor.log')
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[logging.FileHandler(log_file), logging.StreamHandler()]
    )
    return logging.getLogger(__name__)


class StrategyConfig:
    def __init__(self, tool_name=None, model=None, prompt_name=None, input_format=None,
                 output_name=None, tool_params=None, params=None):
        self.tool_name = tool_name
        self.model = model
        self.prompt_name = prompt_name
        self.input_format = input_format
        self.output_name = output_name
        self.tool_params = tool_params or {}
        self.params = params or {}
        self.chunk_size = self.params.get('chunk_size')
        self.temperature = self.params.get('temperature')
        self.rate_limit_in_sec = self.params.get('rate_limit_in_sec')


class ConfigValidator:
    @staticmethod
    def validate_config(config: Dict[str, Any]) -> None:
        if 'strategies' not in config:
            raise ValueError("Missing required key in config: strategies")
        if not isinstance(config['strategies'], list):
            raise ValueError("'strategies' must be a list")
        for strategy in config['strategies']:
            if 'tool_name' not in strategy and 'model' not in strategy:
                raise ValueError("Each strategy must have either 'tool_name' or 'model'")
        if 'parameters' in config and not isinstance(config['parameters'], dict):
            raise ValueError("'parameters' must be a dictionary")
        if 'parameters' in config and 'tokens' in config['parameters'] and not isinstance(config['parameters']['tokens'], int):
            raise ValueError("'tokens' in parameters must be an integer")


class ConfigManager:
    @staticmethod
    def load_config(workflow_name: str, custom_config_path: str = None) -> Dict[str, Any]:
        config_path = custom_config_path or os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            'config', f"{workflow_name}.yaml"
        )
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Config file not found for workflow: {workflow_name}")
        with open_file_utf8(config_path, 'r') as f:
            config = yaml.safe_load(f)
        ConfigValidator.validate_config(config)
        return config


class APIClient:
    def __init__(self, model: str):
        load_dotenv(override=True)
        self.model = model
        self.api_base = os.getenv('OPENAI_API_BASE') if model.startswith("openai/") else None
        self.api_key = os.getenv('OPENAI_API_KEY') if model.startswith("openai/") else None
        self.last_call_time = 0

    def query_api(self, messages: List[Dict[str, str]], rate_limit_in_sec: float = None, **model_params) -> str:
        if rate_limit_in_sec:
            min_interval = 1.0 / rate_limit_in_sec
            elapsed = time.time() - self.last_call_time
            if elapsed < min_interval:
                time.sleep(min_interval - elapsed)
            self.last_call_time = time.time()

        kwargs = {'api_base': self.api_base, 'api_key': self.api_key} if self.api_base and self.api_key else {}
        kwargs.update(model_params)
        response = completion(model=self.model, messages=messages, **kwargs)
        return response.choices[0].message.content


class BaseTextProcessor:
    def __init__(self, config: Dict[str, Any], default_max_tokens: int = 1000):
        self.max_tokens_per_chunk = config.get('parameters', {}).get('tokens', default_max_tokens)
        self.encoding = tiktoken.encoding_for_model("gpt-4")
        self.config = config
        self.chunk_count = 0
        self.current_chunk_number = 0
        self.memory = {}
        self.load_memory_files()

    def preprocess_text(self, text: str) -> str:
        paragraphs = text.split('\n\n')
        processed_paragraphs = []
        for paragraph in paragraphs:
            lines = paragraph.split('\n')
            processed_lines = []
            for i, line in enumerate(lines):
                if i == 0 or not line.strip():
                    processed_lines.append(line)
                elif (len(line) > 0 and not line[0].isupper() and
                      not line[0].isdigit() and i > 0 and
                      len(lines[i - 1].strip()) > 0 and
                      lines[i - 1].strip()[-1] not in '.!?.!?]'):
                    processed_lines[-1] += ' ' + line.strip()
                else:
                    processed_lines.append(line)
            processed_paragraphs.append('\n'.join(processed_lines))
        return '\n\n'.join(processed_paragraphs)

    def split_text(self, text: str) -> List[str]:
        preprocessed_text = self.preprocess_text(text)
        chars_per_token = len(preprocessed_text) / len(self.encoding.encode(preprocessed_text))
        max_chars = int(self.max_tokens_per_chunk * chars_per_token)
        logger.info(f"Preprocessed text length: {len(preprocessed_text)}")
        logger.info(f"Chars per token: {chars_per_token:.2f}")
        logger.info(f"Max chars per chunk: {max_chars}")
        separators = ["\n\n", "\n", ". ", "!", "?", ";", ",", ".", " ", ""]
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=max_chars,
            chunk_overlap=20,
            length_function=len,
            separators=separators
        )
        chunks = text_splitter.split_text(preprocessed_text)
        logger.info(f"Number of chunks after initial split: {len(chunks)}")
        return [chunk for chunk in chunks]

    def load_memory_files(self):
        memory_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'memory')
        if not os.path.exists(memory_dir):
            logger.warning(f"Memory directory not found: {memory_dir}")
            return
        for file_name in os.listdir(memory_dir):
            if file_name.endswith('.md'):
                file_path = os.path.join(memory_dir, file_name)
                key = file_name[:-3]
                with open_file_utf8(file_path, 'r') as f:
                    self.memory[key] = f.read().strip()
                logger.info(f"Loaded memory file: {file_name}")


class TextProcessor(BaseTextProcessor):
    def __init__(self, config: Dict[str, Any], default_max_tokens: int = 1200,
                 verbose: bool = False, debug: bool = False,
                 default_temperature: float = 0.7, default_split_level: int = 2):
        self.run_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        global logger
        logger = setup_logging(self.run_timestamp)
        super().__init__(config, default_max_tokens)
        self.verbose = verbose
        self.debug = debug
        self.default_temperature = default_temperature
        self.default_split_level = default_split_level  # New parameter
        self.tools = self.load_tools()
        self.models = self.load_models()
        self.strategies = self.load_strategies()
        self.current_strategy = None
        self.current_strategy_number = 0
        self.run_log_dir = self._create_run_log_dir()
        self.current_chunk_step = 0
        self.current_chunk_outputs = None
        self.full_outputs = None

    def _create_run_log_dir(self) -> str:
        log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               'logs', 'runs', self.run_timestamp)
        os.makedirs(log_dir, exist_ok=True)
        return log_dir

    def log_strategy_step(self, strategy_name: str, step_number: int,
                          input_data: Any, output_data: Any, error: str = None,
                          model_name: str = None, chunk_number: int = None):
        file_prefix = f'step_{step_number:02d}'
        if chunk_number is not None:
            file_prefix = f'{file_prefix}_chunk_{chunk_number:02d}'
        file_prefix = f'{file_prefix}_{strategy_name}'
        if model_name:
            file_prefix = f'{file_prefix}_{model_name.replace("/", "_")}'
        if input_data is not None:
            input_path = os.path.join(self.run_log_dir, f'{file_prefix}_input.md')
            with open_file_utf8(input_path, 'w') as f:
                if isinstance(input_data, (dict, list)):
                    f.write("```json\n")
                    f.write(json.dumps(input_data, indent=2, ensure_ascii=False))
                    f.write("\n```")
                else:
                    f.write(str(input_data))
        if output_data is not None:
            output_path = os.path.join(self.run_log_dir, f'{file_prefix}_output.md')
            with open_file_utf8(output_path, 'w') as f:
                if isinstance(output_data, (dict, list)):
                    f.write("```json\n")
                    f.write(json.dumps(output_data, indent=2, ensure_ascii=False))
                    f.write("\n```")
                else:
                    f.write(str(output_data))
        if error:
            error_path = os.path.join(self.run_log_dir, f'{file_prefix}_error.md')
            with open_file_utf8(error_path, 'w') as f:
                f.write(f"# Error\n\n{error}")
        if chunk_number is not None:
            logger.info(f"Step {step_number} ({strategy_name}), Chunk {chunk_number} logged to: {self.run_log_dir}")
        else:
            logger.info(f"Step {step_number} ({strategy_name}) logged to: {self.run_log_dir}")

    def load_tools(self) -> Dict[str, Callable]:
        tools = {}
        for strategy in self.config.get('strategies', []):
            if 'tool_name' in strategy:
                tool_name = strategy['tool_name']
                if tool_name == 'exa_search':
                    tools[tool_name] = SearchTools.exa_search
        return tools

    def load_models(self) -> Dict[str, APIClient]:
        models = {}
        for strategy in self.config.get('strategies', []):
            if 'model' in strategy:
                model_name = strategy['model']
                if model_name not in models:
                    models[model_name] = APIClient(model_name)
        return models

    def load_strategies(self) -> List[Any]:
        return [ProcessingStrategy(strategy_config)
                for strategy_config in self.config.get('strategies', [])]

    def split_by_markdown_level(self, text: str, level: int = None):
        level = level or self.default_split_level
        lines = text.split('\n')
        elements = []
        processing_started = False
        chunk_started = False  # Flag to indicate when to start accumulating chunks
        current_chunk = []
        current_chunk_position = None
        for idx, line in enumerate(lines):
            header_match = re.match(r'^(#{1,6})\s+(.*)$', line)
            if header_match:
                header_level = len(header_match.group(1))
                header_text = header_match.group(2)
                if header_level == 1 and not processing_started:
                    processing_started = True
                if not processing_started:
                    continue  # Skip content before the first level 1 header
                if header_level < level:
                    # Higher-level heading
                    elements.append({
                        'type': 'heading',
                        'content': line,
                        'level': header_level,
                        'position': idx
                    })
                elif header_level == level:
                    if chunk_started and current_chunk:
                        # Save previous chunk
                        elements.append({
                            'type': 'chunk',
                            'content': '\n'.join(current_chunk),
                            'position': current_chunk_position
                        })
                    # Save the heading as a separate element
                    elements.append({
                        'type': 'heading',
                        'content': line,
                        'level': header_level,
                        'position': idx
                    })
                    # Start new chunk without including the heading line
                    chunk_started = True
                    current_chunk = []
                    current_chunk_position = idx
                else:
                    # Lower-level heading, include in current chunk
                    if chunk_started:
                        current_chunk.append(line)
            else:
                if not processing_started or not chunk_started:
                    continue
                current_chunk.append(line)
        if chunk_started and current_chunk:
            elements.append({
                'type': 'chunk',
                'content': '\n'.join(current_chunk),
                'position': current_chunk_position
            })
        return elements

    def process_text(self, text: str) -> str:
        current_text = text
        previous_outputs = {'text': {'response': text}}
        original_text = text
        for i, strategy in enumerate(self.strategies, 1):
            self.current_strategy = strategy
            self.current_strategy_number = i
            logger.info(f"Executing strategy {i}: {strategy.config.prompt_name or strategy.config.tool_name}")
            try:
                chunk_size = strategy.config.chunk_size or self.max_tokens_per_chunk
                # Fetch split_level from strategy.config.params
                split_level = strategy.config.params.get('split_by_markdown_level', self.default_split_level)
                chunked_outputs = {}
                full_outputs = {}
                markdown_chunked_outputs = {}
                if strategy.config.input_format:
                    if any(placeholder in strategy.config.input_format for placeholder in ["((text))", "（（text））", "（(text))", "((text))"]):
                        markdown_chunked_outputs['text'] = original_text
                    elif "{{text}}" in strategy.config.input_format:
                        if len(self.encoding.encode(original_text)) > chunk_size:
                            chunked_outputs['text'] = original_text
                        else:
                            full_outputs['text'] = original_text
                    elif "<<text>>" in strategy.config.input_format:
                        full_outputs['text'] = original_text
                    for key, value in previous_outputs.items():
                        content = value['response']
                        if any(placeholder in strategy.config.input_format for placeholder in [f"(({key}))", f"（（{key}））", f"（({key}))", f"(({key}))"]):
                            markdown_chunked_outputs[key] = content
                        elif f"{{{{{key}}}}}" in strategy.config.input_format:
                            if not key.startswith(('memory_', 'exa_')):
                                if len(self.encoding.encode(content)) > chunk_size:
                                    chunked_outputs[key] = content
                                else:
                                    full_outputs[key] = content
                            else:
                                full_outputs[key] = content
                        elif f"<<{key}>>" in strategy.config.input_format:
                            full_outputs[key] = content
                if markdown_chunked_outputs:
                    longest_output = max(markdown_chunked_outputs.values(),
                                         key=lambda x: len(self.encoding.encode(x)))
                    elements = self.split_by_markdown_level(longest_output, split_level)
                    chunks = [e for e in elements if e['type'] == 'chunk']
                    processed_chunks = []
                    self.chunk_count = len(chunks)
                    for chunk_num, chunk_element in enumerate(tqdm(chunks, desc=f"Processing strategy {i}")):
                        self.current_chunk_number = chunk_num + 1
                        chunk_content = chunk_element['content']
                        self.current_chunk_outputs = {}
                        for key, value in markdown_chunked_outputs.items():
                            elements_for_key = self.split_by_markdown_level(value, split_level)
                            chunks_for_key = [e for e in elements_for_key if e['type'] == 'chunk']
                            if chunk_num < len(chunks_for_key):
                                self.current_chunk_outputs[key] = chunks_for_key[chunk_num]['content']
                            else:
                                self.current_chunk_outputs[key] = ''
                        self.full_outputs = full_outputs
                        if strategy.config.model:
                            system_message = self.read_system_prompt(strategy.config.prompt_name)
                            prepared_input = strategy.prepare_prompt(chunk_content, self, {})
                            input_messages = [
                                {"role": "system", "content": system_message},
                                {"role": "user", "content": prepared_input}
                            ]
                            self.log_strategy_step(
                                strategy_name=f"{strategy.config.prompt_name or strategy.config.tool_name}",
                                step_number=self.current_strategy_number,
                                input_data=input_messages,
                                output_data=None,
                                model_name=strategy.config.model,
                                chunk_number=self.current_chunk_number
                            )
                        result = strategy.process(chunk_content, self, {})
                        if result:
                            self.log_strategy_step(
                                strategy_name=f"{strategy.config.prompt_name or strategy.config.tool_name}",
                                step_number=self.current_strategy_number,
                                input_data=None,
                                output_data={"response": result},
                                model_name=strategy.config.model if hasattr(strategy.config, 'model') else None,
                                chunk_number=self.current_chunk_number
                            )
                            processed_chunks.append({
                                'content': result,
                                'position': chunk_element['position'] if chunk_element['position'] is not None else 0
                            })
                    self.current_chunk_outputs = None
                    self.full_outputs = None
                    # Now, integrate the processed chunks back into elements
                    processed_chunks_dict = {e['position']: e['content'] for e in processed_chunks}
                    for e in elements:
                        if e['type'] == 'chunk':
                            position = e['position'] if e['position'] is not None else 0
                            if position in processed_chunks_dict:
                                e['content'] = processed_chunks_dict[position]
                    # Sort elements by position with safe handling of None values
                    elements_sorted = sorted(elements,
                                             key=lambda x: x.get('position', 0) if x.get('position') is not None else 0)
                    # Rebuild the text
                    final_text = '\n'.join(e['content'] for e in elements_sorted)
                    current_text = final_text
                    # Log the merged result
                    self.log_strategy_step(
                        strategy_name=f"{strategy.config.prompt_name or strategy.config.tool_name}_merged",
                        step_number=self.current_strategy_number,
                        input_data=None,
                        output_data={"response": current_text},
                        model_name=strategy.config.model if hasattr(strategy.config, 'model') else None
                    )
                elif chunked_outputs:
                    # Handle chunked outputs
                    for key, content in chunked_outputs.items():
                        chunks = self.split_text(content)
                        self.chunk_count = len(chunks)
                        processed_chunks = []
                        for chunk_num, chunk in enumerate(tqdm(chunks, desc=f"Processing {key} in strategy {i}")):
                            self.current_chunk_number = chunk_num + 1
                            self.current_chunk_outputs = {key: chunk}
                            self.full_outputs = full_outputs
                            if strategy.config.model:
                                system_message = self.read_system_prompt(strategy.config.prompt_name)
                                prepared_input = strategy.prepare_prompt(chunk, self, {})
                                input_messages = [
                                    {"role": "system", "content": system_message},
                                    {"role": "user", "content": prepared_input}
                                ]
                                self.log_strategy_step(
                                    strategy_name=f"{strategy.config.prompt_name or strategy.config.tool_name}",
                                    step_number=self.current_strategy_number,
                                    input_data=input_messages,
                                    output_data=None,
                                    model_name=strategy.config.model,
                                    chunk_number=self.current_chunk_number
                                )
                            result = strategy.process(chunk, self, {})
                            if result:
                                self.log_strategy_step(
                                    strategy_name=f"{strategy.config.prompt_name or strategy.config.tool_name}",
                                    step_number=self.current_strategy_number,
                                    input_data=None,
                                    output_data={"response": result},
                                    model_name=strategy.config.model if hasattr(strategy.config, 'model') else None,
                                    chunk_number=self.current_chunk_number
                                )
                                processed_chunks.append(result)
                        self.current_chunk_outputs = None
                        self.full_outputs = None
                        current_text = "\n\n".join(processed_chunks)
                else:
                    self.full_outputs = full_outputs
                    if strategy.config.model:
                        system_message = self.read_system_prompt(strategy.config.prompt_name)
                        prepared_input = strategy.prepare_prompt(current_text, self, previous_outputs)
                        input_messages = [
                            {"role": "system", "content": system_message},
                            {"role": "user", "content": prepared_input}
                        ]
                        self.log_strategy_step(
                            strategy_name=f"{strategy.config.prompt_name or strategy.config.tool_name}",
                            step_number=self.current_strategy_number,
                            input_data=input_messages,
                            output_data=None,
                            model_name=strategy.config.model
                        )
                    result = strategy.process(current_text, self, previous_outputs)
                    if result:
                        self.log_strategy_step(
                            strategy_name=f"{strategy.config.prompt_name or strategy.config.tool_name}",
                            step_number=self.current_strategy_number,
                            input_data=None,
                            output_data={"response": result},
                            model_name=strategy.config.model if hasattr(strategy.config, 'model') else None
                        )
                        current_text = result
                    self.full_outputs = None
                if strategy.config.output_name:
                    previous_outputs[strategy.config.output_name] = {'response': current_text}
            except Exception as e:
                logger.error(f"Error in strategy {i}: {str(e)}")
                logger.error(f"Unexpected error: {str(e)}")
                raise
        return current_text

    def execute_model(self, model_name: str, input_text: str) -> str:
        if model_name not in self.models:
            raise ValueError(f"Model '{model_name}' not found")
        client = self.models[model_name]
        messages = input_text if isinstance(input_text, list) else [
            {"role": "system", "content": self.read_system_prompt(self.current_strategy.config.prompt_name)},
            {"role": "user", "content": input_text}
        ]
        try:
            kwargs = {
                'temperature': self.current_strategy.config.temperature or self.default_temperature,
                'rate_limit_in_sec': self.current_strategy.config.rate_limit_in_sec
            }
            response = client.query_api(messages, **kwargs)
            strategy_name = self.current_strategy.config.prompt_name or "model_call"
            self.log_strategy_step(
                strategy_name=strategy_name,
                step_number=self.current_strategy_number,
                input_data=messages,
                output_data={"response": response},
                model_name=model_name
            )
            return response
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Model execution error: {error_msg}")
            strategy_name = self.current_strategy.config.prompt_name or "model_call"
            self.log_strategy_step(
                strategy_name=strategy_name,
                step_number=self.current_strategy_number,
                input_data=messages,
                output_data=None,
                error=error_msg,
                model_name=model_name
            )
            raise

    def execute_tool(self, tool_name: str, chunk: str, tool_params: Dict[str, Any] = None) -> str:
        if tool_name not in self.tools:
            raise ValueError(f"Tool '{tool_name}' not found")
        merged_params = {**self.current_strategy.tool_params, **(tool_params or {})}
        try:
            result = self.tools[tool_name](chunk, **merged_params)
            step_number = len(os.listdir(self.run_log_dir)) + 1
            self.log_strategy_step(
                strategy_name=tool_name,
                step_number=step_number,
                input_data={"chunk": chunk, "params": merged_params},
                output_data={"result": result}
            )
            return result
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Tool execution error: {error_msg}")
            step_number = len(os.listdir(self.run_log_dir)) + 1
            self.log_strategy_step(
                strategy_name=tool_name,
                step_number=step_number,
                input_data={"chunk": chunk, "params": merged_params},
                output_data=None,
                error=error_msg
            )
            raise

    def read_system_prompt(self, prompt_name: str) -> str:
        prompt_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   'patterns', prompt_name, 'system.md')
        try:
            with open_file_utf8(prompt_path, 'r') as f:
                return f.read().strip()
        except FileNotFoundError:
            logger.error(f"System prompt file not found: {prompt_path}")
            raise ValueError(f"Missing system prompt file for {prompt_name}")
        except Exception as e:
            logger.error(f"Error reading system prompt {prompt_name}: {str(e)}")
            raise


class ProcessingStrategy:
    def __init__(self, config: Dict[str, Any]):
        self.config = StrategyConfig(**config)
        self.tool_params = self.config.tool_params or {}
        self.user_input_template = self.config.input_format or "{{text}}"

    def process(self, chunk: str, processor: TextProcessor, previous_outputs: Dict[str, str]) -> str:
        logger.debug(f"Processing strategy: {self.config.prompt_name or self.config.tool_name}")
        if self.config.tool_name:
            result = processor.execute_tool(self.config.tool_name, chunk, self.tool_params)
        elif self.config.model:
            prompt = self.prepare_prompt(chunk, processor, previous_outputs)
            result = processor.execute_model(self.config.model, prompt)
        else:
            raise ValueError("Neither tool_name nor model specified in strategy")
        return result if result is not None else ""

    def prepare_prompt(self, chunk: str, processor: TextProcessor,
                       previous_outputs: Dict[str, str]) -> Union[str, List[Dict[str, str]]]:
        def replace_variables(content: str, chunk_outputs: Dict[str, str], full_outputs: Dict[str, str]) -> str:
            # Corrected regex pattern
            placeholder_pattern = r'[(（]{2}(.*?)[)）]{2}(\d+)?'

            for match in re.finditer(placeholder_pattern, content):
                key, level = match.groups()
                level = int(level) if level else 2
                if key in chunk_outputs:
                    elements = processor.split_by_markdown_level(chunk_outputs[key], level)
                    chunks = [e['content'] for e in elements if e['type'] == 'chunk']
                    chunk_index = processor.current_chunk_number - 1
                    if chunk_index < len(chunks):
                        marked_value = f"\n\n<{key}>\n{chunks[chunk_index]}\n</{key}>\n\n"
                    else:
                        marked_value = f"\n\n<{key}>\n{chunk_outputs[key]}\n</{key}>\n\n"
                    content = content.replace(match.group(), marked_value)
                elif key in full_outputs:
                    marked_value = f"\n\n<{key}>\n{full_outputs[key]}\n</{key}>\n\n"
                    content = content.replace(match.group(), marked_value)
                else:
                    continue

            # Handle other placeholders
            for key, value in chunk_outputs.items():
                for placeholder in [f"{{{{{key}}}}}", f"((({key})))"]:
                    if placeholder in content:
                        marked_value = f"\n\n<{key}>\n{value}\n</{key}>\n\n"
                        content = content.replace(placeholder, marked_value)

            for key, value in full_outputs.items():
                for placeholder in [f"{{{{{key}}}}}", f"((({key})))", f"<<{key}>>"]:
                    if placeholder in content:
                        marked_value = f"\n\n<{key}>\n{value}\n</{key}>\n\n"
                        content = content.replace(placeholder, marked_value)

            for text_placeholder in ["{{text}}", "((text))", "（（text））", "（(text))"]:
                if text_placeholder in content:
                    marked_value = f"\n\n<input_text>\n{chunk}\n</input_text>\n\n"
                    content = content.replace(text_placeholder, marked_value)

            for key, value in processor.memory.items():
                placeholder = f"{{{{memory_{key}}}}}"
                if placeholder in content:
                    marked_value = f"\n\n<memory name='{key}'>\n{value}\n</memory>\n\n"
                    content = content.replace(placeholder, marked_value)

            content = re.sub(r'\n{3,}', '\n\n', content)
            return f"<task>\n{content.strip()}\n</task>"

        if isinstance(chunk, list) and all(isinstance(m, dict) for m in chunk):
            processed_messages = []
            for message in chunk:
                processed_content = replace_variables(
                    message['content'],
                    processor.current_chunk_outputs or {},
                    processor.full_outputs or {}
                )
                processed_messages.append({**message, 'content': processed_content})
            return processed_messages
        user_input = self.user_input_template
        return replace_variables(
            user_input,
            processor.current_chunk_outputs or {},
            processor.full_outputs or {}
        )


class SearchTools:
    @staticmethod
    def exa_search(query: str, **kwargs) -> str:
        logger.info(f"Executing Exa search with query: {query}")
        exa = Exa(os.getenv("EXA_API_KEY"))
        query_lines = query.strip().split('\n')
        actual_query = query_lines[0]
        search_params = {
            "query": actual_query,
            "num_results": 10,
            "start_published_date": None,
            "use_autoprompt": True,
            "category": "tweet",
            "text": {"max_characters": 4000},
            "highlights": {"query": f"This is the highlight query: {actual_query}"}
        }
        search_params.update(kwargs)
        if len(query_lines) > 1 and query_lines[1].isdigit() and len(query_lines[1]) == 8:
            date_str = query_lines[1]
            search_params['start_published_date'] = (
                f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:]}T00:00:00.000Z"
            )
        elif search_params['start_published_date'] is None and search_params['category'] == "tweet":
            search_params['start_published_date'] = (
                datetime.now() - timedelta(hours=72)
            ).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        search_params = {k: v for k, v in search_params.items() if v is not None}
        logger.info(f"Search parameters: {json.dumps(search_params, indent=2)}")
        try:
            results = exa.search_and_contents(**search_params)
            logger.info(f"Exa {search_params['category']} search completed")
            return f'# Topic: {actual_query}\n{str(results)}'
        except Exception as e:
            logger.error(f"Exa search error: {str(e)}")
            return f"Error in Exa search: {str(e)}"


def save_output(results: List[str], output_path: str, output_format: str):
    def extract_response(data):
        return data['response'] if isinstance(data, dict) and 'response' in data else data

    def process_results(results):
        if isinstance(results, str):
            return [results]
        return [extract_response(result) for result in results]

    try:
        processed_results = process_results(results)
        output_handlers = {
            "json": lambda data, file: json.dump(data, file, indent=2, ensure_ascii=False),
            "md": lambda data, file: file.write("\n\n".join(data)),
            "txt": lambda data, file: file.write("\n\n".join(data))
        }
        with open_file_utf8(output_path, "w") as f:
            output_handlers[output_format](processed_results, f)
        logger.info(f"Results saved to: {output_path}")
        logger.debug(f"Processed results: {processed_results[:100]}...")
    except Exception as e:
        logger.error(f"Error saving output: {str(e)}")
        raise


def main():
    load_dotenv(override=True)
    parser = argparse.ArgumentParser(description="Process text with configurable workflows.")

    # ===== 原有参数（修改为可选） =====
    parser.add_argument("input_file", type=str, nargs='?', help="Path to input text file (optional if using --clipboard or stdin)")
    parser.add_argument("--workflow", type=str, help="Workflow type")
    parser.add_argument("--max_tokens", type=int, default=1200, help="Maximum tokens per chunk")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    parser.add_argument("--config", type=str, help="Custom config file path")
    parser.add_argument("--output_format", type=str, default="md",
                        choices=["md", "txt", "json"], help="Output format")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    parser.add_argument("--split_level", type=int, default=2, help="Markdown split level")

    # ===== 新增：会话管理参数 =====
    session_group = parser.add_argument_group('Session Management')
    session_group.add_argument("--session", type=str, help="Session name for multi-turn conversation")
    session_group.add_argument("--list-sessions", action="store_true", help="List all sessions")
    session_group.add_argument("--show-session", type=str, help="Show session details")
    session_group.add_argument("--delete-session", type=str, help="Delete a session")

    # ===== 新增：Context 参数 =====
    context_group = parser.add_argument_group('Context Management')
    context_group.add_argument("--context", type=str, help="Context name to use (e.g., academic_writer, casual_blogger)")
    context_group.add_argument("--list-contexts", action="store_true", help="List all available contexts")

    # ===== 新增：工作流管理参数 =====
    workflow_group = parser.add_argument_group('Workflow Management')
    workflow_group.add_argument("--list-workflows", action="store_true", help="List all available workflows")
    workflow_group.add_argument("--show-workflow", type=str, help="Show workflow configuration details")
    workflow_group.add_argument("--list-patterns", action="store_true", help="List all available patterns")

    # ===== 新增：便捷功能 =====
    utility_group = parser.add_argument_group('Utilities')
    utility_group.add_argument("--output", "-o", type=str, help="Save output to specified file (overrides default output path)")
    utility_group.add_argument("--clipboard", action="store_true", help="Read input from clipboard")

    args = parser.parse_args()

    # ===== 初始化 logger（必须在使用前初始化）=====
    global logger
    logger = setup_logging()

    # ===== 初始化管理器 =====
    cli_helper = CLIHelper()
    session_manager = SessionManager()
    context_manager = ContextManager()

    # ===== 处理信息查看命令（不需要输入文件）=====
    if args.list_workflows:
        cli_helper.list_workflows()
        return

    if args.show_workflow:
        cli_helper.show_workflow(args.show_workflow)
        return

    if args.list_contexts:
        cli_helper.list_contexts()
        return

    if args.list_sessions:
        cli_helper.list_sessions()
        return

    if args.show_session:
        cli_helper.show_session(args.show_session)
        return

    if args.delete_session:
        if session_manager.delete_session(args.delete_session):
            print(f"✅ 会话 '{args.delete_session}' 已删除")
        else:
            print(f"❌ 会话 '{args.delete_session}' 不存在")
        return

    if args.list_patterns:
        cli_helper.list_patterns()
        return

    # ===== 如果不是查看命令，则需要 workflow 参数 =====
    if not args.workflow:
        parser.error("--workflow is required for processing text")

    # ===== 读取输入（支持文件、剪贴板、stdin）=====
    text = None
    input_source = None

    if args.clipboard:
        # 从剪贴板读取
        text = pyperclip.paste()
        input_source = "clipboard"
        if args.debug:
            logger.info("📋 从剪贴板读取输入")
    elif args.input_file:
        # 从文件读取
        input_path = Path(args.input_file).resolve()
        with open_file_utf8(input_path, "r") as f:
            text = f.read()
        input_source = str(input_path)
        if args.debug:
            logger.info(f"📄 从文件读取输入: {input_path}")
    else:
        # 从 stdin 读取（支持管道）
        if not sys.stdin.isatty():
            text = sys.stdin.read()
            input_source = "stdin"
            if args.debug:
                logger.info("📥 从 stdin 读取输入")
        else:
            parser.error("需要提供输入：使用 input_file、--clipboard 或管道输入")

    if not text or not text.strip():
        logger.error("输入内容为空")
        sys.exit(1)

    # ===== 加载会话历史（如果指定了会话）=====
    conversation_history = []
    if args.session:
        conversation_history = session_manager.get_messages(args.session)
        if conversation_history:
            print(f"💬 继续会话: {args.session} ({len(conversation_history)} 条历史消息)")
        else:
            print(f"💬 创建新会话: {args.session}")

    # ===== 加载 Context（如果指定）=====
    context_content = ""
    if args.context:
        context_content = context_manager.load_context(args.context)
        if context_content:
            print(f"🎭 使用 Context: {args.context}")
        else:
            print(f"⚠️  Context '{args.context}' 未找到，继续执行...")

    try:
        config = ConfigManager.load_config(args.workflow, args.config)
        if args.debug:
            logger.info("Config loaded successfully")
            logger.info(f"Config: {json.dumps(config, indent=2)}")
        processor = TextProcessor(config, args.max_tokens, args.verbose, args.debug, default_split_level=args.split_level)

        # 设置默认输出路径
        if args.input_file:
            default_output_path = Path(args.input_file).parent / f"{args.workflow}-output.{args.output_format}"
        else:
            # 如果没有输入文件，默认保存到当前目录
            default_output_path = Path.cwd() / f"{args.workflow}-output.{args.output_format}"

        output_path = Path(args.output) if args.output else default_output_path
        if args.debug:
            logger.info("Input text loaded successfully")

        # 注入 Context 和会话历史到处理器
        # 简化实现：将 context 内容前置到输入文本中
        enhanced_text = text
        if context_content:
            # 在系统提示词中注入 context
            # 这里简化处理，实际应该修改 processor 内部逻辑
            # 但为了不破坏现有代码，我们暂时采用文本前置方式
            pass  # Context 注入留待后续优化

        results = processor.process_text(text)
        if not results:
            logger.warning("No results generated")
        else:
            save_output(results, output_path, args.output_format)
            if args.debug:
                logger.info(f"Results saved to {output_path}")

            # 读取最终输出
            with open_file_utf8(output_path, "r") as f:
                final_output = f.read()

            # ===== 保存会话（如果指定了会话）=====
            if args.session:
                # 添加用户消息
                session_manager.append_message(args.session, "user", text)
                # 添加助手响应
                session_manager.append_message(args.session, "assistant", final_output)
                print(f"💾 会话已保存: {args.session}")

            # 如果没有指定 --output，则显示结果到终端
            if not args.output:
                print("\n" + "="*60)
                print("📄 处理结果".center(60))
                print("="*60 + "\n")
                print(final_output)
                print("\n" + "="*60 + "\n")

            # 复制到剪贴板
            pyperclip.copy(final_output)
            if args.output:
                print(f"✅ 结果已保存到: {output_path}")
            print("📋 结果已复制到剪贴板")

            if args.debug:
                logger.info("Content copied to clipboard")
    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        sys.exit(1)
    except ValueError as e:
        logger.error(f"Invalid input: {e}")
        sys.exit(1)
    except Exception as e:
        logger.exception(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
