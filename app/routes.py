from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from app.extensions import db
from app.models.user import User
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required ,current_user
from app.models.post import Post
from app.models.category import Category
from app.models.comment import Comment
from app.models.author_request import AuthorRequest
from functools import wraps
from datetime import timezone,datetime


main = Blueprint("main", __name__)

def role_required(*roles):
    def decorator(func):
        @wraps(func)
        @login_required
        def wrapper(*args, **kwargs):
            if current_user.role not in roles:
                abort(403)
            return func(*args, **kwargs)
        return wrapper
    return decorator    

@main.route("/admin")
@role_required("admin")
def admin_dashboard():
    users=User.query.order_by(User.created_at.desc()).all()
    posts=Post.query.order_by(Post.created_at.desc()).all()

    return render_template("admin_dashboard.html", users=users, posts=posts)

@main.route("/")
def home():
    search = request.args.get("search", "")
    statement = db.select(Post).where(Post.status == "published")

    if search:
        statement = statement.where(Post.title.ilike(f"%{search}%"))

    statement = statement.order_by(Post.created_at.desc())
    pagination = db.paginate(statement,page=request.args.get("page", 1, type=int),per_page=6)

    return render_template("home.html",posts=pagination.items,pagination=pagination,search=search)

import re
@main.route("/register", methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username=(request.form.get("username") or "").strip()
        email=(request.form.get("email") or " ").strip().lower()
        password=request.form.get("password") or ""
        confirm_password=request.form.get("confirm_password") or ""

        if not username or not email or not password or not confirm_password:
            flash("All fields are required")
            return redirect(url_for("main.register"))

        if len(username) > 50:
            flash("Username cannot exceed 50 characters.")
            return redirect(url_for("main.register"))

        if len(email) > 100 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Please enter a valid email address.")
            return redirect(url_for("main.register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.")
            return redirect(url_for("main.register"))

        if password != confirm_password:
            flash("Passwords do not match.")
            return redirect(url_for("main.register"))

        if User.query.filter_by(username=username).first():
            flash("Username already exists.")
            return redirect(url_for("main.register"))

        if User.query.filter_by(email=email).first():
            flash("Email already registered.")
            return redirect(url_for("main.register"))

        hashed_password=generate_password_hash(password)

        user=User(
            username=username,
            email=email,
            password_hash=hashed_password,
            role="reader"
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration successful!")
        return redirect(url_for("main.home"))

    return render_template("register.html")            

@main.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email=(request.form.get("email") or "").strip().lower()
        password=request.form.get("password") or ""

        if not email or not password:
            flash("Email and password are required.")
            return redirect(url_for("main.login"))

        user = User.query.filter_by(email=email).first()

        if user and not user.is_active:
            flash("Your account is deactivated.")
            return redirect(url_for("main.login"))

        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash("Login successful!")
            return redirect(url_for("main.home"))

        flash("Invalid email or password")
        return redirect(url_for("main.login"))

    return render_template("login.html")

@main.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out")
    return redirect(url_for("main.home"))

@main.route("/create-post", methods=["GET", "POST"])
@role_required("admin", "author")
def create_post():
    categories=Category.query.order_by(Category.name).all()
    if request.method == 'POST':
        title=request.form.get("title")
        content=request.form.get("content")
        slug = title.lower().replace(" ", "-")
        status = request.form.get("status", "draft")
        category_id=request.form.get("category_id")

        post=Post(
            title=title,
            slug=slug,
            content=content,
            status=status,
            author_id=current_user.user_id,
            category_id = category_id or None
        )

        db.session.add(post)
        db.session.commit()

        flash("Post created successfully!")
        return redirect(url_for("main.home"))

    return render_template("create_post.html", categories=categories)

@main.route("/my-posts")
@login_required
def my_posts():
    posts=Post.query.filter_by(author_id=current_user.user_id).order_by(Post.created_at.desc()).all()
    return render_template("my_posts.html", posts=posts)

@main.route("/edit-post/<int:post_id>", methods=["GET", "POST"])
@login_required
def edit_post(post_id):
    # post=Post.query.filter_by(post_id=post_id, author_id=current_user.user_id).first_or_404()
    post=Post.query.get_or_404(post_id)

    if current_user.role == "admin":
        pass
    elif current_user.role == "author" and  post.author_id == current_user.user_id:
        pass
    else:
        abort(403)            

    categories = Category.query.order_by(Category.name).all()

    if request.method == "POST":
        post.title=request.form.get("title")
        post.content=request.form.get("content")
        post.slug=post.title.lower().replace(" ", "-")    
        post.status=request.form.get("status", "draft")
        post.category_id = request.form.get("category_id") or None

        db.session.commit()

        flash("Post updated successfully!")
        return redirect(url_for("main.my_posts"))

    return render_template("edit_post.html", post=post, categories=categories)

@main.route("/delete-post/<int:post_id>", methods=["POST"])
@login_required
def delete_post(post_id):
    post=Post.query.get_or_404(post_id)

    if current_user.role == "admin":
        pass
    elif current_user.role == "author":
        if Post.post_id != current_user.user_id :
            abort(403)
    else:
        abort(403)

    db.session.delete(post)
    db.session.commit()
    
    flash("Post successfully deleted")
    if current_user.role == 'admin':
        return redirect(url_for('main.admin_dashboard'))
    else:
        return redirect(url_for('main.my_posts'))

@main.route("/post/<int:post_id>")
def view_post(post_id):
    post=Post.query.filter_by(post_id=post_id, status="published").first_or_404()
    comments=Comment.query.filter_by(post_id=post_id).order_by(Comment.created_at.desc()).all()

    return render_template('view_post.html', post=post, comments=comments)

@main.route("/create-category", methods=['GET', 'POST'])
@login_required
def create_category():
    if request.method == 'POST':
        name=request.form.get("name").strip()
        slug=name.lower().replace(" ", "-")

        category=Category(
            name=name,
            slug=slug
        )

        db.session.add(category)
        db.session.commit()

        flash("Craeted category successfully")
        return redirect(url_for('main.create_category'))

    return render_template("create_category.html")        

@main.route("/post/<int:post_id>/comment", methods=['POST'])
@login_required
def add_comment(post_id):
    post=Post.query.filter_by(post_id=post_id, status="published").first_or_404()
    content=(request.form.get("content") or "").strip()
    if not content:
        flash("Comment cannot be empty.")
        return redirect(url_for('main.view_post', post_id=post_id))

    comment=Comment(
        content=content,
        user_id=current_user.user_id,
        post_id=post.post_id
    )

    db.session.add(comment)
    db.session.commit()

    flash("Comment added successfully!")
    return redirect(url_for("main.view_post", post_id=post_id))

@main.route("/comment/<int:comment_id>/delete", methods=['POST'])
@login_required
def delete_comment(comment_id):
    comment=Comment.query.get_or_404(comment_id)
    if comment.user_id != current_user.user_id:
        abort(404)

    post_id=comment.post_id

    db.session.delete(comment)
    db.session.commit()

    flash("Comment deleted successfully!")
    return redirect(url_for("main.view_post", post_id=post_id))        

@main.route("/admin/update-role/<int:user_id>", methods=["POST"])
@role_required("admin")
def update_user_role(user_id):
    user=User.query.get_or_404(user_id)
    new_role=request.form.get("role")
    allowed_roles=["admin", "author", "reader"]
    
    if new_role not in allowed_roles:
        abort(400)

    if user.user_id == current_user.user_id and new_role != "admin":
        abort(403)

    user.role = new_role
    db.session.commit()
    flash("User role updated successfully!")
    return redirect(url_for("main.admin_dashboard"))

@main.route("/admin/toggle-user/<int:user_id>", methods=["POST"])
@role_required("admin")
def toggle_user_status(user_id):
    user=User.query.get_or_404(user_id)

    if user.user_id == current_user.user_id:
        abort(403)

    user.is_active = not user.is_active

    db.session.commit()
    flash("User status updated successfully!")
    return redirect(url_for("main.admin_dashboard"))

@main.route("/request-author", methods=['POST'])
@login_required
def request_author():
    if current_user.role == 'reader':
        author_request=AuthorRequest.query.filter_by(
        user_id=current_user.user_id,
        status='pending').first()
        if author_request:
            flash("Already is in pending request")
            return redirect(url_for('main.home'))
        else:
            new_request=AuthorRequest(
                user_id=current_user.user_id,
                status='pending'
            )
            db.session.add(new_request)
            db.session.commit()
            flash("Status is set to pending")
            return redirect(url_for('main.home'))
    else:
        flash("Only readers are authorized to submit requests for author access.")
        return redirect(url_for('main.home'))

@main.route("/admin/author-requests")
@role_required('admin')
def author_requests():
    user_requests=AuthorRequest.query.filter_by(status='pending').order_by(AuthorRequest.created_at.desc()).all()
    return render_template("admin_author_requests.html", user_requests=user_requests)

@main.route("/admin/author-requests/<int:request_id>/approve", methods=["POST"])
@role_required('admin')
def approve_author_request(request_id):
    author_request=AuthorRequest.query.get_or_404(request_id)
    if author_request.status == 'pending':
            author_request.status='approved'
            author_request.user.role='author'
            author_request.reviewed_by=current_user.user_id
            author_request.reviewed_at = datetime.now(timezone.utc)
    
            db.session.commit()
            flash("Updation Successfully approved by admin")
            return redirect(url_for('main.author_requests'))
    else:
        flash("This request has already been processed.")
        return redirect(url_for('main.author_requests'))

@main.route("/admin/author-requests/<int:request_id>/reject", methods=["POST"])
@role_required('admin')
def reject_author_request(request_id):
    author_request=AuthorRequest.query.get_or_404(request_id)
    if author_request.status == 'pending':
        author_request.status='rejected'
        author_request.reviewed_by=current_user.user_id
        author_request.reviewed_at=datetime.now(timezone.utc)
        db.session.commit()
        flash("Author request rejected successfully.")
        return redirect(url_for('main.author_requests'))
    else:
        flash("This request has already been processed.")
        return redirect(url_for('main.author_requests'))        

@main.route('/health')
def health():
    return {'status': 'ok'}, 200        