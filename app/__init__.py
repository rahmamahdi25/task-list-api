from flask import Flask
from flask_cors import CORS
from .db import db, migrate
from .models import task, goal
from .routes.task_routes import bp as tasks_bp
from .routes.goal_routes import bp as goals_bp
import os

def create_app(config=None):
    app = Flask(__name__)
    CORS(app)

    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('SQLALCHEMY_DATABASE_URI')

    # Render's Postgres closes database connections that sit idle. SQLAlchemy
    # keeps a pool of connections and doesn't notice when one has been closed,
    # so the first request after a quiet period used a dead connection and
    # failed with "SSL connection has been closed unexpectedly" (HTTP 500).
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
        # Check each pooled connection before using it, and reconnect if it's dead.
        "pool_pre_ping": True,
        # Replace connections older than 280 seconds so they don't go stale.
        "pool_recycle": 280,
    }

    if config:
        # Merge `config` into the app's configuration
        # to override the app's default settings for testing
        app.config.update(config)

    db.init_app(app)
    migrate.init_app(app, db)

    # Register Blueprints here
    app.register_blueprint(tasks_bp)
    app.register_blueprint(goals_bp)

    return app
