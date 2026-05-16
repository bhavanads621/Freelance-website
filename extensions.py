"""
Flask extensions and app factory
"""
import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Ensure upload directories exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'avatars'), exist_ok=True)
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'portfolio'), exist_ok=True)

    # Init extensions
    db.init_app(app)
    csrf.init_app(app)

    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'warning'

    # Register blueprints
    from routes.auth import auth_bp
    from routes.main import main_bp
    from routes.freelancer import freelancer_bp
    from routes.client import client_bp
    from routes.admin import admin_bp
    from routes.messages import messages_bp
    from routes.api import api_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(main_bp)
    app.register_blueprint(freelancer_bp, url_prefix='/freelancer')
    app.register_blueprint(client_bp, url_prefix='/client')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(messages_bp, url_prefix='/messages')
    app.register_blueprint(api_bp, url_prefix='/api')

    # Create tables
    with app.app_context():
        from models import User, Job, Application, Review, Message, Payment, Notification, Skill, UserSkill, Portfolio
        db.create_all()
        _seed_initial_data()

    return app


def _seed_initial_data():
    """Seed skills and admin user if not present"""
    from models import Skill, User
    from werkzeug.security import generate_password_hash

    # Seed skills
    if Skill.query.count() == 0:
        skills_data = [
            ('Python', 'Programming'), ('JavaScript', 'Programming'), ('React', 'Frontend'),
            ('Node.js', 'Backend'), ('PHP', 'Programming'), ('Laravel', 'Backend'),
            ('Vue.js', 'Frontend'), ('Angular', 'Frontend'), ('Django', 'Backend'),
            ('Flask', 'Backend'), ('MySQL', 'Database'), ('PostgreSQL', 'Database'),
            ('MongoDB', 'Database'), ('AWS', 'Cloud'), ('Docker', 'DevOps'),
            ('Kubernetes', 'DevOps'), ('UI/UX Design', 'Design'), ('Figma', 'Design'),
            ('Adobe Photoshop', 'Design'), ('Illustrator', 'Design'),
            ('Content Writing', 'Writing'), ('SEO', 'Marketing'),
            ('Social Media Marketing', 'Marketing'), ('Data Analysis', 'Data Science'),
            ('Machine Learning', 'Data Science'), ('iOS Development', 'Mobile'),
            ('Android Development', 'Mobile'), ('Flutter', 'Mobile'),
            ('React Native', 'Mobile'), ('WordPress', 'CMS'),
        ]
        for name, category in skills_data:
            db.session.add(Skill(name=name, category=category))
        db.session.commit()

    # Seed admin
    if not User.query.filter_by(role='admin').first():
        admin = User(
            username='admin',
            email='admin@freelancehub.com',
            password_hash=generate_password_hash('admin123'),
            role='admin',
            full_name='Admin User',
            is_active=True,
            is_verified=True
        )
        db.session.add(admin)
        db.session.commit()
