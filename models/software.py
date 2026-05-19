from exts import db
from datetime import datetime


class SoftwareModel(db.Model):
    __tablename__ = "software"
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)
    link = db.Column(db.Text, nullable=False)
    create_time = db.Column(db.DateTime, default=datetime.now)
    label = db.Column(db.String(100), nullable=True)
    category = db.Column(db.String(100), nullable=True)
    img_path = db.Column(db.String(100), nullable=True)
    is_show = db.Column(db.Boolean, default=True)

    def __repr__(self):
        return f"<SoftwareModel {self.title}>"

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'link': self.link,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'label': self.label,
            'category': self.category,
            'img_path': self.img_path,
            'is_show': self.is_show
        }