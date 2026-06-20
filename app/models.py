from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from flask_login import UserMixin

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key = True)
    username = db.Column(db.String(100), index = True, unique = False)
    email = db.Column(db.String(100), index = True, unique = True)
    password = db.Column(db.String(128))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    goals = db.relationship('Goal', backref = 'user', lazy = 'dynamic')

    def set_password(self, password):
        self.password = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password, password)
    
    def __repr__(self):
        return '<User: {}>'.format(self.username)
    
class Goal(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    content = db.Column(db.String(200))
    due_date = db.Column(db.Date)
    completed_at = db.Column(db.DateTime, default = None)
    milestones = db.relationship('Milestone', backref = 'goal', lazy = 'dynamic')
    owner = db.Column(db.Integer, db.ForeignKey('user.id'))
    importance = db.Column(db.Integer)

    def __repr__(self):
        return '<Goal: {}>'.format(self.content)
    
class Milestone(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    content = db.Column(db.String(200))
    due_date = db.Column(db.Date)
    completed_at = db.Column(db.DateTime, default = None)
    actions = db.relationship('Action', backref = 'milestone', lazy = 'dynamic')
    goal_id = db.Column(db.Integer, db.ForeignKey('goal.id'))
    importance = db.Column(db.Integer)
    estimated_hour = db.Column(db.Float)


    def __repr__(self):
        return '<MileStone: {}>'.format(self.content)
    
class Action(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    content = db.Column(db.String(200))
    estimated_hour = db.Column(db.Float)
    due_date = db.Column(db.Date, default = None)
    completed_at = db.Column(db.DateTime, default = None)
    milestone_id = db.Column(db.Integer, db.ForeignKey('milestone.id'))

    def __repr__(self):
        return '<Action: {}>'.format(self.content)
