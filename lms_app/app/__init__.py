from flask import Flask
from .extensions import db, login_manager
from .models import User

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'change-this-secret'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///lms.db'
    app.config['UPLOAD_FOLDER'] = 'app/static/uploads'

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)

    # Import blueprints
    from .auth.routes import auth_bp
    from .main.routes import main_bp
    from .user.routes import user_bp
    from .admin.routes import admin_bp

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(admin_bp)

    # Create tables and default admin user
    with app.app_context():
        db.create_all()

        # Check if admin exists
        admin_email = "mambubayoh3@gmail.com"
        admin = User.query.filter_by(email=admin_email).first()
        if not admin:
            from werkzeug.security import generate_password_hash
            admin = User(
                username="admin",
                email=admin_email,
                password=generate_password_hash("31210151@PHx"),
                is_admin=True
            )
            db.session.add(admin)
            db.session.commit()
            print("✅ Admin user created automatically: admin@example.com / admin123")
        else:
            print("ℹ️ Admin user already exists.")

    return app

# Flask-Login user loader
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
