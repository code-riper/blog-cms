from app.extensions import db
from datetime import datetime, timezone

class Post(db.Model):
    __tablename__="posts"

    post_id=db.Column(db.Integer, primary_key=True)
    title=db.Column(db.String(200), nullable=False)
    slug=db.Column(db.String(200), unique=True, nullable=False)
    content=db.Column(db.Text, nullable=False)
    status=db.Column(db.Enum("draft", "published", "archived"), default="draft", nullable=False)
    author_id=db.Column(db.Integer, db.ForeignKey("users.user_id", ondelete="RESTRICT"), nullable=False)
    created_at=db.Column(db.DateTime, default=lambda:datetime.now(timezone.utc))
    updated_at=db.Column(db.DateTime, default=lambda:datetime.now(timezone.utc), onupdate=lambda:datetime.now(timezone.utc))
    author=db.relationship("User", back_populates="posts")

    category_id=db.Column(db.Integer, db.ForeignKey("categories.category_id"), nullable=True)
    category= db.relationship("Category", back_populates="posts")
    comments = db.relationship("Comment", back_populates="post")

    def __repr__(self):
        return f"<Post {self.title}>"
