from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from extensions import db
from models import AdminUser

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = AdminUser.query.filter_by(email=email).first()

        if user and user.check_password(password):

            login_user(user)

            return redirect(url_for("dashboard.index"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


@bp.route("/logout")
@login_required
def logout():

    logout_user()

    return redirect(url_for("auth.login"))


@bp.route("/signup", methods=["GET", "POST"])
def signup():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get(
            "confirm_password",
            ""
        )

        if not name or not email or not password:

            flash(
                "Please fill in all fields.",
                "error"
            )

            return redirect(url_for("auth.signup"))

        if password != confirm_password:

            flash(
                "Passwords do not match.",
                "error"
            )

            return redirect(url_for("auth.signup"))

        if len(password) < 8:

            flash(
                "Password must be at least 8 characters.",
                "error"
            )

            return redirect(url_for("auth.signup"))

        existing_user = AdminUser.query.filter_by(
            email=email
        ).first()

        if existing_user:

            flash(
                "An account with this email already exists.",
                "error"
            )

            return redirect(url_for("auth.signup"))

        user = AdminUser(
            name=name,
            email=email,
            role="user"
        )

        user.set_password(password)

        db.session.add(user)

        try:

            db.session.commit()

        except Exception as exc:

            db.session.rollback()

            print(f"[AUTH] Signup error: {exc}")

            flash(
                "Could not create account.",
                "error"
            )

            return redirect(url_for("auth.signup"))

        flash(
            "Account created successfully. Please log in.",
            "success"
        )

        return redirect(url_for("auth.login"))

    return render_template("signup.html")


# =========================================================
# PROFILE
# =========================================================

@bp.route("/profile")
@login_required
def profile():

    return render_template(
        "profile.html",
        user=current_user
    )


# =========================================================
# UPDATE PROFILE
# =========================================================

@bp.route("/profile/update", methods=["POST"])
@login_required
def update_profile():

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()

    if not name or not email:

        flash(
            "Name and email are required.",
            "error"
        )

        return redirect(url_for("auth.profile"))

    # Check whether another account already uses this email
    existing_user = AdminUser.query.filter(
        AdminUser.email == email,
        AdminUser.id != current_user.id
    ).first()

    if existing_user:

        flash(
            "That email address is already registered.",
            "error"
        )

        return redirect(url_for("auth.profile"))

    current_user.name = name
    current_user.email = email

    try:

        db.session.commit()

        flash(
            "Profile updated successfully.",
            "success"
        )

    except Exception as exc:

        db.session.rollback()

        print(f"[AUTH] Profile update error: {exc}")

        flash(
            "Could not update your profile.",
            "error"
        )

    return redirect(url_for("auth.profile"))


# =========================================================
# CHANGE PASSWORD
# =========================================================

@bp.route("/profile/password", methods=["POST"])
@login_required
def change_password():

    current_password = request.form.get(
        "current_password",
        ""
    )

    new_password = request.form.get(
        "new_password",
        ""
    )

    confirm_password = request.form.get(
        "confirm_password",
        ""
    )

    # Verify current password
    if not current_user.check_password(
        current_password
    ):

        flash(
            "Current password is incorrect.",
            "error"
        )

        return redirect(url_for("auth.profile"))

    if len(new_password) < 8:

        flash(
            "New password must be at least 8 characters.",
            "error"
        )

        return redirect(url_for("auth.profile"))

    if new_password != confirm_password:

        flash(
            "New passwords do not match.",
            "error"
        )

        return redirect(url_for("auth.profile"))

    if current_user.check_password(new_password):

        flash(
            "New password must be different from your current password.",
            "error"
        )

        return redirect(url_for("auth.profile"))

    current_user.set_password(new_password)

    try:

        db.session.commit()

        flash(
            "Password changed successfully.",
            "success"
        )

    except Exception as exc:

        db.session.rollback()

        print(f"[AUTH] Password change error: {exc}")

        flash(
            "Could not change password.",
            "error"
        )

    return redirect(url_for("auth.profile"))