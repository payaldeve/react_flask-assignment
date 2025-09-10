from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def create_app(test_config=None):
    app = Flask(__name__, static_folder="../frontend", static_url_path="/")
    app.config['SQLALCHEMY_DATABASE_URI'] = test_config.get('DATABASE_URI') if test_config else 'sqlite:///data.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)

    with app.app_context():
        # Import blueprints inside app context
        from comments import comments_bp
        from tasks import tasks_bp
        app.register_blueprint(tasks_bp, url_prefix='/api/tasks')
        app.register_blueprint(comments_bp, url_prefix='/api/tasks')
        db.create_all()

    return app
