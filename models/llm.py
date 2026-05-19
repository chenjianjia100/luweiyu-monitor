from exts import db
from datetime import datetime

class LLMModel(db.Model):
    __tablename__ = "llm"
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    label = db.Column(db.String(100), nullable=False, unique=True)
    type = db.Column(db.String(50), nullable=False)
    request_type = db.Column(db.String(50), nullable=False)
    api_url = db.Column(db.String(500))
    api_key = db.Column(db.String(500))
    base_url = db.Column(db.String(500))
    max_tokens = db.Column(db.Integer, default=5000)
    default = db.Column(db.Boolean, default=False)
    remark = db.Column(db.Text)
    
    def __repr__(self):
        return f"<LLMModel {self.id} - {self.name}>"

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'label': self.label,
            'type': self.type,
            'request_type': self.request_type,
            'api_url': self.api_url,
            'api_key': self.api_key,
            'base_url': self.base_url,
            'max_tokens': self.max_tokens,
            'default': self.default,
            'remark': self.remark
        }