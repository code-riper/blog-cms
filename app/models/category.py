from app.extensions import db

class Category(db.Model):
    __tablename__ = "categories"

    category_id=db.Column(db.Integer, primary_key=True)
    name=db.Column(db.String(100), unique=True, nullable=False)
    slug=db.Column(db.String(100), unique=True, nullable=False)
    posts=db.relationship("Post", back_populates="category")

    def __repr__(self):
       return f"<Category {self.name}>"