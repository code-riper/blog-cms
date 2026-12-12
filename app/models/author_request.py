from app.extensions import db
from datetime import timezone, datetime

class AuthorRequest(db.Model):
    __tablename__="author_requests"

    request_id=db.Column(db.Integer, primary_key=True)
    user_id=db.Column(db.Integer, db.ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    status=db.Column(db.Enum("pending", "approved", "rejected"), default="pending", nullable=False)
    created_at=db.Column(db.DateTime, default=lambda:datetime.now(timezone.utc))
    reviewed_at = db.Column(db.DateTime, nullable=True)
    reviewed_by=db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=True)

    user=db.relationship("User",foreign_keys=[user_id],backref="author_requests")
    reviewer=db.relationship("User",foreign_keys=[reviewed_by])

    def __repr__(self):
        return f"<AuthorRequest {self.request_id}: {self.status}>"
