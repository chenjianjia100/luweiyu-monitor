from flask import Blueprint, render_template, redirect, request, g, url_for
from .forms import QuestionForm, AnswerForm
from models import QuestionModel, AnswerModel
from exts import db
from decorators import login_required

bp = Blueprint('qa', __name__, url_prefix='/qa')


# @bp.route('/')
# def home_page():
#     return "我是首页"
@bp.route('list', methods=['GET', 'POST'])
def qa_list():
    # 按时间倒序排序
    questions = QuestionModel.query.order_by(QuestionModel.create_time.desc()).all()

    return render_template('question/qa_list.html', questions=questions)


@bp.route('detail/<qa_id>')
def qa_detail(qa_id):
    question = QuestionModel.query.get(qa_id)
    return render_template('question/qa_detail.html', question=question)


@bp.route('public', methods=['GET', 'POST'])
@login_required
def qa_public_question():
    if request.method == 'GET':
        return render_template("question/qa_public.html")
    if request.method == 'POST':
        form = QuestionForm(request.form)
        if form.validate():
            title = form.title.data
            content = form.content.data
            question = QuestionModel(title=title, content=content, author=g.user)
            db.session.add(question)
            db.session.commit()
            # todo: 跳转到这篇问答的详情页
            return redirect(url_for('qa.qa_list'))
        else:
            print(form.errors)
            return redirect(url_for('qa.qa_public_question'))


# @bp.route('answer/public', methods=['POST'])
@bp.post('answer/public')
@login_required
def qa_answer_question():
    if request.method == 'POST':
        form = AnswerForm(request.form)
        if form.validate():
            content = form.content.data
            question_id = form.question_id.data
            answer = AnswerModel(content=content, question_id=question_id, author_id=g.user.id)
            db.session.add(answer)
            db.session.commit()
            return redirect(url_for('qa.qa_detail', qa_id=question_id))
        else:
            # 如果从form里取question_id，可能为空，所以改为从 request.form里取（其中，question_id来自AnswerForm中的定义）
            return redirect(url_for('qa.qa_detail', qa_id=request.form.get('question_id')))
