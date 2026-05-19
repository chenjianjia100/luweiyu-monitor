import sqlite3
import os

DB_PATH = r"e:\BaiduSyncdisk\02-小研究\092-市场温度计\监控程序\luweiyu_monitor\data\monitor_data.db"


def add_baostock_fields():
    print("Connecting to database: %s" % DB_PATH)

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # 添加缺失的字段
        fields_to_add = [
            ('adjustflag', 'INTEGER'),      # 复权状态: 1=后复权 2=前复权 3=不复权
            ('tradestatus', 'INTEGER'),     # 交易状态: 1=正常交易 0=停牌
            ('ps_ttm', 'REAL'),             # 滚动市销率
            ('pcf_ncf_ttm', 'REAL'),        # 滚动市现率
            ('is_st', 'INTEGER'),           # 是否ST股: 1=是ST 0=不是ST
        ]

        print("Adding fields to etf_daily_metrics table...")
        for field_name, field_type in fields_to_add:
            try:
                cursor.execute(f"ALTER TABLE etf_daily_metrics ADD COLUMN {field_name} {field_type}")
                print(f"  - Added field: {field_name} ({field_type})")
            except sqlite3.OperationalError as e:
                if "duplicate column name" in str(e):
                    print(f"  - Field {field_name} already exists, skipping")
                else:
                    raise

        conn.commit()
        print("\nFields added successfully!")

        verify_table()

    except Exception as e:
        print(f"Error adding fields: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if conn:
            conn.close()


def verify_table():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        print("\n" + "=" * 60)
        print("Table: etf_daily_metrics")
        print("=" * 60)

        cursor.execute("PRAGMA table_info(etf_daily_metrics)")
        columns = cursor.fetchall()

        print(f"Column count: {len(columns)}")
        print("Columns:")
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

    except Exception as e:
        print(f"Error verifying table structure: {e}")


if __name__ == "__main__":
    print("=" * 60)
    print("Add baostock fields to etf_daily_metrics table")
    print("=" * 60)

    if not os.path.exists(DB_PATH):
        print(f"Error: Database file not found at {DB_PATH}")
        exit(1)

    add_baostock_fields()

    print("\n" + "=" * 60)
