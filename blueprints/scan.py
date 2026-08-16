from datetime import date, datetime

import cv2

from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required

from extensions import db
from models import Person, AttendanceLog, Settings, FaceEmbedding
import recognition


bp = Blueprint("scan", __name__)


# ============================================================
# SETTINGS
# ============================================================

FACE_SIMILARITY_THRESHOLD = 0.50

IP_CAMERA_URL = "http://10.47.84.101:8080/video"


# ============================================================
# PAGE
# ============================================================

@bp.route("/scan")
@login_required
def index():

    today_logs = (
        AttendanceLog.query
        .filter_by(date=date.today())
        .order_by(AttendanceLog.time.desc())
        .all()
    )

    return render_template(
        "scan.html",
        today_logs=today_logs
    )


# ============================================================
# LOAD STORED FACE EMBEDDINGS
# ============================================================

def load_stored_embeddings():

    records = FaceEmbedding.query.all()

    if not records:
        return None

    stored_embeddings = {}

    for record in records:

        try:

            embedding = recognition.bytes_to_embedding(
                record.embedding
            )

            stored_embeddings.setdefault(
                record.person_id,
                []
            ).append(embedding)

        except Exception as exc:

            print(
                f"[SCAN] Invalid embedding "
                f"{record.id}: {exc}"
            )

    return stored_embeddings


# ============================================================
# PROCESS RECOGNITION
# ============================================================

def process_face_image(bgr):

    if bgr is None:
        return {
            "ok": False,
            "message": "No camera frame received."
        }

    # --------------------------------------------------------
    # Generate InsightFace embedding
    # --------------------------------------------------------

    try:

        query_embedding = recognition.generate_embedding(
            bgr
        )

    except Exception as exc:

        print(f"[SCAN] CNN error: {exc}")

        return {
            "ok": False,
            "message": "Face recognition model failed."
        }

    if query_embedding is None:

        return {
            "ok": False,
            "message": (
                "No single face detected. "
                "Keep your face clearly visible."
            )
        }

    # --------------------------------------------------------
    # Load enrolled faces
    # --------------------------------------------------------

    stored_embeddings = load_stored_embeddings()

    if not stored_embeddings:

        return {
            "ok": False,
            "message": (
                "No enrolled faces found. "
                "Enroll a person first."
            )
        }

    # --------------------------------------------------------
    # Find best match
    # --------------------------------------------------------

    person_id, similarity = recognition.find_best_match(
        query_embedding,
        stored_embeddings,
        threshold=FACE_SIMILARITY_THRESHOLD
    )

    print(
        f"[RECOGNITION] "
        f"person_id={person_id}, "
        f"similarity={similarity}"
    )

    # --------------------------------------------------------
    # No match
    # --------------------------------------------------------

    if person_id is None:

        display_similarity = (
            round(float(similarity), 3)
            if similarity is not None
            else None
        )

        return {
            "ok": False,
            "message": (
                "No confident match. "
                "Make sure you're enrolled and well lit."
            ),
            "similarity": display_similarity
        }

    # --------------------------------------------------------
    # Find person
    # --------------------------------------------------------

    person = Person.query.get(person_id)

    if person is None:

        return {
            "ok": False,
            "message": (
                "Matched a face but that person "
                "record no longer exists."
            )
        }

    # --------------------------------------------------------
    # Attendance
    # --------------------------------------------------------

    today = date.today()

    existing = AttendanceLog.query.filter_by(
        person_id=person.id,
        date=today
    ).first()

    is_new = existing is None

    settings = Settings.get()

    if is_new:

        now = datetime.now()

        status = (
            "Late"
            if now.strftime("%H:%M") > settings.late_cutoff
            else "Present"
        )

        log = AttendanceLog(
            person_id=person.id,
            date=today,
            time=now.time(),
            status=status,
            confidence=float(similarity)
        )

        db.session.add(log)
        db.session.commit()

    else:

        status = existing.status
        now = datetime.now()

    # --------------------------------------------------------
    # Response
    # --------------------------------------------------------

    return {
        "ok": True,
        "matched": True,
        "is_new": is_new,

        "person": {
            "id": person.id,
            "name": person.name,
            "department": person.department
        },

        "confidence": round(
            float(similarity) * 100,
            1
        ),

        "similarity": round(
            float(similarity),
            4
        ),

        "status": status,

        "time": datetime.now().strftime("%H:%M")
    }


# ============================================================
# COMPUTER CAMERA RECOGNITION
# ============================================================

@bp.route("/scan/recognize", methods=["POST"])
@login_required
def recognize():

    payload = request.get_json(silent=True) or {}

    data_url = payload.get("image")

    if not data_url:

        return jsonify({
            "ok": False,
            "message": "No image received."
        }), 400

    # --------------------------------------------------------
    # Decode browser image
    # --------------------------------------------------------

    try:

        bgr = recognition.data_url_to_bgr(
            data_url
        )

    except Exception as exc:

        print(
            f"[SCAN] Image decode error: {exc}"
        )

        return jsonify({
            "ok": False,
            "message": "Could not decode image."
        }), 400

    # --------------------------------------------------------
    # Process
    # --------------------------------------------------------

    result = process_face_image(bgr)

    return jsonify(result)


# ============================================================
# PHONE / IP CAMERA RECOGNITION
# ============================================================

@bp.route("/scan/recognize_ip", methods=["POST"])
@login_required
def recognize_ip():

    camera = None

    try:

        print(
            "[IP CAMERA] Connecting to:",
            IP_CAMERA_URL
        )

        camera = cv2.VideoCapture(
            IP_CAMERA_URL
        )

        if not camera.isOpened():

            print(
                "[IP CAMERA] Could not open stream."
            )

            return jsonify({
                "ok": False,
                "message": (
                    "Could not connect to phone camera. "
                    "Make sure the phone and computer "
                    "are on the same Wi-Fi."
                )
            })

        # ----------------------------------------------------
        # Read frame
        # ----------------------------------------------------

        success, frame = camera.read()

        if not success or frame is None:

            print(
                "[IP CAMERA] Could not read frame."
            )

            return jsonify({
                "ok": False,
                "message": (
                    "Phone camera is connected, "
                    "but no frame was received."
                )
            })

        print(
            "[IP CAMERA] Frame received:",
            frame.shape
        )

        # ----------------------------------------------------
        # Recognition
        # ----------------------------------------------------

        result = process_face_image(frame)

        return jsonify(result)

    except Exception as exc:

        print(
            "[IP CAMERA] Error:",
            exc
        )

        return jsonify({
            "ok": False,
            "message": (
                "IP camera recognition failed."
            )
        }), 500

    finally:

        if camera is not None:

            camera.release()