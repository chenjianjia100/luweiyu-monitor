import sqlite3

def add_roe_and_source_fields():
    print("Adding ROE and data_source fields to industry_daily_metrics table...")
    
    db_path = "e:/BaiduSyncdisk/02-小研究/092-市场温度计/监控程序/luweiyu_monitor/data/monitor_data.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("PRAGMA table_info(industry_daily_metrics)")
    columns = cursor.fetchall()
    column_names = [col[1] for col in columns]
    
    print("Current columns:", column_names)
    
    added_fields = []
    
    if 'roe' not in column_names:
        try:
            cursor.execute("ALTER TABLE industry_daily_metrics ADD COLUMN roe REAL")
            added_fields.append("roe")
            print("ROE field added successfully")
        except Exception as e:
            print("Error adding ROE field: %s" % e)
            conn.rollback()
    else:
        print("ROE field already exists")
    
    if 'data_source' not in column_names:
        try:
            cursor.execute("ALTER TABLE industry_daily_metrics ADD COLUMN data_source TEXT")
            added_fields.append("data_source")
            print("data_source field added successfully")
        except Exception as e:
            print("Error adding data_source field: %s" % e)
            conn.rollback()
    else:
        print("data_source field already exists")
    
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
                props.append("DEFAULT %s" % default_val)
            print("  - %s (%s) %s" % (name, col_type, " ".join(props)))
    
    conn.close()

if __name__ == "__main__":
    add_roe_and_source_fields()
