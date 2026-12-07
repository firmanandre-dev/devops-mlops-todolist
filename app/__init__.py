"""
__init__.py - Application factory Flask dengan SQLAlchemy, MLOps, dan Monitoring.
"""

from typing import Optional
from flask import Flask

from .config import Config
from .models import db
from .monitoring import configure_logging, register_monitoring_hooks
from .storage import migrate_legacy_json_if_needed


def create_app(test_config: Optional[dict] = None) -> Flask:
    """Inisialisasi dan konfigurasi aplikasi Flask."""
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    configure_logging(app)
    register_monitoring_hooks(app)

    db.init_app(app)

    from .routes import main
    app.register_blueprint(main)

    with app.app_context():
        db.create_all()
        migrate_legacy_json_if_needed(app.config.get("LEGACY_JSON_FILE", ""))

    return app
