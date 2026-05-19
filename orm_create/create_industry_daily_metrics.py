import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'monitor_data.db')

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS industry_daily_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            industry_code VARCHAR(50) NOT NULL,
            date DATE NOT NULL,
            component_count INTEGER DEFAULT 0,
            static_pe FLOAT,
            static_pe_percentile FLOAT,
            ttm_pe FLOAT,
            ttm_pe_percentile FLOAT,
            pb_ratio FLOAT,
            pb_ratio_percentile FLOAT,
            static_dividend_yield FLOAT,
            static_dividend_yield_percentile FLOAT,
            temperature FLOAT,
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
            create_user VARCHAR(100),
            FOREIGN KEY (industry_code) REFERENCES industry(industry_code),
            UNIQUE(industry_code, date)
        )
    """)
    
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_industry_daily_date ON industry_daily_metrics(date)
    """)
    
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_industry_daily_code ON industry_daily_metrics(industry_code)
    """)
    
    conn.commit()
    print("Table industry_daily_metrics created successfully")
except Exception as e:
    print(f"Error creating table: {e}")
    conn.rollback()
finally:
    conn.close()