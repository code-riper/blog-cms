from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.extensions import db
from app.models.user import User
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required

main = Blueprint("main", __name__)

@main.route("/")
def home():
    return render_template("home.html")

@main.route("/register", methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username=request.form.get("username")
        email=request.form.get("email")
        password=request.form.get("password")

        if User.query.filter_by(email=email).first():
            flash("Email already registerd")
            return redirect(url_for("main.register"))

        hashed_password=generate_password_hash(password)

        user=User(
            username=username,
            email=email,
            password_hash=hashed_password
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration successful!")
        return redirect(url_for("main.home"))

    return render_template("register.html")            

@main.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email=request.form.get("email")
        password=request.form.get("password")

        user = User.query.filter_by(email=email).first()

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