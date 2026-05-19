# -*- coding: utf-8 -*-
"""
OpenAI Chat服务 - 使用LangChain框架
提供流式聊天功能，用于股市指数数据提取
"""

import os
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate


def create_llm(model_name, api_key, base_url, temperature=0, max_tokens=5000, request_type="openai"):
    """
    创建ChatOpenAI实例

    参数:
        model_name: 模型名称
        api_key: API密钥
        base_url: 基础URL
        temperature: 温度参数，控制输出的随机性
        max_tokens: 最大token数
        request_type: 请求类型

    返回:
        ChatOpenAI实例或None
    """
    if request_type == "openai":
        return ChatOpenAI(
            model=model_name,
            temperature=temperature,
            openai_api_key=api_key,
            base_url=base_url,
            max_tokens=max_tokens
        )
    return None


def stream(input_text, model_name=None, api_key=None, base_url=None, temperature=0, max_tokens=5000, request_type="openai"):
    """
    流式生成聊天响应（使用LangChain框架）

    参数:
        input_text: 用户输入的文本
        model_name: 模型名称（可选，默认使用配置）
        api_key: API密钥（可选）
        base_url: 基础URL（可选）
        temperature: 温度参数，控制输出的随机性（可选，默认0）
        max_tokens: 最大token数（可选，默认5000）
        request_type: 请求类型（可选，默认openai）

    返回:
        generator: 流式生成器，逐个返回响应内容
    """
    if not model_name or not api_key or not base_url:
        yield "错误：缺少模型配置信息"
        return

    llm = create_llm(model_name, api_key, base_url, temperature, max_tokens, request_type)
    
    if llm is None:
        yield "错误：不支持的请求类型"
        return

    # 定义股市指数数据提取提示词
    STOCK_INDEX_DATA_EXTRACTION = """
你是一个专业的股市指数数据解析助手。请从以下文本中提取股市指数信息，并按照指定格式输出JSON数据。

输入文本：
{{message1}}

请提取以下字段：
- index_code: 指数代码（如：000001.SH）
- index_name: 指数名称（如：上证指数）
- exchange: 交易所（如：上证、深证、沪深）
- pe_ttm: 滚动市盈率(PE-TTM)
- pe_ttm_percentile: 滚动市盈率百分位(%)
- pe_static: 静态市盈率
- pe_static_percentile: 静态市盈率百分位(%)
- pb_ratio: 市净率(PB)
- pb_ratio_percentile: 市净率百分位(%)
- ps_ratio: 市销率(PS)
- ps_ratio_percentile: 市销率百分位(%)
- dividend_yield: 股息率(%)
- dividend_yield_percentile: 股息率百分位(%)
- roe: 净资产收益率(ROE)

输出要求：
1. 仅输出JSON数组格式
2. 不要输出任何解释性文字
3. 如果某个字段无法从文本中提取，请设置为null
4. 数值类型字段请输出数字类型
5. 确保JSON格式正确

示例输出格式：
[
    {"index_code": "000001.SH", "index_name": "上证指数", "exchange": "上证", "pe_ttm": 12.5, "pe_ttm_percentile": 30.5, "pe_static": 13.2, "pe_static_percentile": 32.1, "pb_ratio": 1.45, "pb_ratio_percentile": 25.8, "ps_ratio": 1.2, "ps_ratio_percentile": 40.2, "dividend_yield": 2.5, "dividend_yield_percentile": 65.3, "roe": 11.8},
    {"index_code": "399001.SZ", "index_name": "深证成指", "exchange": "深证", "pe_ttm": 25.3, "pe_ttm_percentile": 45.2, "pe_static": 26.8, "pe_static_percentile": 47.5, "pb_ratio": 3.2, "pb_ratio_percentile": 55.6, "ps_ratio": 2.8, "ps_ratio_percentile": 58.9, "dividend_yield": 1.2, "dividend_yield_percentile": 35.2, "roe": 12.5}
]
"""

    # 替换占位符
    formatted_prompt = STOCK_INDEX_DATA_EXTRACTION.replace('{{message1}}', input_text)

    parser = StrOutputParser()

    chain = llm | parser

    for chunk in chain.stream(formatted_prompt):
        yield chunk
