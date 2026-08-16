from flask import Blueprint, render_template, request, jsonify, current_app
from flask_login import login_required

from extensions import db
from models import Person, FaceEmbedding
import recognition


bp = Blueprint("people", __name__)


@bp.route("/people")
@login_required
def index():
    people = Person.query.order_by(Person.name).all()

    people_with_counts = [
        {
            "person": p,
            "samples": len(p.face_embeddings)
        }
        for p in people
    ]

    return render_template(
        "people.html",
        people=people_with_counts
    )


@bp.route("/people/enroll/sample", methods=["POST"])
@login_required
def enroll_sample():
    payload = request.get_json(silent=True) or {}

    person_id = (payload.get("person_id") or "").strip()
    data_url = payload.get("image")

    if not person_id or not data_url:
        return jsonify({
            "ok": False,
            "message": "Missing ID or image."
        }), 400

    if len(person_id) > 50:
        return jsonify({
            "ok": False,
            "message": "Person ID must be 50 characters or less."
        }), 400

    # ---------------------------------------------------------
    # Limit enrollment to 10 CNN samples
    # ---------------------------------------------------------

    current_count = FaceEmbedding.query.filter_by(
        person_id=person_id
    ).count()

    if current_count >= 10:
        return jsonify({
            "ok": False,
            "message": "Maximum 10 face samples reached."
        }), 400

    # ---------------------------------------------------------
    # Decode webcam image
    # ---------------------------------------------------------

    try:
        bgr = recognition.data_url_to_bgr(data_url)

    except Exception as exc:
        print(f"[ENROLLMENT] Image decode error: {exc}")

        return jsonify({
            "ok": False,
            "message": "Could not decode image."
        }), 400

    # ---------------------------------------------------------
    # Generate CNN embedding
    # ---------------------------------------------------------

    try:
        embedding = recognition.generate_embedding(bgr)

    except Exception as exc:
        print(f"[ENROLLMENT] CNN error: {exc}")

        return jsonify({
            "ok": False,
            "message": (
                "The face recognition model could not "
                "process this image."
            )
        }), 500

    if embedding is None:
        return jsonify({
            "ok": False,
            "message": (
                "No single face detected. "
                "Make sure exactly one face is visible "
                "and try again."
            )
        })

    # ---------------------------------------------------------
    # Create temporary Person if necessary
    # ---------------------------------------------------------

    try:
        person = Person.query.get(person_id)

        if person is None:
            person = Person(
                id=person_id,
                name=f"Pending-{person_id}",
                department="Pending"
            )

            db.session.add(person)
            db.session.flush()

        # -----------------------------------------------------
        # Store CNN embedding
        # -----------------------------------------------------

        face_embedding = FaceEmbedding(
            person_id=person_id,
            embedding=recognition.embedding_to_bytes(embedding)
        )

        db.session.add(face_embedding)
        db.session.commit()

    except Exception as exc:
        db.session.rollback()

        print(
            f"[DATABASE] Failed to save embedding: {exc}"
        )

        return jsonify({
            "ok": False,
            "message": "Could not save the face sample."
        }), 500

    count = FaceEmbedding.query.filter_by(
        person_id=person_id
    ).count()

    print(
        f"[ENROLLMENT] person_id={person_id}, "
        f"CNN sample={count}"
    )

    return jsonify({
        "ok": True,
        "samples": count,
        "message": (
            f"Face sample {count} captured successfully."
        )
    })


@bp.route("/people/enroll/save", methods=["POST"])
@login_required
def enroll_save():

    person_id = (request.form.get("person_id") or "").strip()
    name = (request.form.get("name") or "").strip()
    department = (request.form.get("department") or "").strip()

    if not (person_id and name and department):
        return jsonify({
            "ok": False,
            "message": "Fill in ID, name, and department."
        }), 400

    # ---------------------------------------------------------
    # Check CNN samples
    # ---------------------------------------------------------

    samples = FaceEmbedding.query.filter_by(
        person_id=person_id
    ).count()

    if samples == 0:
        return jsonify({
            "ok": False,
            "message": (
                "Capture at least one face sample first."
            )
        }), 400

    # ---------------------------------------------------------
    # Create/update person
    # ---------------------------------------------------------

    person = Person.query.get(person_id)

    if person is None:

        person = Person(
            id=person_id,
            name=name,
            department=department
        )

        db.session.add(person)

    else:

        person.name = name
        person.department = department

    try:

        db.session.commit()

    except Exception as exc:

        db.session.rollback()

        print(
            f"[DATABASE] Failed to save person: {exc}"
        )

        return jsonify({
            "ok": False,
            "message": "Could not save person information."
        }), 500

    print(
        f"[ENROLLMENT] Completed: "
        f"id={person_id}, "
        f"name={name}, "
        f"samples={samples}"
    )

    return jsonify({
        "ok": True,
        "message": (
            f"{name} enrolled successfully "
            f"with {samples} CNN face samples."
        )
    })


@bp.route("/people/<person_id>/delete", methods=["POST"])
@login_required
def delete(person_id):

    person = Person.query.get(person_id)

    if person is None:
        return jsonify({
            "ok": False,
            "message": "Person not found."
        }), 404

    try:

        db.session.delete(person)
        db.session.commit()

    except Exception as exc:

        db.session.rollback()

        print(
            f"[DATABASE] Delete error: {exc}"
        )

        return jsonify({
            "ok": False,
            "message": "Could not delete person."
        }), 500

    return jsonify({
        "ok": True
    })