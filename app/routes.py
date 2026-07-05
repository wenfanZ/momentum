from flask import Blueprint
from app.forms import *
from flask import Flask, render_template, request, redirect, url_for, flash
from app.models import User, Goal, Milestone, Action
from app import db
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash
from sqlalchemy import func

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

@bp.route("/view_all/<int:id>", methods=["GET"])
@login_required
def goal(id):
    return render_template("goal.html")

@bp.route("/add_goal",defaults={'goal_id':None} ,methods=["POST","GET"])
@bp.route("/add_goal/<int:goal_id>", methods=["POST","GET"])
@login_required
def add_goal(goal_id):
    add_goal = GoalForm()
    if goal_id is not None:
        goal = Goal.query.filter_by(id = goal_id).first()
        add_goal.content.data = goal.content
        add_goal.due_date.data = goal.due_date
        add_goal.importance.data = goal.importance
        if add_goal.validate_on_submit():
            goal.content = add_goal.content.data
            goal.due_date = add_goal.due_date.data
            goal.importance = add_goal.importance.data
            if add_goal.submit.data:
                db.session.commit()
                flash("Goal Added")
                return redirect(url_for("main.index"))
            else:
                return redirect(url_for("main.add_milestone", goal_id = goal.id))
        else:
           return render_template("add_goal.html", add_goal = add_goal, milestones = goal.milestones.all(), goal_id = goal_id) 
    else:
        if add_goal.validate_on_submit():
            if add_goal.submit.data:
                flash("please add at least one milestone")
                return render_template("add_goal.html", add_goal = add_goal, goal_id = goal_id)
            else:
                content = add_goal.content.data
                due_date = add_goal.due_date.data
                importance = add_goal.importance.data
                new_goal = Goal(content = content, due_date = due_date, importance = importance, owner = current_user.id)
                db.session.add(new_goal)
                try:
                    db.session.commit()
                    id = new_goal.id
                    return redirect(url_for("main.add_milestone", goal_id = id))
                except Exception:
                    db.session.rollback()
                    flash("Fail to add goal")
                    return render_template("add_goal.html", add_goal = add_goal, goal_id = goal_id)
        else:
            return render_template("add_goal.html", add_goal = add_goal, goal_id = goal_id)
        
@bp.route("/add_milestone/<int:goal_id>", defaults={'milestone_id':None}, methods=["POST", "GET"])
@bp.route("/add_milestone/<int:goal_id>/<int:milestone_id>", methods=["POST", "GET"])
@login_required
def add_milestone(goal_id, milestone_id):
    add_milestone = MilestoneForm()
    if milestone_id is not None:
        milestone = Milestone.query.filter_by(id = milestone_id).first()
        add_milestone.content.data = milestone.content
        add_milestone.due_date.data = milestone.due_date
        add_milestone.importance.data = milestone.importance
        if add_milestone.validate_on_submit():
            if add_milestone.due_date.data > Goal.query.filter_by(id = goal_id).first().due_date:
                flash("Please input a valid due date")
                return render_template("add_milestone.html", add_milestone = add_milestone, actions = milestone.actions.all(), goal_id = goal_id, milestone_id = milestone_id)  
            milestone.content = add_milestone.content.data
            milestone.due_date = add_milestone.due_date.data
            milestone.importance = add_milestone.importance.data
            if add_milestone.submit.data:
                time = 0
                actions = milestone.actions.all()
                for action in actions:
                    time += action.estimated_hour
                milestone.estimated_hour = time
                db.session.commit()
                flash("Milestone Added")
                return redirect(url_for("main.add_goal", goal_id = goal_id))
            else:
                return redirect(url_for("main.add_action", goal_id = goal_id, milestone_id = milestone_id))
        else:
           return render_template("add_milestone.html", add_milestone = add_milestone, actions = milestone.actions.all(), goal_id = goal_id, milestone_id = milestone_id) 
    else:
        if add_milestone.validate_on_submit():
            if add_milestone.due_date.data > Goal.query.filter_by(id = goal_id).first().due_date:
                flash("Please input a valid due date")
                return render_template("add_milestone.html", add_milestone = add_milestone, goal_id = goal_id, milestone_id = milestone_id)
            if add_milestone.submit.data:
                flash("please add at least one action")
                return render_template("add_milestone.html", add_milestone = add_milestone, goal_id = goal_id, milestone_id = milestone_id)
            else:
                content = add_milestone.content.data
                due_date = add_milestone.due_date.data
                importance = add_milestone.importance.data
                new_milestone = Milestone(content = content, due_date = due_date, importance = importance, goal_id = goal_id)
                db.session.add(new_milestone)
                try:
                    db.session.commit()
                    id = new_milestone.id
                    return redirect(url_for("main.add_action", goal_id = goal_id, milestone_id = id))
                except Exception:
                    db.session.rollback()
                    flash("Fail to add milestone")
                    return render_template("add_milestone.html", add_milestone = add_milestone, goal_id = goal_id, milestone_id = milestone_id)
        else:
            return render_template("add_milestone.html", add_milestone = add_milestone, goal_id = goal_id, milestone_id = milestone_id)
    
