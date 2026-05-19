import sqlite3

def add_valuation_fields():
    """
    给 industry_daily_metrics 表添加估值相关字段
    """
    print("Adding valuation fields to industry_daily_metrics table...")
    
    db_path = "e:/BaiduSyncdisk/02-小研究/092-市场温度计/监控程序/luweiyu_monitor/data/monitor_data.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("PRAGMA table_info(industry_daily_metrics)")
    columns = cursor.fetchall()
    column_names = [col[1] for col in columns]
    
    print("Current columns:", column_names)
    
    added_fields = []
    
    # 定义要添加的估值字段和类型
    valuation_fields = [
        ('ps_ratio', 'REAL', '市销率'),
        ('ps_ratio_percentile', 'REAL', '市销率百分位'),
        ('ev_to_ebitda', 'REAL', 'EV/EBITDA'),
        ('ev_to_ebitda_percentile', 'REAL', 'EV/EBITDA百分位'),
        ('peg_ratio', 'REAL', 'PEG比率'),
        ('pcf_ratio', 'REAL', '市现率'),
        ('pcf_ratio_percentile', 'REAL', '市现率百分位'),
    ]
    
    for field_name, field_type, field_desc in valuation_fields:
        if field_name not in column_names:
            try:
                cursor.execute(f"ALTER TABLE industry_daily_metrics ADD COLUMN {field_name} {field_type}")
                added_fields.append(field_name)
                print(f"[OK] {field_name} ({field_desc}) added successfully")
            except Exception as e:
                print(f"[ERROR] Error adding {field_name}: {e}")
                conn.rollback()
        else:
            print(f"[SKIP] {field_name} ({field_desc}) already exists")
    
    if added_fields:
        conn.commit()
        
        cursor.execute("PRAGMA table_info(industry_daily_metrics)")
        columns = cursor.fetchall()
        print("\nUpdated table structure:")
        for col in columns:
            col_id, name, col_type, not_null, default_val, pk = col
            props = []
            if not_null:
                props.append("NOT NULL")
            if pk:
                props.append("PRIMARY KEY")
            if default_val:
                props.append(f"DEFAULT {default_val}")
            print(f"  - {name} ({col_type}) {' '.join(props)}")
    
    conn.close()
    print(f"\nDone! Added {len(added_fields)} fields.")

if __name__ == "__main__":
    add_valuation_fields()
