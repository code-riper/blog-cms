from app.extensions import db
from datetime import datetime, timezone

class User(db.Model):
    __tablename__="users"

    user_id=db.Column(db.integer, primary_key=True)
    username=db.Column(db.String(100), unique=True ,nullable=False)
    email=db.Column(db.String(100), unique=True, nullable=False)
    password=db.Column(db.String(255), nullable=False)
    role=db.Column(db.Enum("admin", "author", "reader"), default="reader", nullable=False)
    is_active=db.Column(db.Boolean, default=True, nullable=False)
    created_at=db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f"<User {self.username}>"
