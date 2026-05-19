# -*- coding: utf-8 -*-
"""
火山方舟 API 网页解析示例
框架：OpenAI 最新 Responses API
功能：调用豆包解析指定网页内容
"""

# 1. 导入依赖库
from openai import OpenAI

# ======================== 【核心配置区】 所有可修改参数集中在这里 ========================
# 你的火山方舟API Key（直接用你可用的）
API_KEY = "ark-21953a4b-c8e2-4f24-88f2-b8c742c56ef9-742cb"
# 你亲测可用的模型名称
MODEL = "doubao-seed-2-0-pro-260215"
# 火山方舟固定接口地址（无需修改）
BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"
# 目标解析网页（你指定的乐咕乐股）
TARGET_URL = "https://legulegu.com/stockdata/sw-industry-overview"
# 提问指令（让模型解析并总结网页）
USER_PROMPT = """
请解析这个网页的内容，总结申万一级行业概览信息：https://legulegu.com/stockdata/sw-industry-overview
只输出行业信息，包含PE等指标，按json格式输出
"""
# ======================================================================================

# 2. 初始化 API 客户端（固定结构）
client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY,
)

# 3. 构造请求输入（纯文本格式，简洁通用）
input_messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "input_text",
                "text": USER_PROMPT
            }
        ]
    }
]

# 4. 调用火山方舟 API（完全沿用你能跑通的框架）
print("🔍 正在调用豆包解析网页，请稍候...")
response = client.responses.create(
    model=MODEL,
    input=input_messages
)

# 5. 格式化输出结果（可读性强，提取核心回答）
print("\n" + "="*60)
print("📊 网页解析结果")
print("="*60)
# 提取模型返回的核心文本内容
result_content = response.output_text
print(result_content)