# -*- coding: utf-8 -*-
"""
OpenAI Chat服务
提供流式聊天功能
"""

from openai import OpenAI as OpenAIClient
from langchain import PromptTemplate

API_KEY = "sk-A2fmTe9mSCk6ZoleAdkFLNiCqQ5FHRdkRcm5aAqttxnl2iBQ"
BASE_URL = "https://api.chatanywhere.com.cn"

client = OpenAIClient(
    api_key=API_KEY,
    base_url=BASE_URL
)


def prompt(message):
    """
    生成聊天提示词模板
    
    参数:
        message: 用户输入的消息
    
    返回:
        str: 格式化后的提示词
    """
    template = """
    我真的很想去{location}旅行。我应该在那里做什么?
    """
    prompt = PromptTemplate(
        input_variables=["location"],
        template=template,
    )
    final_prompt = prompt.format(location=message)
    return final_prompt


def stream(input_text):
    """
    流式生成聊天响应
    
    参数:
        input_text: 用户输入的文本
    
    返回:
        generator: 流式生成器，逐个返回响应内容
    """
    completion = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You're an assistant."},
            {"role": "user", "content": f"{prompt(input_text)}"},
        ],
        stream=True,
        max_tokens=500,
        temperature=0
    )
    for line in completion:
        if line.choices[0].delta.content:
            yield line.choices[0].delta.content