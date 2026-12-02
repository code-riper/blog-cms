# Application factory
from flask import Flask
from config import Config
from app.extensions import db, migrate, login_manager
from app.models.post import Post



def create_app():
    app = Flask(__name__, template_folder="../templates", static_folder="../static")

    app.config.from_object(Config)
    db.init_app(app)
    migrate.init_app(app, db)
    # login_manager.init_app(app)

    from app.routes import main
    app.register_blueprint(main)

    from app.models.user import User
    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    login_manager.init_app(app)
    login_manager.login_view="main.login"

    return app