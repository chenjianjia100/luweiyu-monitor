import sqlite3
import os

# 获取数据库路径
db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'monitor_data.db')

# 连接数据库
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 添加新字段
fields_to_add = [
    ('pe_static', 'REAL'),              # 静态市盈率
    ('pe_static_percentile', 'REAL'),   # 静态市盈率百分位(%)
    ('pe_ttm_percentile', 'REAL'),      # 滚动市盈率百分位(%)
    ('pb_ratio_percentile', 'REAL'),    # 市净率百分位(%)
    ('ps_ratio_percentile', 'REAL'),    # 市销率百分位(%)
]

for field_name, field_type in fields_to_add:
    try:
        cursor.execute(f"ALTER TABLE stock_index_daily_metrics ADD COLUMN {field_name} {field_type}")
        print(f"成功添加字段: {field_name}")
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e):
            print(f"字段 {field_name} 已存在，跳过")
        else:
            raise

# 提交并关闭连接
conn.commit()
conn.close()

print("字段添加完成！")