@bp.route("/add_action/<int:goal_id>/<int:milestone_id>/<int:action_id>", methods=["POST", "GET"])
@bp.route("/add_action/<int:goal_id>/<int:milestone_id>", defaults={'action_id':None}, methods=["POST", "GET"])
@login_required
def add_action(goal_id, milestone_id, action_id):
    add_action = ActionForm()
    if action_id is not None:
        action = Action.query.filter_by(id = action_id).first()
        add_action.content.data = action.content
        add_action.due_date.data = action.due_date
        add_action.time.data = action.estimated_hour
        if add_action.validate_on_submit():
            if add_action.due_date.data > Milestone.query.filter_by(id = milestone_id).first().due_date:
                flash("Please input a valid due date")
                return render_template("add_action.html", add_action = add_action, goal_id = goal_id, milestone_id = milestone_id, action_id = action_id)
            action.content = add_action.content.data
            action.due_date = add_action.due_date.data
            action.estimated_hour = add_action.time.data
            if add_action.submit.data:
                db.session.commit()
                flash("action Added")
                return redirect(url_for("main.add_milestone", goal_id = goal_id, milestone_id = milestone_id))
            else:
                return redirect(url_for("main.add_action", goal_id = goal_id, milestone_id = milestone_id, action_id = action_id))
        else:
           return render_template("add_action.html", add_action = add_action, goal_id = goal_id, milestone_id = milestone_id, action_id = action_id) 
    else:
        if add_action.validate_on_submit():
            if add_action.due_date.data > Milestone.query.filter_by(id = milestone_id).first().due_date:
                flash("Please input a valid due date")
                return render_template("add_action.html", add_action = add_action, goal_id = goal_id, milestone_id = milestone_id, action_id = action_id)
            content = add_action.content.data
            due_date = add_action.due_date.data
            time = add_action.time.data
            new_action = Action(content = content, due_date = due_date, estimated_hour = time, milestone_id = milestone_id)
            db.session.add(new_action)
            try:
                db.session.commit()
                return redirect(url_for("main.add_milestone", goal_id = goal_id, milestone_id = milestone_id))
            except Exception:
                db.session.rollback()
                flash("Fail to add action")
                return render_template("add_action.html", add_action = add_action, goal_id = goal_id, milestone_id = milestone_id, action_id = action_id)
        else:
            return render_template("add_action.html", add_action = add_action, goal_id = goal_id, milestone_id = milestone_id, action_id = action_id)

@bp.route("/view_all", methods=["GET"])
@login_required
def view_all():
    goals = Goal.query.filter(Goal.owner == current_user.id).order_by(Goal.due_date.asc()).all()
    return render_template("view_all.html", goals = goals)

@bp.route("/goal/<int:goal_id>", methods=["GET", "POST"])
@login_required
def goal(goal_id):
    edit_form = EditForm()
    goal_form = GoalForm()
    goal = Goal.query.filter_by(id = goal_id).first()
    if edit_form.validate_on_submit():
        if edit_form.edit.data:
            goal_form.content.data = goal.content
            goal_form.due_date.data = goal.due_date
            goal_form.importance.data = goal.importance
            return render_template("goal.html", goal = goal, editable = True, edit_form = edit_form, goal_form = goal_form)
        else:
            for milestone in goal.milestones:
                for action in milestone.actions:
                    db.session.delete(action)
                db.session.delete(milestone)
            db.session.delete(goal)
            try:
                db.session.commit()
                flash("Goal deleted")
                return redirect(url_for("main.view_all"))
            except Exception:
                db.session.rollback()
                flash("Goal delete failed")
                return render_template("goal.html", goal = goal, editable = False, edit_form = edit_form)
    elif goal_form.validate_on_submit():
        if goal_form.due_date.data < db.session.query(func.max(Milestone.due_date)).filter_by(goal_id=goal_id).scalar():
            flash("Please input a valide due date")
            return render_template("goal.html", goal = goal, editable = True, edit_form = edit_form, goal_form = goal_form)
        else:
            goal.content = goal_form.content.data
            goal.due_date = goal_form.due_date.data
            goal.importance = goal_form.importance.data
            try:
                db.session.commit()
                flash("Change Saved")
                return redirect(url_for('main.goal', goal_id = goal_id))
            except Exception:
                db.session.rollback()
                flash("Changed Failed")
                return render_template("goal.html", goal = goal, editable = True, edit_form = edit_form, goal_form = goal_form)
    else:
        return render_template("goal.html", goal = goal, editable = False, edit_form = edit_form)
    
