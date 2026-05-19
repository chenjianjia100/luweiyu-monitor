from functools import wraps
from flask import redirect, url_for, g, abort, flash


# def login_required(func):
#     # 保留function的信息
#     @wraps(func)
#     def wrapper(*args, **kwargs):
#         if g.user:
#             return func(*args, **kwargs)
#         else:
#             return redirect(url_for('auth.login_page'))
#
#     return wrapper

def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not g.user:
            flash("请先进行登录")
            return redirect(url_for("auth.login_page"))
        elif not g.user['is_activate']:
            flash("该用户已被禁用！")
            return redirect(url_for("auth.login_page"))
        else:
            return func(*args, **kwargs)

    return wrapper
