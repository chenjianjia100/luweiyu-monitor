from flask import Blueprint, render_template, redirect, request, url_for, session, flash, abort
from .forms import RegisterForm, LoginForm
from werkzeug.security import generate_password_hash, check_password_hash
from decorators import login_required
import sqlite3
import config
from datetime import datetime
import time
import random

bp = Blueprint('auth', __name__, url_prefix='/auth')


def get_db_connection():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@bp.route('/login', methods=['GET', 'POST'])
def login_page():
    if request.method == 'GET':
        return render_template("auth/login.html")
    if request.method == 'POST':
        form = LoginForm(request.form)
        if form.validate():
            email = form.email.data
            password = form.password.data
            
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM user WHERE email = ?", (email,))
            user = cursor.fetchone()
            conn.close()
            
            if user and check_password_hash(user['password'], password):
                if user['is_activate']:
                    session['user_id'] = user['id']
                    return redirect(url_for('assistant.toolbox_page'))
                else:
                    flash("该用户已被禁用！")
                    return render_template("auth/login.html")
            else:
                flash("用户不存在或者密码错误！")
                return render_template("auth/login.html")
        else:
            print(form.errors)
            return render_template("auth/login.html")


def generate_user_id():
    timestamp = int(time.time() * 1000)
    random_suffix = random.randint(1000, 9999)
    return timestamp + random_suffix


@bp.route("/register", methods=['GET', 'POST'])
def register_page():
    if request.method == 'GET':
        return render_template("auth/register.html")
    else:
        form = RegisterForm(request.form)
        if form.validate():
            email = form.email.data
            username = form.username.data
            password = form.password.data
            
            user_id = generate_user_id()
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute("""
                    INSERT INTO user (id, username, email, password, join_time, is_activate, is_staff)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (user_id, username, email, generate_password_hash(password), datetime.now(), 1, 0))
                conn.commit()
                conn.close()
                
                return redirect(url_for('auth.login_page'))
            except sqlite3.IntegrityError:
                conn.close()
                flash("该邮箱已被注册！")
                return render_template("auth/register.html")
            except Exception as e:
                conn.close()
                flash("注册失败：%s" % str(e))
                return render_template("auth/register.html")
        else:
            flash("注册信息不符合要求")
            return render_template("auth/register.html")


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('auth.login_page'))