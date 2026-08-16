import csv
import io
from flask import Blueprint, render_template, request, Response
from flask_login import login_required

from models import AttendanceLog, Person

bp = Blueprint("logs", __name__)


def _filtered_query():
    q = AttendanceLog.query.join(Person)
    department = request.args.get("department")
    status = request.args.get("status")
    start = request.args.get("start")
    end = request.args.get("end")

    if department and department != "all":
        q = q.filter(Person.department == department)
    if status and status != "all":
        q = q.filter(AttendanceLog.status == status)
    if start:
        q = q.filter(AttendanceLog.date >= start)
    if end:
        q = q.filter(AttendanceLog.date <= end)
    return q.order_by(AttendanceLog.date.desc(), AttendanceLog.time.desc())


@bp.route("/logs")
@login_required
def index():
    rows = _filtered_query().all()
    departments = sorted({p.department for p in Person.query.all()})
    return render_template(
        "logs.html", rows=rows, departments=departments,
        selected_department=request.args.get("department", "all"),
        selected_status=request.args.get("status", "all"),
    )


@bp.route("/logs/export")
@login_required
def export():
    rows = _filtered_query().all()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Name", "ID", "Department", "Date", "Time", "Status", "Confidence"])
    for r in rows:
        writer.writerow([r.person.name, r.person.id, r.person.department, r.date, r.time, r.status, r.confidence])
    return Response(
        buf.getvalue(), mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=attendance_logs.csv"},
    )
