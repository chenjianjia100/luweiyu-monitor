from flask import Blueprint, render_template, redirect, request, g, url_for, flash, abort
from .forms import SoftwareForm
from models import SoftwareModel
from exts import db

bp = Blueprint('assistant', __name__, url_prefix='/assistant')




@bp.route("/", methods=['GET', 'POST'])
def toolbox_page():
    return render_template('assistant/assistant.html')


@bp.route("/software", methods=['GET', 'POST'])
def software_page():
    softwares = SoftwareModel.query.all()
    return render_template('assistant/as_software.html', softwares=softwares)

@bp.route("/software/add", methods=['GET', 'POST'])
def software_add():
    if request.method == 'GET':
        return render_template('assistant/as_software_add.html')
    else:
        # 注册表单验证：flask-wtf:wtforms
        # from .forms import RegisterForm
        form = SoftwareForm(request.form)
        if form.validate():
            title = form.title.data
            content = form.content.data
            link = form.link.data
            label = form.label.data
            category = form.category.data
            img_path = form.img_path.data

            software = SoftwareModel(title=title, content=content, link=link, label=label, category=category)
            db.session.add(software)
            db.session.commit()
            # 注册成功时，跳转到登陆页面
            # url_for里，写的是视图函数的名称（url_for是视图函数转换为url）
            return redirect(url_for('assistant.software_add'))
        else:
            # 注册失败时，还是返回注册页面
            # todo: 此处应该加注册失败时的消息提示
            flash("注册信息不符合要求")
            return redirect(url_for('assistant.software_add'))
            # return render_template("register.html", error_message=error_message)
            # return redirect(url_for('auth.register_page'))