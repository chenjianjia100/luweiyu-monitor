# -*- coding: utf-8 -*-
"""
OpenAI Chat服务 - 使用LangChain框架
提供流式聊天功能
"""

import os
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate


def create_llm(model_name, api_key, base_url, temperature=0):
    """
    创建ChatOpenAI实例

    参数:
        model_name: 模型名称
        api_key: API密钥
        base_url: 基础URL
        temperature: 温度参数，控制输出的随机性

    返回:
        ChatOpenAI实例
    """
    return ChatOpenAI(
        model=model_name,
        temperature=temperature,
        openai_api_key=api_key,
        base_url=base_url,
        max_tokens=5000
    )


def create_prompt_template():
    """
    创建提示词模板

    返回:
        ChatPromptTemplate实例
    """
    template = """
    你是一个游戏王助手。这张卡片的效果是什么：{message1}
    """
    template = """
    {message1}
    """
    return ChatPromptTemplate.from_messages([
        ("system", "You're an assistant."),
        ("user", template)
    ])


def stream(input_text, model_name=None, api_key=None, base_url=None):
    """
    流式生成聊天响应（使用LangChain框架）

    参数:
        input_text: 用户输入的文本
        model_name: 模型名称（可选，默认使用配置）
        api_key: API密钥（可选）
        base_url: 基础URL（可选）

    返回:
        generator: 流式生成器，逐个返回响应内容
    """
    if not model_name or not api_key or not base_url:
        yield "错误：缺少模型配置信息"
        return

    llm = create_llm(model_name, api_key, base_url, temperature=0)

    prompt_template = create_prompt_template()
    prompt = prompt_template.format(message1=input_text)

    parser = StrOutputParser()

    chain = llm | parser

    for chunk in chain.stream(prompt):
        yield chunk