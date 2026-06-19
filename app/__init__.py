from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate

db = SQLAlchemy()


def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'secret-key'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///momentum.db'

    from app import routes
    app.register_blueprint(routes.bp)
    db.init_app(app)
    from app import models
    migrate = Migrate(app, db)
    login = LoginManager(app)
    login.login_view = 'main.login'

    from app.models import User
    @login.user_loader
    def load_user(id):
        return db.session.get(User, int(id))

    return app

