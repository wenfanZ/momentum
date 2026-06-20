from flask import Blueprint
from app.forms import RegistorForm, LoginForm, ChangePasswordForm
from flask import Flask, render_template, request, redirect, url_for, flash
from app.models import User, Goal, Milestone, Action
from app import db
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash

bp = Blueprint('main', __name__)

@bp.route("/")
def index():
    return render_template("index.html")

@bp.route("/register", methods=["POST", "GET"])
def register():
    my_register = RegistorForm()
    if my_register.validate_on_submit():
        email = my_register.email.data
        if User.query.filter_by(email = email).first():
            flash("user already exist")
            return redirect(url_for("main.register"))
        else:
            username = my_register.username.data
            password = my_register.password1.data
            new_user = User(email = email, username = username)
            new_user.set_password(password)
            db.session.add(new_user)
            try:
                db.session.commit()
                flash("Registered")
                return redirect(url_for("main.index"))
            except Exception:
                db.session.rollback()
                flash("Register Failed")
                return redirect(url_for("main.register"))                         
    else:
        return render_template("register.html", register = my_register)


@bp.route("/login", methods=["POST", "GET"])
def login():
    my_login = LoginForm()
    if my_login.validate_on_submit():
        user = User.query.filter_by(email = my_login.email.data).first()
        if user is not None and user.check_password(my_login.password.data):
            login_user(user)
            return redirect(url_for("main.index"))
        else:
            flash("Please enter the correct email and password")
            return render_template("login.html", login = my_login)
    else:
        return render_template("login.html", login = my_login)

@bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("main.login"))

@bp.route("/change_password", methods=["POST", "GET"])
@login_required
def change_password():
    my_change = ChangePasswordForm()
    if my_change.validate_on_submit():
        if current_user.check_password(my_change.old_password.data):
            new_password = my_change.new_password1.data
            current_user.set_password(new_password)
            try:
                db.session.commit()
                flash("Password Chnaged")
                return redirect(url_for("main.index"))
            except Exception:
                db.session.rollback()
                flash("Password change failed")
                return render_template("change_password.html", password = my_change)
        else:
            flash("Wrong Password")
            return render_template("change_password.html", password = my_change)
    else:
        return render_template("change_password.html", password = my_change)


