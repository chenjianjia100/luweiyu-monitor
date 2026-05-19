from exts import db
from datetime import datetime


class AnswerModel(db.Model):
    __tablename__ = "answer"
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    content = db.Column(db.Text, nullable=False)
    create_time = db.Column(db.DateTime, default=datetime.now)
    question_id = db.Column(db.Integer, db.ForeignKey("question.id"))
    author_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    
    question = db.relationship("QuestionModel", backref=db.backref("answers", order_by=create_time.desc()))
    answer = db.relationship("UserModel", backref=db.backref("answers", order_by=create_time.desc()))
    author = db.relationship("QuestionModel", backref=db.backref("questions"))

    def __repr__(self):
        return f"<AnswerModel {self.id}>"

    def to_dict(self):
        return {
            'id': self.id,
            'content': self.content,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'question_id': self.question_id,
            'author_id': self.author_id,
            'question_title': self.question.title if self.question else None
        }