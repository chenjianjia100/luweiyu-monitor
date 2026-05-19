import sqlite3

def add_value_level_field():
    print("Adding value_level field to industry_daily_metrics table...")
    
    db_path = "e:/BaiduSyncdisk/02-小研究/092-市场温度计/监控程序/luweiyu_monitor/data/monitor_data.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("PRAGMA table_info(industry_daily_metrics)")
    columns = cursor.fetchall()
    column_names = [col[1] for col in columns]
    
    print("Current columns:", column_names)
    
    if 'value_level' in column_names:
        print("Value_level field already exists")
        conn.close()
        return
    
    try:
        cursor.execute("ALTER TABLE industry_daily_metrics ADD COLUMN value_level TEXT")
        conn.commit()
        print("Value_level field added successfully")
        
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
                props.append("DEFAULT %s" % default_val)
            print("  - %s (%s) %s" % (name, col_type, " ".join(props)))
        
    except Exception as e:
        print("Error adding value_level field: %s" % e)
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    add_value_level_field()