from flask import Blueprint, render_template, request, redirect, url_for, flash, session
import sqlite3
import config
from functools import wraps
from werkzeug.security import generate_password_hash
import time
import random
from datetime import datetime

bp = Blueprint('user', __name__, url_prefix='/user')


def get_db_connection():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def generate_user_id():
    timestamp = int(time.time() * 1000)
    random_suffix = random.randint(1000, 9999)
    return timestamp + random_suffix


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login_page'))
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM user WHERE id = ?", (session['user_id'],))
        user = cursor.fetchone()
        conn.close()
        if not user or not user['is_staff']:
            flash("无权限访问")
            return redirect(url_for('assistant.toolbox_page'))
        return f(*args, **kwargs)
    return decorated_function


@bp.route("/manage")
@login_required
def manage_user():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, email, address, join_time, is_activate, is_staff FROM user ORDER BY join_time DESC")
    users = cursor.fetchall()
    conn.close()
    
    user_list = []
    for user in users:
        join_time = user['join_time']
        if join_time:
            try:
                if isinstance(join_time, str):
                    join_time = datetime.strptime(join_time, '%Y-%m-%d %H:%M:%S')
                else:
                    join_time = datetime.fromtimestamp(join_time)
                formatted_time = join_time.strftime('%Y-%m-%d %H:%M:%S')
            except:
                formatted_time = str(join_time)
        else:
            formatted_time = '-'
        
        user_list.append({
            'id': user['id'],
            'username': user['username'],
            'email': user['email'],
            'address': user['address'] if user['address'] else '-',
            'join_time': formatted_time,
            'is_activate': bool(user['is_activate']),
            'is_staff': bool(user['is_staff'])
        })
    
    return render_template("user/manage.html", users=user_list)


@bp.route("/add", methods=['POST'])
@login_required
def add_user():
    username = request.form.get('username', '').strip()
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '').strip()
    address = request.form.get('address', '').strip()
    is_activate = request.form.get('is_activate', '1')
    is_staff = request.form.get('is_staff', '0')
    
    if not username or not email or not password:
        flash("用户名、邮箱和密码不能为空")
        return redirect(url_for('user.manage_user'))
    
    if len(username) < 3 or len(username) > 20:
        flash("用户名长度必须在3-20个字符之间")
        return redirect(url_for('user.manage_user'))
    
    if len(password) < 6 or len(password) > 20:
        flash("密码长度必须在6-20个字符之间")
        return redirect(url_for('user.manage_user'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM user WHERE email = ?", (email,))
    existing_user = cursor.fetchone()
    
    if existing_user:
        conn.close()
        flash("该邮箱已被注册")
        return redirect(url_for('user.manage_user'))
    
    try:
        user_id = generate_user_id()
        cursor.execute("""
            INSERT INTO user (id, username, email, password, address, is_activate, is_staff)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (user_id, username, email, generate_password_hash(password), address if address else None, int(is_activate), int(is_staff)))
        conn.commit()
        conn.close()
        flash(f"用户 {username} 创建成功")
    except Exception as e:
        conn.close()
        flash(f"创建用户失败：%s" % str(e))
    
    return redirect(url_for('user.manage_user'))


@bp.route("/toggle_activate/<int:user_id>", methods=['POST'])
@login_required
def toggle_activate(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT is_activate FROM user WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    
    if not user:
        conn.close()
        flash("用户不存在")
        return redirect(url_for('user.manage_user'))
    
    new_status = 0 if user['is_activate'] else 1
    cursor.execute("UPDATE user SET is_activate = ? WHERE id = ?", (new_status, user_id))
    conn.commit()
    conn.close()
    
    action = "启用" if new_status else "禁用"
    flash(f"用户ID {user_id} 已{action}")
    return redirect(url_for('user.manage_user'))


@bp.route("/toggle_staff/<int:user_id>", methods=['POST'])
@login_required
def toggle_staff(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT is_staff FROM user WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    
    if not user:
        conn.close()
        flash("用户不存在")
        return redirect(url_for('user.manage_user'))
    
    new_status = 0 if user['is_staff'] else 1
    cursor.execute("UPDATE user SET is_staff = ? WHERE id = ?", (new_status, user_id))
    conn.commit()
    conn.close()
    
    action = "设为管理员" if new_status else "取消管理员"
    flash(f"用户ID {user_id} 已{action}")
    return redirect(url_for('user.manage_user'))


@bp.route("/delete/<int:user_id>", methods=['POST'])
@login_required
def delete_user(user_id):
    if session.get('user_id') == user_id:
        flash("不能删除自己")
        return redirect(url_for('user.manage_user'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM user WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()
    
    flash(f"用户ID {user_id} 已删除")
    return redirect(url_for('user.manage_user'))
