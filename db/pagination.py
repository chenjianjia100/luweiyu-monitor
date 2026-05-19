from .connection import get_db_connection


def execute_query_paginated(sql, params=None, page=1, page_size=100):
    """
    执行分页查询
    
    参数:
        sql: SQL语句
        params: 参数元组
        page: 页码（从1开始）
        page_size: 每页记录数
    
    返回:
        (记录列表, 总页数, 总记录数)
    """
    count_sql = f"SELECT COUNT(*) as total FROM ({sql}) as subquery"
    with get_db_connection() as conn:
        cursor = conn.cursor()
        if params:
            cursor.execute(count_sql, params)
        else:
            cursor.execute(count_sql)
        total = cursor.fetchone()['total']

    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    offset = (page - 1) * page_size
    paginated_sql = f"{sql} LIMIT {page_size} OFFSET {offset}"

    with get_db_connection() as conn:
        cursor = conn.cursor()
        if params:
            cursor.execute(paginated_sql, params)
        else:
            cursor.execute(paginated_sql)
        records = cursor.fetchall()

    return records, total_pages, total