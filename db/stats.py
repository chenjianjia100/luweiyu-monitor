from .connection import get_db_connection
from .utils import check_db_exists


def get_data_statistics():
    """
    获取数据统计信息
    
    返回:
        统计信息字典
    """
    stats = {}

    if not check_db_exists():
        return stats

    with get_db_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                COUNT(*) as user_count,
                SUM(CASE WHEN is_staff = 1 THEN 1 ELSE 0 END) as staff_count,
                SUM(CASE WHEN is_activate = 1 THEN 1 ELSE 0 END) as active_count
            FROM user
        """)
        user_stats = cursor.fetchone()
        stats['users'] = dict(user_stats) if user_stats else {}

        cursor.execute("""
            SELECT
                COUNT(*) as question_count
            FROM question
        """)
        question_stats = cursor.fetchone()
        stats['questions'] = dict(question_stats) if question_stats else {}

        cursor.execute("""
            SELECT
                COUNT(*) as answer_count
            FROM answer
        """)
        answer_stats = cursor.fetchone()
        stats['answers'] = dict(answer_stats) if answer_stats else {}

        cursor.execute("""
            SELECT
                COUNT(*) as software_count,
                SUM(CASE WHEN is_show = 1 THEN 1 ELSE 0 END) as show_count
            FROM software
        """)
        software_stats = cursor.fetchone()
        stats['software'] = dict(software_stats) if software_stats else {}

        cursor.execute("""
            SELECT
                COUNT(*) as captcha_count,
                SUM(CASE WHEN used = 1 THEN 1 ELSE 0 END) as used_count
            FROM email_captcha
        """)
        captcha_stats = cursor.fetchone()
        stats['email_captchas'] = dict(captcha_stats) if captcha_stats else {}

    return stats