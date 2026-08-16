import os
import base64
import cv2
import numpy as np

from insightface.app import FaceAnalysis


# ============================================================
# INSIGHTFACE MODEL
# ============================================================

FACE_MODEL_NAME = "buffalo_l"
DETECTION_SIZE = (640, 640)

_face_app = None


def get_face_model():
    """
    Load the pretrained InsightFace CNN model once.

    The model is loaded only on the first request and then
    reused for subsequent requests.
    """

    global _face_app

    if _face_app is None:

        print("[CNN] Loading InsightFace buffalo_l model...")

        _face_app = FaceAnalysis(
            name=FACE_MODEL_NAME,
            providers=["CPUExecutionProvider"]
        )

        _face_app.prepare(
            ctx_id=0,
            det_size=DETECTION_SIZE
        )

        print("[CNN] InsightFace model loaded successfully.")

    return _face_app


# ============================================================
# IMAGE DECODING
# ============================================================

def data_url_to_bgr(data_url):
    """
    Convert browser canvas data URL into OpenCV BGR image.
    """

    if not data_url or "," not in data_url:
        raise ValueError("Invalid image data")

    _, encoded = data_url.split(",", 1)

    try:
        img_bytes = base64.b64decode(encoded)
    except Exception as exc:
        raise ValueError("Invalid base64 image") from exc

    image_array = np.frombuffer(
        img_bytes,
        dtype=np.uint8
    )

    image = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR
    )

    if image is None:
        raise ValueError("Could not decode image")

    return image


# ============================================================
# FACE DETECTION
# ============================================================

def detect_faces(bgr_image):
    """
    Detect faces using InsightFace.
    """

    model = get_face_model()

    faces = model.get(bgr_image)

    return faces


def get_single_face(bgr_image):
    """
    Return the largest detected face.

    If zero or multiple faces are detected,
    return None.
    """

    faces = detect_faces(bgr_image)

    if len(faces) == 0:
        return None

    if len(faces) > 1:
        return None

    return faces[0]


# ============================================================
# CNN EMBEDDING
# ============================================================

def generate_embedding(bgr_image):
    """
    Generate a normalized 512-dimensional
    InsightFace CNN embedding.
    """

    face = get_single_face(bgr_image)

    if face is None:
        return None

    embedding = face.embedding.astype(np.float32)

    norm = np.linalg.norm(embedding)

    if norm == 0:
        return None

    embedding = embedding / norm

    return embedding


# ============================================================
# EMBEDDING SERIALIZATION
# ============================================================

def embedding_to_bytes(embedding):
    """
    Convert numpy embedding to database-safe bytes.
    """

    embedding = np.asarray(
        embedding,
        dtype=np.float32
    )

    return embedding.tobytes()


def bytes_to_embedding(data):
    """
    Convert database bytes back into numpy embedding.
    """

    return np.frombuffer(
        data,
        dtype=np.float32
    )


# ============================================================
# COSINE SIMILARITY
# ============================================================

def cosine_similarity(a, b):
    """
    Calculate cosine similarity between two embeddings.

    Value is approximately between -1 and 1.
    Higher means more similar.
    """

    a = np.asarray(
        a,
        dtype=np.float32
    )

    b = np.asarray(
        b,
        dtype=np.float32
    )

    a_norm = np.linalg.norm(a)
    b_norm = np.linalg.norm(b)

    if a_norm == 0 or b_norm == 0:
        return 0.0

    return float(
        np.dot(a, b) /
        (a_norm * b_norm)
    )


# ============================================================
# FIND BEST MATCH
# ============================================================

def find_best_match(
    query_embedding,
    stored_embeddings,
    threshold=0.45
):
    """
    Compare a live CNN embedding against all stored
    embeddings.

    stored_embeddings format:

    {
        "24": [embedding1, embedding2],
        "25": [embedding1, embedding2],
    }

    Each person can therefore have multiple face samples.
    """

    if query_embedding is None:
        return None, 0.0

    if not stored_embeddings:
        return None, 0.0

    best_person_id = None
    best_similarity = -1.0

    # ---------------------------------------------------------
    # Compare against every enrolled person
    # ---------------------------------------------------------

    for person_id, embeddings in stored_embeddings.items():

        for stored_embedding in embeddings:

            try:

                stored_embedding = np.asarray(
                    stored_embedding,
                    dtype=np.float32
                )

                # Safety check
                if stored_embedding.shape != query_embedding.shape:

                    print(
                        f"[CNN] Shape mismatch for "
                        f"{person_id}: "
                        f"{stored_embedding.shape} "
                        f"vs "
                        f"{query_embedding.shape}"
                    )

                    continue

                similarity = cosine_similarity(
                    query_embedding,
                    stored_embedding
                )

                print(
                    f"[CNN] "
                    f"person_id={person_id}, "
                    f"similarity={similarity:.4f}"
                )

                # Keep the highest similarity
                if similarity > best_similarity:

                    best_similarity = similarity
                    best_person_id = person_id

            except Exception as exc:

                print(
                    f"[CNN] Comparison error "
                    f"for {person_id}: {exc}"
                )

    # ---------------------------------------------------------
    # No valid embeddings
    # ---------------------------------------------------------

    if best_person_id is None:
        return None, 0.0

    # ---------------------------------------------------------
    # Apply threshold
    # ---------------------------------------------------------

    if best_similarity < threshold:

        print(
            f"[CNN] REJECTED: "
            f"person_id={best_person_id}, "
            f"similarity={best_similarity:.4f}, "
            f"threshold={threshold:.4f}"
        )

        return None, best_similarity

    # ---------------------------------------------------------
    # Accepted
    # ---------------------------------------------------------

    print(
        f"[CNN] ACCEPTED: "
        f"person_id={best_person_id}, "
        f"similarity={best_similarity:.4f}, "
        f"threshold={threshold:.4f}"
    )

    return best_person_id, best_similarity
# ============================================================
# RECOGNITION
# ============================================================

def recognize(
    bgr_image,
    stored_embeddings,
    threshold=0.55
):
    """
    Recognize a person from a webcam image.

    Parameters
    ----------
    bgr_image:
        OpenCV BGR image from webcam.

    stored_embeddings:
        List of tuples:
            (person_id, embedding_bytes)

    threshold:
        Minimum cosine similarity required
        for accepting a match.

    Returns
    -------
    person_id, similarity
    """

    # Generate query embedding
    query_embedding = generate_embedding(
        bgr_image
    )

    if query_embedding is None:

        print(
            "[CNN] No single face detected."
        )

        return None, 0.0

    # Find closest stored face
    person_id, similarity = find_best_match(
        query_embedding,
        stored_embeddings
    )

    print(
        f"[CNN] BEST MATCH: "
        f"person_id={person_id}, "
        f"similarity={similarity:.4f}, "
        f"threshold={threshold:.4f}"
    )

    # No valid match
    if person_id is None:
        return None, similarity

    # Reject low-confidence match
    if similarity < threshold:

        print(
            f"[CNN] REJECTED: "
            f"similarity {similarity:.4f} "
            f"< threshold {threshold:.4f}"
        )

        return None, similarity

    print(
        f"[CNN] ACCEPTED: "
        f"person_id={person_id}, "
        f"similarity={similarity:.4f}"
    )

    return person_id, similarity

