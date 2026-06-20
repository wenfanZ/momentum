from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, TextAreaField, PasswordField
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