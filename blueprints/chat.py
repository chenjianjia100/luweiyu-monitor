from flask import Blueprint, render_template, redirect, request, url_for, session, flash, abort, Response
from .forms import RegisterForm, LoginForm
from models import UserModel
from werkzeug.security import generate_password_hash, check_password_hash
from decorators import login_required

from flask import Flask, render_template, jsonify, request
from urllib.parse import unquote
import sqlite3
import config

from agents.langchain_service import stream

bp = Blueprint('chat', __name__, url_prefix='/chat')


def get_db_connection():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@bp.route('/agents', methods=['GET', 'POST'])
def chat_page():
    if request.method == 'GET':
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM llm")
        llms = cursor.fetchall()
        conn.close()
        return render_template("chat/chat_agents.html", llms=llms)


@bp.route('/completion', methods=['POST'])
def completion():
    input_text = request.form.get('input_text', '')
    llm_name = request.form.get('llm_name', '')
    llm_base_url = request.form.get('llm_base_url', '')
    llm_api_key = request.form.get('llm_api_key', '')
    return Response(
        stream(input_text, model_name=llm_name, api_key=llm_api_key, base_url=llm_base_url),
        mimetype='text/plain'
    )


