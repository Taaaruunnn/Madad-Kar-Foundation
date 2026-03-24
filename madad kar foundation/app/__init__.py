from flask import Flask
from config import Config
from flask import render_template
from .extensions import db, csrf, login_manager
from .models import Admin
from .routes.main import main_bp
from .routes.auth import auth_bp
from .routes.admin import admin_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)


    @login_manager.user_loader
    def load_user(user_id):
        return Admin.query.get(int(user_id))

    with app.app_context():
        db.create_all()

        # Auto-seed admin user if none exists
        if not Admin.query.filter_by(username="tarun").first():
            admin = Admin(username="tarun")
            admin.set_password("Ras214@@")
            db.session.add(admin)
            db.session.commit()

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        db.session.rollback()
        return render_template("500.html"), 500

    return app