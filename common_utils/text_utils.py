# -*- coding: utf-8 -*-
"""
文本处理工具函数
"""

import re
import json


def extract_code_block(text, language=None):
    """
    从markdown文本中提取代码块内容

    参数:
        text: 包含markdown代码块的文本
        language: 可选，指定代码块语言（如 'json', 'python' 等）
                 如果为None，则匹配任何语言的代码块

    返回:
        提取的代码内容字符串，如果没有找到代码块则返回None

    示例:
        >>> text = '```json\\n{"key": "value"}\\n```'
        >>> extract_code_block(text)
        '{"key": "value"}'
        >>> extract_code_block(text, 'json')
        '{"key": "value"}'
    """
    if not text:
        return None

    # 构建正则表达式
    if language:
        # 匹配指定语言的代码块
        pattern = rf'```{language}\s*([\s\S]*?)```'
    else:
        # 匹配任何语言的代码块（包括无语言标记的）
        pattern = r'```(?:\w+)?\s*([\s\S]*?)```'

    match = re.search(pattern, text)
    if match:
        return match.group(1).strip()
    return None


def format_json_from_markdown(text, indent=2):
    """
    从markdown代码块中提取JSON并格式化

    参数:
        text: 包含markdown JSON代码块的文本
        indent: 格式化缩进空格数，默认2

    返回:
        格式化后的JSON字符串，如果解析失败则返回原始代码块内容，
        如果没有找到代码块则返回None

    示例:
        >>> text = '```json\\n{"a":1,"b":2}\\n```'
        >>> format_json_from_markdown(text)
        '{\n  "a": 1,\n  "b": 2\n}'
    """
    code_content = extract_code_block(text, 'json') or extract_code_block(text)

    if not code_content:
        return None

    try:
        parsed = json.loads(code_content)
        return json.dumps(parsed, ensure_ascii=False, indent=indent)
    except json.JSONDecodeError:
        # 如果不是有效的JSON，返回原始代码块内容
        return code_content


def extract_all_code_blocks(text):
    """
    提取文本中所有的markdown代码块

    参数:
        text: 包含markdown代码块的文本

    返回:
        列表，每个元素是字典 {'language': 语言或None, 'content': 代码内容}

    示例:
        >>> text = '```python\\nprint(1)\\n```\\n```json\\n{}\\n```'
        >>> extract_all_code_blocks(text)
        [{'language': 'python', 'content': 'print(1)'}, {'language': 'json', 'content': '{}'}]
    """
    if not text:
        return []

    pattern = r'```(\w+)?\s*([\s\S]*?)```'
    matches = re.findall(pattern, text)

    result = []
    for lang, content in matches:
        result.append({
            'language': lang if lang else None,
            'content': content.strip()
        })
    return result
