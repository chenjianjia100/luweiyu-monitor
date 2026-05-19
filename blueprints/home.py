from flask import Blueprint, render_template, redirect, request, g, url_for
from .forms import QuestionForm
from models import QuestionModel
from exts import db

bp = Blueprint('home', __name__, url_prefix='/')


@bp.route('/')
def home_page():
    return render_template('home.html')




