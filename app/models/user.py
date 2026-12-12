from app.extensions import db
from datetime import datetime, timezone
from flask_login import UserMixin

class User(UserMixin, db.Model):
    __tablename__="users"

    user_id=db.Column(db.Integer, primary_key=True)
    username=db.Column(db.String(50), unique=True ,nullable=False)
    email=db.Column(db.String(100), unique=True, nullable=False)
    password_hash=db.Column(db.String(255), nullable=False)
    role=db.Column(db.Enum("admin", "author", "reader"), default="reader", nullable=False)
    is_active=db.Column(db.Boolean, default=True, nullable=False)
    created_at=db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    posts=db.relationship("Post", back_populates="author")

    comments=db.relationship("Comment", back_populates="user")

    def __repr__(self):
        return f"<User {self.username}>"

    def get_id(self):
        return str(self.user_id)