from exts import db
from datetime import datetime
import random
import time

class PromptModel(db.Model):
    __tablename__ = "prompt"
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    remark = db.Column(db.Text)
    is_del = db.Column(db.Boolean, default=False)
    create_time = db.Column(db.DateTime, default=datetime.now)
    create_user = db.Column(db.String(100))
    update_time = db.Column(db.DateTime)
    update_user = db.Column(db.String(100))

    @staticmethod
    def generate_id():
        """
        生成随机的长数字ID
        由时间戳和随机数组成，确保唯一性
        """
        timestamp = int(time.time() * 1000)
        random_part = random.randint(100000, 999999)
        return int(f"{timestamp}{random_part}")

    def __repr__(self):
        return f"<PromptModel {self.id} - {self.title}>"

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'remark': self.remark,
            'is_del': self.is_del,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'create_user': self.create_user,
            'update_time': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else None,
            'update_user': self.update_user
        }