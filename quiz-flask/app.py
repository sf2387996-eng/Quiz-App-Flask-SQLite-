"""
Main application file for Quiz Flask application.
Initializes Flask app, database, and registers blueprints.
"""
import os
from flask import Flask
from flask_login import LoginManager
from config import config_by_name

# Initialize extensions
login_manager = LoginManager()


def create_app(config_name='default'):
    """
    Application factory for creating Flask app instances.
    
    Args:
        config_name: Environment configuration name ('development', 'production', 'testing')
    
    Returns:
        Flask application instance
    """
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config_by_name.get(config_name, config_by_name['default']))
    
    # Initialize extensions with app
    from models import db
    db.init_app(app)
    
    # Setup Flask-Login
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'  # Redirect here if not logged in
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    # User loader callback for Flask-Login
    @login_manager.user_loader
    def load_user(user_id):
        from models import User
        return User.query.get(int(user_id))
    
    # Register blueprints
    from routes.auth import auth_bp
    from routes.user import user_bp
    from routes.quiz import quiz_bp
    from routes.admin import admin_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(user_bp, url_prefix='/user')
    app.register_blueprint(quiz_bp, url_prefix='/quiz')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    
    # Home route
    from flask import render_template, redirect, url_for, flash
    from flask_login import current_user
    
    @app.route('/')
    def index():
        """Home page route."""
        if current_user.is_authenticated:
            return redirect(url_for('user.dashboard'))
        return render_template('index.html')
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return render_template('index.html', error='Page not found'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('index.html', error='Internal server error'), 500
    
    # Create database tables
    with app.app_context():
        db.create_all()
        
        # Create default admin user if not exists
        from models import User
        admin = User.query.filter_by(email='admin@quiz.com').first()
        if not admin:
            admin = User(
                name='Administrator',
                email='admin@quiz.com',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print('Default admin created: admin@quiz.com / admin123')
    
    return app


# Application instance
app = create_app(os.environ.get('FLASK_ENV', 'development'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
