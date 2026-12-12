from app.extensions import db
from datetime import datetime ,timezone

class Comment(db.Model):
    __tablename__="comments"

    comment_id=db.Column(db.Integer, primary_key=True)
    content=db.Column(db.Text, nullable=False)
    user_id=db.Column(db.Integer,db.ForeignKey("users.user_id", ondelete="CASCADE"),nullable=False)
    post_id=db.Column(db.Integer, db.ForeignKey("posts.post_id", ondelete="CASCADE"), nullable=False)
    created_at=db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    user=db.relationship("User", back_populates="comments")
    post=db.relationship("Post", back_populates="comments")

    def __repr__(self):
        return f"<Comment {self.comment_id}>"
