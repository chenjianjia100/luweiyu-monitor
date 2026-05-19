from exts import db


class EmailCaptchaModel(db.Model):
    __tablename__ = "email_captcha"
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    captcha = db.Column(db.String(100), nullable=False)
    used = db.Column(db.Boolean, default=False, nullable=False)

    def __repr__(self):
        return f"<EmailCaptchaModel {self.email}>"

    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'captcha': self.captcha,
            'used': self.used
        }