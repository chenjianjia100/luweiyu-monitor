import wtforms
from wtforms import validators
from wtforms.validators import Email, Length, EqualTo, InputRequired, ValidationError
import sqlite3
import config


def get_db_connection():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


class RegisterForm(wtforms.Form):
    email = wtforms.StringField(validators=[Email(message="邮箱格式错误！")])
    username = wtforms.StringField(validators=[Length(min=3, max=20, message="用户名格式错误！")])
    password = wtforms.StringField(validators=[Length(min=6, max=20, message="密码至少需要6位！")])
    password_confirm = wtforms.StringField(validators=[validators.EqualTo('password', message="两次密码必须相同！")])

    def validate_email(self, field):
        email = field.data
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM user WHERE email = ?", (email,))
        user = cursor.fetchone()
        conn.close()
        if user is not None:
            raise wtforms.ValidationError("该邮箱已经被注册！")


class LoginForm(wtforms.Form):
    email = wtforms.StringField(validators=[Email(message="邮箱格式错误！")])
    password = wtforms.StringField(validators=[Length(min=6, max=20, message="密码至少需要6位！")])


class QuestionForm(wtforms.Form):
    title = wtforms.StringField(validators=[Length(min=1, max=100, message="标题格式错误！")])
    content = wtforms.StringField(validators=[Length(min=1, message="内容格式错误！")])


class AnswerForm(wtforms.Form):
    content = wtforms.StringField(validators=[Length(min=1)])
    question_id = wtforms.IntegerField(validators=[InputRequired(message="必须要传入问题id！")])


class SoftwareForm(wtforms.Form):
    title = wtforms.StringField(validators=[Length(min=1)])
    content = wtforms.StringField(validators=[Length(min=1)])
    link = wtforms.StringField(validators=[Length(min=1)])
    label = wtforms.StringField(validators=[Length(min=1)])
    category = wtforms.StringField(validators=[Length(min=1)])
    img_path = wtforms.StringField(validators=[Length(min=1)])