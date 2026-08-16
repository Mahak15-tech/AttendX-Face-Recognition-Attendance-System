import os

from flask import Flask, render_template
from flask_login import login_required

import config
from extensions import db, login_manager
from models import AdminUser


def create_app():

    app = Flask(__name__)

    app.config.from_object(config)

    # ---------------------------------------------------------
    # Directories
    # ---------------------------------------------------------

    os.makedirs(config.FACES_DIR, exist_ok=True)
    os.makedirs(config.MODEL_DIR, exist_ok=True)

    # ---------------------------------------------------------
    # Extensions
    # ---------------------------------------------------------

    db.init_app(app)
    login_manager.init_app(app)

    # ---------------------------------------------------------
    # Login manager
    # ---------------------------------------------------------

    @login_manager.user_loader
    def load_user(user_id):

        return db.session.get(
            AdminUser,
            int(user_id)
        )

    # ---------------------------------------------------------
    # Blueprints
    # ---------------------------------------------------------

    from blueprints import (
        auth,
        dashboard,
        scan,
        people,
        logs,
        settings
    )

    app.register_blueprint(auth.bp)
    app.register_blueprint(dashboard.bp)
    app.register_blueprint(scan.bp)
    app.register_blueprint(people.bp)
    app.register_blueprint(logs.bp)
    app.register_blueprint(settings.bp)

    # ---------------------------------------------------------
    # Database
    # ---------------------------------------------------------

    with app.app_context():

        db.create_all()

        _ensure_default_admin()


    return app


def _ensure_default_admin():
    """
    Create the initial administrator account
    from environment variables.
    """

    if AdminUser.query.count() == 0:

        email = os.environ.get("ADMIN_EMAIL")
        password = os.environ.get("ADMIN_PASSWORD")

        if not email or not password:

            raise RuntimeError(
                "ADMIN_EMAIL and ADMIN_PASSWORD "
                "must be configured."
            )

        admin = AdminUser(
            name="Administrator",
            email=email,
            role="admin"
        )

        admin.set_password(password)

        db.session.add(admin)
        db.session.commit()

        print(
            f"[AUTH] Initial admin created: {email}"
        )


if __name__ == "__main__":

    app = create_app()

    app.run(
        debug=True
    )