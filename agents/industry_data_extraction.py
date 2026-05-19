# -*- coding: utf-8 -*-
"""
OpenAI Chat服务 - 使用LangChain框架
提供流式聊天功能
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

    # 从prompts包导入模板
    from prompts.industry import INDUSTRY_DATA_EXTRACTION
    # 替换占位符
    formatted_prompt = INDUSTRY_DATA_EXTRACTION.replace('{{message1}}', input_text)

    parser = StrOutputParser()

    chain = llm | parser

    for chunk in chain.stream(formatted_prompt):
        yield chunk