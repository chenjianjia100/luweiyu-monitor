from .connection import get_db_connection, get_db_transaction


def execute_query(sql, params=None, fetch_one=False, fetch_all=False):
    """
    执行SQL查询
    
    参数:
        sql: SQL语句
        params: 参数元组
        fetch_one: 是否只获取一条记录
        fetch_all: 是否获取所有记录
    
    返回:
        查询结果
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        if params:
            cursor.execute(sql, params)
        else:
            cursor.execute(sql)

        if fetch_one:
            return cursor.fetchone()
        elif fetch_all:
            return cursor.fetchall()
        else:
            conn.commit()
            return cursor.rowcount


def execute_insert(table_name, data):
    """
    执行插入操作
    
    参数:
        table_name: 表名
        data: 字典格式的数据
    
    返回:
        插入的行ID
    """
    columns = ', '.join(data.keys())
    placeholders = ', '.join(['?' for _ in data])
    sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(sql, tuple(data.values()))
        conn.commit()
        return cursor.lastrowid


def execute_update(table_name, data, where_clause, where_params=None):
    """
    执行更新操作
    
    参数:
        table_name: 表名
        data: 字典格式的更新数据
        where_clause: WHERE子句
        where_params: WHERE参数
    
    返回:
        影响的行数
    """
    set_clause = ', '.join([f"{k} = ?" for k in data.keys()])
    sql = f"UPDATE {table_name} SET {set_clause} WHERE {where_clause}"

    params = tuple(data.values())
    if where_params:
        params += tuple(where_params)

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        conn.commit()
        return cursor.rowcount


def execute_delete(table_name, where_clause, where_params=None):
    """
    执行删除操作
    
    参数:
        table_name: 表名
        where_clause: WHERE子句
        where_params: WHERE参数
    
    返回:
        删除的行数
    """
    sql = f"DELETE FROM {table_name} WHERE {where_clause}"

    with get_db_connection() as conn:
        cursor = conn.cursor()
        if where_params:
            cursor.execute(sql, where_params)
        else:
            cursor.execute(sql)
        conn.commit()
        return cursor.rowcount


def execute_batch_insert(table_name, data_list):
    """
    批量插入数据（性能优化）
    
    参数:
        table_name: 表名
        data_list: 数据字典列表
    
    返回:
        插入的行数
    """
    if not data_list:
        return 0

    columns = ', '.join(data_list[0].keys())
    placeholders = ', '.join(['?' for _ in data_list[0]])
    sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.executemany(sql, [tuple(d.values()) for d in data_list])
        conn.commit()
        return cursor.rowcount


def execute_batch_update(table_name, data_list, key_column):
    """
    批量更新数据（性能优化）
    
    参数:
        table_name: 表名
        data_list: 数据字典列表
        key_column: 作为更新条件的列名
    
    返回:
        更新的行数
    """
    if not data_list:
        return 0

    first_item = data_list[0]
    update_columns = [k for k in first_item.keys() if k != key_column]
    set_clause = ', '.join([f"{col} = ?" for col in update_columns])
    sql = f"UPDATE {table_name} SET {set_clause} WHERE {key_column} = ?"

    updated_count = 0
    with get_db_connection() as conn:
        cursor = conn.cursor()
        for data in data_list:
            values = [data[col] for col in update_columns]
            values.append(data[key_column])
            cursor.execute(sql, tuple(values))
            updated_count += cursor.rowcount
        conn.commit()

    return updated_count