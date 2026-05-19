# -*- coding: utf-8 -*-
"""
豆包LLM服务
使用火山方舟API调用豆包解析乐咕乐股行业数据
"""

from openai import OpenAI


API_KEY = "ark-21953a4b-c8e2-4f24-88f2-b8c742c56ef9-742cb"
MODEL = "doubao-seed-2-0-pro-260215"
BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"
TARGET_URL = "https://legulegu.com/stockdata/sw-industry-overview"

client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY,
)


def fetch_industry_data():
    """
    从乐咕乐股获取申万一级行业数据

    返回:
        str: 豆包解析后的行业数据文本
    """
    user_prompt = """
请解析这个网页的内容，总结申万一级行业概览信息：https://legulegu.com/stockdata/sw-industry-overview
只输出行业信息，包含PE等指标，按json格式输出
"""
    input_messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "input_text",
                    "text": user_prompt
                }
            ]
        }
    ]

    response = client.responses.create(
        model=MODEL,
        input=input_messages
    )

    return response.output_text


def parse_industry_data_to_list(json_text):
    """
    解析豆包返回的JSON格式行业数据

    参数:
        json_text: 豆包返回的JSON文本

    返回:
        list: 行业数据列表
    """
    import json
    import re

    try:
        json_text = json_text.strip()
        if json_text.startswith('```'):
            lines = json_text.split('\n')
            json_lines = [line for line in lines if not line.startswith('```')]
            json_text = '\n'.join(json_lines)

        data = json.loads(json_text)

        if isinstance(data, list):
            return data
        elif isinstance(data, dict) and 'industries' in data:
            return data['industries']
        else:
            return []
    except json.JSONDecodeError as e:
        print(f"JSON解析失败: {e}")
        return []


def fetch_and_parse_industry_data():
    """
    获取并解析行业数据

    返回:
        tuple: (原始数据文本, 行业数据列表)
    """
    raw_data = fetch_industry_data()
    parsed_data = parse_industry_data_to_list(raw_data)
    return raw_data, parsed_data


def fetch_stock_index_data():
    """
    从乐咕乐股获取股市指数数据

    返回:
        str: 豆包解析后的指数数据文本
    """
    user_prompt = """
请解析这个网页的内容，总结股市指数概览信息：https://legulegu.com/stockdata/market-index
只输出指数信息，包含PE等指标，按json格式输出
"""
    input_messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "input_text",
                    "text": user_prompt
                }
            ]
        }
    ]

    response = client.responses.create(
        model=MODEL,
        input=input_messages
    )

    return response.output_text


def parse_stock_index_data_to_list(json_text):
    """
    解析豆包返回的JSON格式指数数据

    参数:
        json_text: 豆包返回的JSON文本

    返回:
        list: 指数数据列表
    """
    import json
    import re

    try:
        json_text = json_text.strip()
        if json_text.startswith('```'):
            lines = json_text.split('\n')
            json_lines = [line for line in lines if not line.startswith('```')]
            json_text = '\n'.join(json_lines)

        data = json.loads(json_text)

        if isinstance(data, list):
            return data
        elif isinstance(data, dict) and 'indexes' in data:
            return data['indexes']
        else:
            return []
    except json.JSONDecodeError as e:
        print(f"JSON解析失败: {e}")
        return []


def fetch_and_parse_stock_index_data():
    """
    获取并解析股市指数数据

    返回:
        tuple: (原始数据文本, 指数数据列表)
    """
    raw_data = fetch_stock_index_data()
    parsed_data = parse_stock_index_data_to_list(raw_data)
    return raw_data, parsed_data


# if __name__ == "__main__":
#     print("正在从乐咕乐股获取行业数据...")
#     result = fetch_industry_data()
#     print("\n原始返回结果:")
#     print(result)

#     print("\n\n解析后的数据:")
#     parsed = parse_industry_data_to_list(result)
#     for item in parsed:
#         print(item)