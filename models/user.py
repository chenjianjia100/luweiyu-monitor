from exts import db
from datetime import datetime


class UserModel(db.Model):
    __tablename__ = "user"
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    address = db.Column(db.String(100), nullable=True)
    join_time = db.Column(db.DateTime, default=datetime.now)
    is_activate = db.Column(db.Boolean, default=True)
    is_staff = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f"<UserModel {self.username}>"

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'address': self.address,
            'join_time': self.join_time.strftime('%Y-%m-%d %H:%M:%S') if self.join_time else None,
            'is_activate': self.is_activate,
            'is_staff': self.is_staff
        }