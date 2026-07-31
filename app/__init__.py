from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://iot_user:123456@localhost/iot_dashboard'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    # API Blueprint
    from app.api import api_bp
    app.register_blueprint(api_bp)

    # Dashboard Blueprint (همینی که الان ساختیم)
    from app.dashboard import dashboard_bp
    app.register_blueprint(dashboard_bp)
    from app.auth import auth_bp
    app.register_blueprint(auth_bp)

    @app.route("/health")
    def health():
        return "ok"

    return app