import sqlite3

def add_kline_fields():
    print("Adding K-line fields to etf_daily_metrics table...")
    
    db_path = "e:/BaiduSyncdisk/02-小研究/092-市场温度计/监控程序/luweiyu_monitor/data/monitor_data.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("PRAGMA table_info(etf_daily_metrics)")
    columns = cursor.fetchall()
    column_names = [col[1] for col in columns]
    
    print("Current columns:", column_names)
    
    added_fields = []
    
    fields_to_add = [
        ('open_price', 'REAL', '开盘价'),
        ('high_price', 'REAL', '最高价'),
        ('low_price', 'REAL', '最低价'),
        ('preclose_price', 'REAL', '前收盘价'),
        ('volume', 'REAL', '成交量'),
        ('turnover_rate', 'REAL', '换手率(%)')
    ]
    
    for field_name, field_type, field_desc in fields_to_add:
        if field_name not in column_names:
            try:
                cursor.execute(f"ALTER TABLE etf_daily_metrics ADD COLUMN {field_name} {field_type}")
                added_fields.append(f"{field_name} ({field_desc})")
                print(f"{field_name} ({field_desc}) added successfully")
            except Exception as e:
                print(f"Error adding {field_name} field: {e}")
                conn.rollback()
        else:
            print(f"{field_name} ({field_desc}) already exists")
    
    if added_fields:
        conn.commit()
        
        cursor.execute("PRAGMA table_info(etf_daily_metrics)")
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
    print("\nDone!")

if __name__ == "__main__":
    add_kline_fields()