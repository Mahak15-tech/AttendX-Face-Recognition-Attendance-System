import os
import joblib
import pandas as pd


BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

MODEL_PATH = os.path.join(
    BASE_DIR,
    "ml",
    "attendance_model.pkl"
)


model = joblib.load(MODEL_PATH)


def predict_attendance(data):
    """
    Predict attendance for one student.

    data must be a dictionary containing
    the same feature names used during training.
    """

    df = pd.DataFrame([data])

    prediction = model.predict(df)[0]

    probability = None

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(df)[0]
        probability = float(max(probabilities))

    return {
        "prediction": int(prediction),
        "probability": probability
    }