@bp.route("/milestone/<int:milestone_id>", methods=["GET", "POST"])
@login_required
def milestone(milestone_id):
    edit_form = EditForm()
    milestone_form = MilestoneForm()
    milestone = Milestone.query.filter_by(id = milestone_id).first()
    if edit_form.validate_on_submit():
        if edit_form.edit.data:
            milestone_form.content.data = milestone.content
            milestone_form.due_date.data = milestone.due_date
            milestone_form.importance.data = milestone.importance
            return render_template("milestone.html", milestone = milestone, editable = True, edit_form = edit_form, milestone_form = milestone_form)
        else:
            for action in milestone.actions:
                db.session.delete(action)
            db.session.delete(milestone)
            try:
                db.session.commit()
                flash("Milestone deleted")
                return redirect(url_for("main.goal", goal_id = milestone.goal_id))
            except Exception:
                db.session.rollback()
                flash("Milestone delete failed")
                return render_template("milestone.html", milestone = milestone, editable = False, edit_form = edit_form)
    elif milestone_form.validate_on_submit():
        if (milestone_form.due_date.data < db.session.query(func.max(Action.due_date)).filter_by(milestone_id=milestone_id).scalar() or 
            milestone_form.due_date.data > Goal.query.filter_by(id = milestone.goal_id).first().due_date):
            flash("Please input a valide due date")
            return render_template("milestone.html", milestone = milestone, editable = True, edit_form = edit_form, milestone_form = milestone_form)
        else:
            milestone.content = milestone_form.content.data
            milestone.due_date = milestone_form.due_date.data
            milestone.importance = milestone_form.importance.data
            try:
                db.session.commit()
                flash("Change Saved")
                return redirect(url_for('main.milestone', milestone_id = milestone_id))
            except Exception:
                db.session.rollback()
                flash("Changed Failed")
                return render_template("milestone.html", milestone = milestone, editable = True, edit_form = edit_form, milestone_form = milestone_form)
    else:
        return render_template("milestone.html", milestone = milestone, editable = False, edit_form = edit_form)
    
@bp.route("/action/<int:action_id>", methods=["GET", "POST"])
@login_required
def action(action_id):
    edit_form = EditForm()
    action_form = ActionForm()
    action = Action.query.filter_by(id = action_id).first()
    milestone = Milestone.query.filter_by(id = action.milestone_id).first()
    if edit_form.validate_on_submit():
        if edit_form.edit.data:
            action_form.content.data = action.content
            action_form.due_date.data = action.due_date
            action_form.time.data = action.estimated_hour
            return render_template("action.html", action = action, editable = True, edit_form = edit_form, action_form = action_form)
        else:
            db.session.delete(action)
            try:
                db.session.commit()
                time = 0
                actions = milestone.actions
                for action in actions:
                    time += action.estimated_hour
                milestone.estimated_hour = time
                db.session.commit()
                flash("Action deleted")
                return redirect(url_for("main.milestone", milestone_id = milestone.id))
            except Exception:
                db.session.rollback()
                flash("Action delete failed")
                return render_template("action.html", action = action, editable = False, edit_form = edit_form)
    elif action_form.validate_on_submit():
        if action_form.due_date.data > milestone.due_date:
            flash("Please input a valide due date")
            return render_template("action.html", action = action, editable = True, edit_form = edit_form, action_form = action_form)
        else:
            action.content = action_form.content.data
            action.due_date = action_form.due_date.data
            action.estimated_hour = action_form.time.data
            try:
                db.session.commit()
                time = 0
                actions = milestone.actions
                for action in actions:
                    time += action.estimated_hour
                milestone.estimated_hour = time
                db.session.commit()
                flash("Change Saved")
                return redirect(url_for('main.action', action_id = action_id))
            except Exception:
                db.session.rollback()
                flash("Changed Failed")
                return render_template("action.html", action = action, editable = True, edit_form = edit_form, action_form = action_form)
    else:
        return render_template("action.html", action = action, editable = False, edit_form = edit_form)
    
