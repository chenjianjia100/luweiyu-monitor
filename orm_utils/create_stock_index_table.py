import sqlite3
import os

# 获取数据库路径
db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'monitor_data.db')

# 连接数据库
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 创建股市指数基础信息表
cursor.execute('''
CREATE TABLE IF NOT EXISTS stock_index (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    index_code VARCHAR(50) UNIQUE NOT NULL,
    index_name VARCHAR(100) NOT NULL,
    exchange VARCHAR(50),
    base_date DATE,
    base_point REAL,
    publish_date DATE,
    remark TEXT,
    is_del BOOLEAN DEFAULT 0,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    create_user VARCHAR(100),
    update_time DATETIME,
    update_user VARCHAR(100)
)
''')

# 创建股市指数日频数据表
cursor.execute('''
CREATE TABLE IF NOT EXISTS stock_index_daily_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    index_code VARCHAR(50) NOT NULL,
    date DATE NOT NULL,
    open_point REAL,
    high_point REAL,
    low_point REAL,
    close_point REAL,
    preclose_point REAL,
    daily_change REAL,
    daily_change_percent REAL,
    turnover_rate REAL,
    pe_ttm REAL,
    pb_ratio REAL,
    ps_ratio REAL,
    dividend_yield REAL,
    component_count INTEGER,
    total_market_cap REAL,
    free_market_cap REAL,
    volume REAL,
    amount REAL,
    data_source VARCHAR(255),
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    create_user VARCHAR(100),
    FOREIGN KEY (index_code) REFERENCES stock_index(index_code),
    UNIQUE(index_code, date)
)
''')

# 提交并关闭连接
conn.commit()
conn.close()

print("股市指数表创建成功！")