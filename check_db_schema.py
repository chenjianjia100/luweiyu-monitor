import sqlite3
import config

conn = sqlite3.connect(config.DB_PATH)
cursor = conn.cursor()

cursor.execute("PRAGMA table_info(user)")
columns = cursor.fetchall()
print("Current user table structure:")
for col in columns:
    print(f"  {col[1]} ({col[2]})")

column_names = [col[1] for col in columns]

if 'is_staff' not in column_names:
    print("\nAdding 'is_staff' column...")
    cursor.execute("ALTER TABLE user ADD COLUMN is_staff INTEGER DEFAULT 0")
    conn.commit()
    print("Added 'is_staff' column")

if 'address' not in column_names:
    print("\nAdding 'address' column...")
    cursor.execute("ALTER TABLE user ADD COLUMN address TEXT")
    conn.commit()
    print("Added 'address' column")

conn.close()
print("\nDatabase schema check completed!")