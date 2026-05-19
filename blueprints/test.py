from flask import Blueprint, render_template, redirect, request, url_for, session, flash, abort, Response
from .forms import RegisterForm, LoginForm
from models import UserModel
from werkzeug.security import generate_password_hash, check_password_hash
from exts import db
from decorators import login_required

from flask import Flask, render_template, jsonify, request
from urllib.parse import unquote

# from decouple import config
#
# from web import decode_website
# from doc import decoded_doc
# from summary import summarize_webpage

import os
import nltk

import os
from langchain import OpenAI
from langchain.chains import RetrievalQAWithSourcesChain
from langchain.chains.question_answering import load_qa_chain
from langchain.vectorstores import Chroma
from langchain.text_splitter import CharacterTextSplitter
from langchain.document_loaders import TextLoader
from langchain.embeddings.openai import OpenAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.docstore.document import Document
from flask import Flask, jsonify, request, make_response
# from flask_cors import CORS
from langchain.schema import HumanMessage
from langchain.llms import OpenAI
from langchain import PromptTemplate

nltk.data.path.append('nltk_data')

bp = Blueprint('test', __name__, url_prefix='/test')




@bp.route('/formtest', methods=['GET', 'POST'])
def index():
    if request.method == 'GET':
        return render_template('test/formtest.html')
    # if request.method == 'POST':
    #     user_input = request.form['user_input']
    #     result = user_input.upper()
    #     print(result)
    #     return jsonify({'result': result})



@bp.route('/chatgpt', methods=['GET', 'POST'])
def test_page():
    if request.method == 'GET':
        return render_template("test/llm_chatgpt.html")





# @bp.route('/')
# def home():
#     return render_template('index.html')
#
#
# @bp.route('/api/data', methods=['GET', 'POST'])
# def get_data():
#     if request.method == 'GET':
#         sample_data = {
#             'message': 'Hello, Flask API!',
#             'data': [1, 2, 3, 4, 5]
#         }
#         print("DEBUG", sample_data)
#         return jsonify(sample_data)
#     elif request.method == 'POST':
#         print("DEBUG request", request)
#         encode_url = unquote(unquote(request.args.get('url')))
#         print("DEBUG encode_url", encode_url)
#         if not encode_url:
#             return jsonify({'error': 'URL is required'}), 400
#
#         decoded_text = decode_website(encode_url)
#
#         print("DEBUG decoded_text", decoded_text)
#
#         summary = summarize_webpage(decoded_text)
#
#         response = {
#             'submitted_url': encode_url,
#             'summary': summary,
#         }
#
#         return jsonify(response)


# from flask import jsonify


# @bp.route('/chat', methods=['GET', 'POST'])
# def get_chat_data():
#     if request.method == 'GET':
#         message = request.args.get('message')
#     elif request.method == 'POST':
#         message = request.form.get('message')
#
#     llm = OpenAI(
#         model_name="gpt-3.5-turbo",
#         temperature=0,
#         verbose=True,
#         openai_api_key="sk-A2fmTe9mSCk6ZoleAdkFLNiCqQ5FHRdkRcm5aAqttxnl2iBQ",
#         openai_api_base="https://api.chatanywhere.com.cn"
#     )
#
#     template = """
# 我真的很想去{location}旅行。我应该在那里做什么?
#     """
#
#     prompt = PromptTemplate(
#         input_variables=["location"],
#         template=template,
#     )
#
#     final_prompt = prompt.format(location=message)
#     result = llm(final_prompt)
#
#     return jsonify({
#         'code': 200,
#         'data': {
#             'message': result
#         }
#     })
