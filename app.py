from flask import Flask, session, g, request, Response
from flask import render_template
import config

app = Flask(__name__)
app.config.from_object(config)

from blueprints.home import bp as home_bp
from blueprints.auth import bp as auth_bp
from blueprints.qa import bp as qa_bp
from blueprints.assistant import bp as assistant_bp
from blueprints.chat import bp as chat_bp
from blueprints.test import bp as test_bp
from blueprints.user import bp as user_bp
from blueprints.industry import bp as industry_bp
from blueprints.llm import bp as llm_bp
from blueprints.prompt import bp as prompt_bp
from blueprints.etf import bp as etf_bp
from blueprints.stock_index import bp as stock_index_bp

app.register_blueprint(home_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(qa_bp)
app.register_blueprint(assistant_bp)
app.register_blueprint(chat_bp)
app.register_blueprint(test_bp)
app.register_blueprint(user_bp)
app.register_blueprint(industry_bp)
app.register_blueprint(llm_bp)
app.register_blueprint(prompt_bp)
app.register_blueprint(etf_bp)
app.register_blueprint(stock_index_bp)

@app.before_request
def my_before_request():
    user_id = session.get('user_id')
    if user_id:
        import sqlite3
        conn = sqlite3.connect(config.DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM user WHERE id = ?", (user_id,))
        user = cursor.fetchone()
        conn.close()
        if user:
            setattr(g, "user", user)
        else:
            setattr(g, "user", None)
    else:
        setattr(g, "user", None)


@app.context_processor
def my_context_processor():
    user_data = None
    if hasattr(g, 'user') and g.user:
        user_data = {
            'id': g.user['id'],
            'username': g.user['username'],
            'email': g.user['email'],
            'is_staff': g.user['is_staff']
        }
    return {"user": user_data}


@app.route('/bootstrap')
def bootstrap():
    return render_template('bootstrap_study/bootstrap_base.html')


@app.route('/bootstrap/navbar')
def bootstrap_navbar():
    return render_template('bootstrap_study/navbar.html')


@app.route('/completion', methods=['GET', 'POST'])
def completion_api():
    if request.method == "POST":
        data = request.form
        input_text = data['input_text']
        return Response(stream(input_text), mimetype='text/event-stream')


if __name__ == '__main__':
    print("Starting Flask app...")
    print("Using database:", config.DB_PATH)
    app.run(port=5000, host="127.0.0.1", debug=True)