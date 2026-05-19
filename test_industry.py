import sqlite3
import config
from datetime import datetime

def test_industry_table():
    print("Testing industry table...")
    
    conn = sqlite3.connect(config.DB_PATH)
    cursor = conn.cursor()
    
    test_code = "TEST001"
    
    cursor.execute("SELECT * FROM industry WHERE industry_code = ?", (test_code,))
    existing = cursor.fetchone()
    if existing:
        cursor.execute("DELETE FROM industry WHERE industry_code = ?", (test_code,))
        conn.commit()
        print("Removed existing test industry")
    
    cursor.execute("""
        INSERT INTO industry (
            industry_code, industry_name, component_count,
            static_pe, static_pe_percentile, ttm_pe, ttm_pe_percentile,
            pb_ratio, pb_ratio_percentile, static_dividend_yield,
            static_dividend_yield_percentile, is_del, create_time, create_user
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        test_code, "测试行业", 100,
        15.5, 45.2, 16.8, 48.3,
        2.3, 35.6, 3.2, 55.8,
        0, datetime.now(), "admin"
    ))
    
    conn.commit()
    
    cursor.execute("SELECT * FROM industry WHERE industry_code = ?", (test_code,))
    industry = cursor.fetchone()
    
    if industry:
        print("Industry inserted successfully:")
        print("  ID:", industry[0])
        print("  Industry Code:", industry[1])
        print("  Industry Name:", industry[2])
        print("  Component Count:", industry[3])
        print("  Static PE:", industry[4])
        print("  Static PE Percentile:", industry[5])
        print("  TTM PE:", industry[6])
        print("  TTM PE Percentile:", industry[7])
        print("  PB Ratio:", industry[8])
        print("  PB Ratio Percentile:", industry[9])
        print("  Static Dividend Yield:", industry[10])
        print("  Static Dividend Yield Percentile:", industry[11])
        print("  Is Deleted:", bool(industry[12]))
        print("  Create Time:", industry[13])
        print("  Create User:", industry[14])
    else:
        print("Failed to insert industry")
    
    cursor.execute("DELETE FROM industry WHERE industry_code = ?", (test_code,))
    conn.commit()
    conn.close()
    
    print("\nIndustry table test completed!")

if __name__ == "__main__":
    test_industry_table()