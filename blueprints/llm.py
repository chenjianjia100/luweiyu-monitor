from flask import Blueprint, render_template, redirect, request, url_for, session, flash, abort
import sqlite3
import config
import time
import random
from decorators import login_required

bp = Blueprint('llm', __name__, url_prefix='/llm')


def generate_llm_id():
    """生成较长的模型ID，格式为时间戳+随机数"""
    timestamp = int(time.time() * 1000)
    random_suffix = random.randint(100000, 999999)
    return timestamp + random_suffix


def get_db_connection():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@bp.route('/manage', methods=['GET'])
@login_required
def manage_llm():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM llm")
    llms = cursor.fetchall()
    conn.close()
    return render_template("llm/manage.html", llms=llms)


@bp.route('/add', methods=['POST'])
@login_required
def add_llm():
    name = request.form.get('name')
    label = request.form.get('label')
    type = request.form.get('type')
    request_type = request.form.get('request_type')
    api_url = request.form.get('api_url')
    api_key = request.form.get('api_key')
    base_url = request.form.get('base_url')
    max_tokens = request.form.get('max_tokens', 5000)
    default = 1 if request.form.get('default') == '1' else 0
    remark = request.form.get('remark')

    llm_id = generate_llm_id()

    conn = get_db_connection()
    cursor = conn.cursor()

    if default:
        cursor.execute('UPDATE llm SET "default" = 0')

    cursor.execute("""
        INSERT INTO llm (id, name, label, type, request_type, api_url, api_key, base_url, max_tokens, "default", remark)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (llm_id, name, label, type, request_type, api_url, api_key, base_url, max_tokens, default, remark))

    conn.commit()
    conn.close()

    flash('模型添加成功')
    return redirect(url_for('llm.manage_llm'))


@bp.route('/edit', methods=['POST'])
@login_required
def edit_llm():
    llm_id = request.form.get('id')
    name = request.form.get('name')
    label = request.form.get('label')
    type = request.form.get('type')
    request_type = request.form.get('request_type')
    api_url = request.form.get('api_url')
    api_key = request.form.get('api_key')
    base_url = request.form.get('base_url')
    max_tokens = request.form.get('max_tokens', 5000)
    default = 1 if request.form.get('default') == '1' else 0
    remark = request.form.get('remark')

    conn = get_db_connection()
    cursor = conn.cursor()

    if default:
        cursor.execute('UPDATE llm SET "default" = 0')

    cursor.execute("""
        UPDATE llm SET name = ?, label = ?, type = ?, request_type = ?, api_url = ?,
                       api_key = ?, base_url = ?, max_tokens = ?, "default" = ?, remark = ?
        WHERE id = ?
    """, (name, label, type, request_type, api_url, api_key, base_url, max_tokens, default, remark, llm_id))

    conn.commit()
    conn.close()

    flash('模型更新成功')
    return redirect(url_for('llm.manage_llm'))


@bp.route('/delete/<int:llm_id>', methods=['POST'])
@login_required
def delete_llm(llm_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM llm WHERE id = ?", (llm_id,))
    conn.commit()
    conn.close()

    flash('模型删除成功')
    return redirect(url_for('llm.manage_llm'))