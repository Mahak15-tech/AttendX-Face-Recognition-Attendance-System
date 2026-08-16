from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from blueprints.decorators import admin_required

from extensions import db
from models import Settings

bp = Blueprint("settings", __name__)


@bp.route("/settings", methods=["GET", "POST"])
@admin_required
def index():
    settings = Settings.get()
    if request.method == "POST":
        settings.sensitivity = int(request.form.get("sensitivity", settings.sensitivity))
        settings.late_cutoff = request.form.get("late_cutoff", settings.late_cutoff)
        settings.sound_on_match = "sound_on_match" in request.form
        settings.camera_source = request.form.get("camera_source", settings.camera_source)
        settings.weekly_email = "weekly_email" in request.form
        db.session.commit()
        flash("Settings saved.", "success")
        return redirect(url_for("settings.index"))
    return render_template("settings.html", settings=settings)
