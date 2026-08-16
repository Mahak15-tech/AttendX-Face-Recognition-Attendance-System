import joblib
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from flask import Blueprint, render_template
from flask_login import login_required

from extensions import db
from models import Person, AttendanceLog


bp = Blueprint("dashboard", __name__)


# ---------------------------------------------------------
# DATASET PATH
# ---------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = (
    BASE_DIR
    / "dataset"
    / "Attendance_Prediction.csv"
)
DATASET_PATH = (
    BASE_DIR
    / "dataset"
    / "Attendance_Prediction.csv"
)


# ---------------------------------------------------------
# DASHBOARD
# ---------------------------------------------------------

@bp.route("/")
@login_required
def index():

    # =====================================================
    # LIVE ATTENDANCE DATA
    # =====================================================

    total = Person.query.count()

    today = date.today()

    today_logs = (
        AttendanceLog.query
        .filter_by(date=today)
        .all()
    )

    present = len(today_logs)

    late = sum(
        1
        for record in today_logs
        if record.status == "Late"
    )

    absent = max(total - present, 0)


    # =====================================================
    # LAST 7 DAYS
    # =====================================================

    last7 = [
        today - timedelta(days=i)
        for i in range(6, -1, -1)
    ]

    week_counts = []

    for current_date in last7:

        count = (
            AttendanceLog.query
            .filter_by(date=current_date)
            .count()
        )

        week_counts.append({
            "day": current_date.strftime("%a"),
            "count": count
        })


    max_count = max(
        (item["count"] for item in week_counts),
        default=0
    )

    if max_count == 0:
        max_count = 1


    for item in week_counts:

        item["pct"] = round(
            (item["count"] / max_count) * 100
        )


    # =====================================================
    # RECENT ACTIVITY
    # =====================================================

    recent = (
        AttendanceLog.query
        .order_by(
            AttendanceLog.date.desc(),
            AttendanceLog.time.desc()
        )
        .limit(6)
        .all()
    )


    # =====================================================
    # DEFAULT DATASET VALUES
    # =====================================================

    dataset_total = 0
    dataset_present = 0
    dataset_absent = 0
    dataset_attendance_rate = 0

    avg_study_hours = 0
    avg_sleep_hours = 0
    avg_travel_time = 0

    course_stats = []
    year_stats = []
    gender_stats = []

    model_accuracy = 0
    accuracy_file = BASE_DIR / "ml" / "model_accuracy.txt"

    if accuracy_file.exists():
        try:
            model_accuracy = float(
                accuracy_file.read_text().strip()
            )
        except (ValueError, OSError):
            model_accuracy = 0

    # =====================================================
    # LOAD DATASET
    # =====================================================

    if DATASET_PATH.exists():

        try:

            df = pd.read_csv(DATASET_PATH)


            # -------------------------------------------------
            # DATASET TOTAL
            # -------------------------------------------------

            dataset_total = len(df)


            # -------------------------------------------------
            # ATTENDANCE
            # -------------------------------------------------

            if "attendance" in df.columns:

                attendance_values = (
                    pd.to_numeric(
                        df["attendance"],
                        errors="coerce"
                    )
                )

                attendance_values = attendance_values.dropna()


                if len(attendance_values) > 0:

                    dataset_present = int(
                        (attendance_values == 1).sum()
                    )

                    dataset_absent = int(
                        (attendance_values == 0).sum()
                    )

                    dataset_attendance_rate = round(
                        (
                            dataset_present
                            / len(attendance_values)
                        ) * 100,
                        2
                    )


            # -------------------------------------------------
            # STUDY HOURS
            # -------------------------------------------------

            if "study_hours" in df.columns:

                avg_study_hours = round(
                    pd.to_numeric(
                        df["study_hours"],
                        errors="coerce"
                    ).mean(),
                    2
                )


            # -------------------------------------------------
            # SLEEP HOURS
            # -------------------------------------------------

            if "sleep_hours" in df.columns:

                avg_sleep_hours = round(
                    pd.to_numeric(
                        df["sleep_hours"],
                        errors="coerce"
                    ).mean(),
                    2
                )


            # -------------------------------------------------
            # TRAVEL TIME
            # -------------------------------------------------

            if "travel_time_minutes" in df.columns:

                avg_travel_time = round(
                    pd.to_numeric(
                        df["travel_time_minutes"],
                        errors="coerce"
                    ).mean(),
                    2
                )


            # =================================================
            # COURSE-WISE ATTENDANCE
            # =================================================

            if (
                "course" in df.columns
                and "attendance" in df.columns
            ):

                course_data = (
                    df.groupby("course")["attendance"]
                    .mean()
                    .sort_values(ascending=False)
                )

                course_stats = [
                    {
                        "name": str(course),
                        "rate": round(
                            float(rate) * 100,
                            2
                        )
                    }
                    for course, rate
                    in course_data.items()
                ]


            # =================================================
            # YEAR-WISE ATTENDANCE
            # =================================================

            if (
                "year" in df.columns
                and "attendance" in df.columns
            ):

                year_data = (
                    df.groupby("year")["attendance"]
                    .mean()
                    .sort_index()
                )

                year_stats = [
                    {
                        "name": str(year),
                        "rate": round(
                            float(rate) * 100,
                            2
                        )
                    }
                    for year, rate
                    in year_data.items()
                ]


            # =================================================
            # GENDER-WISE ATTENDANCE
            # =================================================

            if (
                "gender" in df.columns
                and "attendance" in df.columns
            ):

                gender_data = (
                    df.groupby("gender")["attendance"]
                    .mean()
                    .sort_values(ascending=False)
                )

                gender_stats = [
                    {
                        "name": str(gender),
                        "rate": round(
                            float(rate) * 100,
                            2
                        )
                    }
                    for gender, rate
                    in gender_data.items()
                ]


        except Exception as error:

            print(
                "[DASHBOARD] Dataset error:",
                error
            )


    # =====================================================
    # RENDER DASHBOARD
    # =====================================================

    return render_template(
        "dashboard.html",

        # Live attendance
        present=present,
        absent=absent,
        late=late,
        total=total,

        # Weekly
        week_counts=week_counts,

        # Recent
        recent=recent,

        # Dataset
        dataset_total=dataset_total,
        dataset_present=dataset_present,
        dataset_absent=dataset_absent,
        dataset_attendance_rate=dataset_attendance_rate,

        # ML
        model_accuracy=model_accuracy,

        # Behaviour
        avg_study_hours=avg_study_hours,
        avg_sleep_hours=avg_sleep_hours,
        avg_travel_time=avg_travel_time,

        # Analytics
        course_stats=course_stats,
        year_stats=year_stats,
        gender_stats=gender_stats,
    )
