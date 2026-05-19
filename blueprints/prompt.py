from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
import sqlite3
import config
import random
import time
from datetime import datetime

bp = Blueprint('prompt', __name__, url_prefix='/prompt')


def get_db_connection():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def generate_id():
    """
    生成随机的长数字ID
    由时间戳和随机数组成，确保唯一性
    """
    timestamp = int(time.time() * 1000)
    random_part = random.randint(100000, 999999)
    return int(f"{timestamp}{random_part}")


@bp.route("/")
def manage_prompt():
    """
    提示词管理首页
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, title, content, remark, create_time 
        FROM prompt 
        WHERE is_del = 0 
        ORDER BY create_time DESC
    """)
    prompts = cursor.fetchall()
    
    conn.close()
    
    return render_template("prompt/manage.html", prompts=prompts)


@bp.route("/add", methods=['GET', 'POST'])
def add_prompt():
    """
    添加提示词
    """
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        remark = request.form.get('remark', '').strip()
        
        if not title:
            flash('请输入标题', 'error')
            return redirect(url_for('prompt.add_prompt'))
        
        if not content:
            flash('请输入内容', 'error')
            return redirect(url_for('prompt.add_prompt'))
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO prompt (id, title, content, remark, create_time)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (generate_id(), title, content, remark))
        
        conn.commit()
        conn.close()
        
        flash('提示词添加成功', 'success')
        return redirect(url_for('prompt.manage_prompt'))
    
    return render_template("prompt/add.html")


@bp.route("/edit/<int:prompt_id>", methods=['GET', 'POST'])
def edit_prompt(prompt_id):
    """
    编辑提示词
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM prompt WHERE id = ? AND is_del = 0", (prompt_id,))
    prompt = cursor.fetchone()
    
    if not prompt:
        conn.close()
        flash('提示词不存在', 'error')
        return redirect(url_for('prompt.manage_prompt'))
    
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        remark = request.form.get('remark', '').strip()
        
        if not title:
            flash('请输入标题', 'error')
            conn.close()
            return redirect(url_for('prompt.edit_prompt', prompt_id=prompt_id))
        
        if not content:
            flash('请输入内容', 'error')
            conn.close()
            return redirect(url_for('prompt.edit_prompt', prompt_id=prompt_id))
        
        cursor.execute("""
            UPDATE prompt 
            SET title = ?, content = ?, remark = ?, update_time = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (title, content, remark, prompt_id))
        
        conn.commit()
        conn.close()
        
        flash('提示词更新成功', 'success')
        return redirect(url_for('prompt.manage_prompt'))
    
    conn.close()
    return render_template("prompt/edit.html", prompt=prompt)


@bp.route("/delete/<int:prompt_id>", methods=['POST'])
def delete_prompt(prompt_id):
    """
    删除提示词（软删除）
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM prompt WHERE id = ? AND is_del = 0", (prompt_id,))
    prompt = cursor.fetchone()
    
    if not prompt:
        conn.close()
        flash('提示词不存在', 'error')
        return redirect(url_for('prompt.manage_prompt'))
    
    cursor.execute("""
        UPDATE prompt 
        SET is_del = 1, update_time = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (prompt_id,))
    
    conn.commit()
    conn.close()
    
    flash('提示词删除成功', 'success')
    return redirect(url_for('prompt.manage_prompt'))


@bp.route("/copy/<int:prompt_id>")
def copy_prompt(prompt_id):
    """
    复制提示词内容到剪贴板（返回JSON供前端处理）
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT content FROM prompt WHERE id = ? AND is_del = 0", (prompt_id,))
    result = cursor.fetchone()
    
    conn.close()
    
    if not result:
        return jsonify({'success': False, 'message': '提示词不存在'})
    
    return jsonify({
        'success': True,
        'data': result['content']
    })