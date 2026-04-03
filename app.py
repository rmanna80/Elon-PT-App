from flask import Flask
from config import Config
from extensions import db, login_manager
from models.user import User
import os


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)

    # User loader for Flask-Login
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints
    from routes.auth import auth
    from routes.calendar import calendar
    from routes.sessions import sessions
    from routes.files import files
    from routes.admin import admin
    from routes.trainer import trainer_bp

    app.register_blueprint(auth)
    app.register_blueprint(calendar)
    app.register_blueprint(sessions)
    app.register_blueprint(files)
    app.register_blueprint(admin)
    app.register_blueprint(trainer_bp)

    # Create database tables
    with app.app_context():
        db.create_all()
        seed_default_users(app)

    return app


def seed_default_users(app):
    """Creates default trainer and student accounts if they don't exist yet."""
    from models.user import User

    # Admin account
    if not User.query.filter_by(username='admin').first():
        admin_user = User(
            username='admin',
            email='admin@elon.edu',
            role='admin',
            is_approved=True
        )
        admin_user.set_password('admin123')
        db.session.add(admin_user)

    db.session.commit()


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)