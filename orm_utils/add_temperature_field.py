import sqlite3
import config

def add_temperature_field():
    print("Adding temperature field to industry table...")
    
    conn = sqlite3.connect(config.DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("PRAGMA table_info(industry)")
    columns = cursor.fetchall()
    column_names = [col[1] for col in columns]
    
    print("Current columns:", column_names)
    
    if 'temperature' in column_names:
        print("Temperature field already exists")
        conn.close()
        return
    
    try:
        cursor.execute("ALTER TABLE industry ADD COLUMN temperature REAL")
        conn.commit()
        print("Temperature field added successfully")
        
        cursor.execute("PRAGMA table_info(industry)")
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
        print("Error adding temperature field: %s" % e)
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    add_temperature_field()