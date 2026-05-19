import sqlite3
import json
import time
import random

# 数据库路径
db_path = r"e:\BaiduSyncdisk\02-小研究\092-市场温度计\监控程序\luweiyu_monitor\data\monitor_data.db"

# JSON文件路径
json_path = r"e:\BaiduSyncdisk\02-小研究\092-市场温度计\监控程序\luweiyu_monitor\参考\llm_model.json"


def generate_llm_id():
    """生成较长的模型ID，格式为时间戳+随机数"""
    timestamp = int(time.time() * 1000)
    random_suffix = random.randint(100000, 999999)
    return timestamp + random_suffix


# 读取JSON文件
with open(json_path, 'r', encoding='utf-8') as f:
    data = json.load(f)

# 连接数据库
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 确保表存在
create_table_sql = """
CREATE TABLE IF NOT EXISTS llm (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    label TEXT NOT NULL UNIQUE,
    type TEXT NOT NULL,
    request_type TEXT NOT NULL,
    api_url TEXT,
    api_key TEXT,
    base_url TEXT,
    max_tokens INTEGER DEFAULT 5000,
    "default" BOOLEAN NOT NULL DEFAULT 0,
    remark TEXT
);
"""
cursor.execute(create_table_sql)

# 检查max_tokens列是否存在，不存在则添加
cursor.execute("PRAGMA table_info(llm)")
columns = [col[1] for col in cursor.fetchall()]
if 'max_tokens' not in columns:
    cursor.execute("ALTER TABLE llm ADD COLUMN max_tokens INTEGER DEFAULT 5000")
    print("已添加 max_tokens 列")

# 插入数据
insert_sql = """
INSERT OR REPLACE INTO llm (id, name, label, type, request_type, api_url, api_key, base_url, max_tokens, "default", remark)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
"""

llm_models = data['llm_models']
for model in llm_models:
    llm_id = generate_llm_id()
    row_data = (
        llm_id,
        model['name'],
        model['label'],
        model['type'],
        model['request_type'],
        model['api_url'],
        model['api_key'],
        model['base_url'],
        model.get('max_tokens', 5000),
        model['default'],
        model['remark']
    )
    cursor.execute(insert_sql, row_data)
    print(f"插入模型: {model['name']} (ID: {llm_id})")

conn.commit()
print("所有数据插入成功")

# 验证插入
cursor.execute("SELECT id, name, label FROM llm")
results = cursor.fetchall()
print("\n数据库中已有的模型：")
for row in results:
    print(f"ID: {row[0]}, 名称: {row[1]}, 标签: {row[2]}")

# 关闭连接
conn.close()