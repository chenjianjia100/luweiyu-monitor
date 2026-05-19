from exts import db
from datetime import datetime


class QuestionModel(db.Model):
    __tablename__ = "question"
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)
    create_time = db.Column(db.DateTime, default=datetime.now)
    author_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    
    author = db.relationship("UserModel", backref=db.backref("questions"), overlaps="answers,question")

    def __repr__(self):
        return f"<QuestionModel {self.title}>"

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'author_id': self.author_id,
            'author_name': self.author.username if self.author else None
        }