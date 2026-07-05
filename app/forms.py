from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, TextAreaField, PasswordField, DateField, SelectField, FloatField
from wtforms.validators import DataRequired, EqualTo, Length

class RegistorForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired()])
    username = StringField("Username", validators=[DataRequired()])
    password1 = PasswordField("Password", validators=[DataRequired(), Length(min=8)])
    password2 = PasswordField("Confirm Password", validators=[DataRequired(), EqualTo('password1')])
    submit = SubmitField("register")

class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired()]) 
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Submit")

class ChangePasswordForm(FlaskForm):
    old_password = PasswordField("Old Password", validators=[DataRequired()])
    new_password1 = PasswordField("New Password", validators=[DataRequired(), Length(min=8)])
    new_password2 = PasswordField("Confirm Password", validators=[DataRequired(), EqualTo("new_password1")])
    submit = SubmitField("Submit")

class GoalForm(FlaskForm):
    content = TextAreaField("Goal", validators=[DataRequired()])
    due_date = DateField("Due Date", validators=[DataRequired()])
    importance = SelectField("Urgency", choices=[(i, i) for i in range(1, 11)], coerce=int, validators=[DataRequired()])
    submit = SubmitField("Submit")
    add_milestone = SubmitField("Add Milestone")
    save = SubmitField("Save")

class MilestoneForm(FlaskForm):
    content = TextAreaField("Milestone", validators=[DataRequired()])
    due_date = DateField("Due Date", validators=[DataRequired()])
    importance = SelectField("Urgency", choices=[(i, i) for i in range(1, 11)], coerce=int, validators=[DataRequired()])
    add_action = SubmitField("Add Action")
    submit = SubmitField("submit")
    save = SubmitField("Save")

class ActionForm(FlaskForm):
    content = TextAreaField("Action", validators=[DataRequired()])
    due_date = DateField("Due Date", validators=[DataRequired()])
    time = FloatField("Estimated time of completion(hours)", validators=[DataRequired()])
    submit = SubmitField("Submit Action")
    save = SubmitField("Save")

class EditForm(FlaskForm):
    edit = SubmitField("Edit")
    delete = SubmitField("Delete")
