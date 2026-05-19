import sqlite3
import os

# 数据库路径
db_path = r"e:\BaiduSyncdisk\02-小研究\092-市场温度计\监控程序\luweiyu_monitor\data\monitor_data.db"

# 连接数据库
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 创建 llm 表
create_table_sql = """
CREATE TABLE IF NOT EXISTS llm (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    label TEXT NOT NULL,
    type TEXT NOT NULL,
    request_type TEXT NOT NULL,
    api_url TEXT,
    api_key TEXT,
    base_url TEXT,
    "default" BOOLEAN NOT NULL DEFAULT 0,
    remark TEXT
);
"""

cursor.execute(create_table_sql)
conn.commit()
print("表创建成功")

# 插入数据
insert_sql = """
INSERT OR REPLACE INTO llm (id, name, label, type, request_type, api_url, api_key, base_url, "default", remark)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
"""

data = (
    2,
    "gpt-3.5-turbo",
    "gpt-3.5-turbo(代理)",
    "chat",
    "openai",
    "",
    "sk-A2fmTe9mSCk6ZoleAdkFLNiCqQ5FHRdkRcm5aAqttxnl2iBQ",
    "https://api.chatanywhere.com.cn",
    True,
    "来自chatanywhere的代理模型"
)

cursor.execute(insert_sql, data)
conn.commit()
print("数据插入成功")

# 验证插入
cursor.execute("SELECT * FROM llm WHERE id = ?", (2,))
result = cursor.fetchone()
print("插入的数据：")
print(result)

# 关闭连接
conn.close()