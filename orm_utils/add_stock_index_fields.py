import sqlite3

def add_stock_index_fields():
    print("Adding new fields to stock_index table...")
    
    db_path = "e:/BaiduSyncdisk/02-小研究/092-市场温度计/监控程序/luweiyu_monitor/data/monitor_data.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 查看当前表结构
    cursor.execute("PRAGMA table_info(stock_index)")
    columns = cursor.fetchall()
    column_names = [col[1] for col in columns]
    
    print("Current columns:", column_names)
    
    # 要添加的字段列表
    fields_to_add = [
        ('index_type', 'TEXT', '指数类型'),
        ('index_scale', 'TEXT', '规模分类'),
        ('growth_style', 'TEXT', '成长性'),
        ('comment', 'TEXT', '评价')
    ]
    
    for field_name, field_type, field_desc in fields_to_add:
        if field_name in column_names:
            print(f"{field_desc}({field_name}) 字段已存在，跳过")
            continue
        
        try:
            cursor.execute(f"ALTER TABLE stock_index ADD COLUMN {field_name} {field_type}")
            print(f"成功添加 {field_desc}({field_name}) 字段")
        except Exception as e:
            print(f"添加 {field_desc}({field_name}) 字段失败: {e}")
            conn.rollback()
            conn.close()
            return
    
    conn.commit()
    
    # 显示更新后的表结构
    cursor.execute("PRAGMA table_info(stock_index)")
    columns = cursor.fetchall()
    print("\n更新后的表结构:")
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
    print("\n所有字段添加完成！")

if __name__ == "__main__":
    add_stock_index_fields()