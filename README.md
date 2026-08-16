# AttendX — Flask edition

A full working face-recognition attendance web app: Flask backend, MySQL
database, real webcam-based enrollment and recognition (OpenCV Haar cascade
+ LBPH — no dlib build step), login-gated admin console, and the misty-blue
glass-card interface from the design mockups, with scroll/hover/state
animations throughout.

## Quick start (SQLite, zero setup)
```
pip install -r requirements.txt
python app.py
```
Open http://localhost:5000 — sign in with `admin@attendx.app` / `attendx123`
(change this after logging in; there's no "change password" UI yet, so for
now update it directly in the DB or via a quick Python shell using
`AdminUser.set_password`). This mode uses a local SQLite file so you can
run and test everything immediately, no MySQL install required.

## Switching to MySQL
1. Install MySQL locally (or use one you already have).
2. Create a `.env` file (copy `.env.example`) with your credentials:
   ```
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=yourpassword
   DB_NAME=attendx
   ```
3. Either let the app create tables automatically (`db.create_all()` runs
   on first launch), or run `schema.sql` yourself first if you'd rather
   control the schema directly:
   ```
   mysql -u root -p < schema.sql
   ```
4. Run `python app.py` as before — it now talks to MySQL instead of SQLite.

## How to use it
1. **People** → fill in ID / name / department → start the camera →
   "Add sample" 2–3 times from different angles → "Save & train". This
   trains a fresh LBPH model from every enrolled person's saved samples.
2. **Live scan** → start the camera. It captures a frame every ~2.8s and
   checks it against the trained model; on a confident match it marks the
   person present for the day (once per day) and shows a result card.
3. **Dashboard** — today's present/absent/late/enrolled counts, a real
   7-day trend, and a recent-activity feed, all computed from the
   `attendance_logs` table.
4. **Logs** — filter by department/status/date range, export CSV.
5. **Settings** — recognition sensitivity, late-arrival cutoff, camera
   source, and notification toggles, persisted to the `settings` table.

## Project structure
```
app.py                 Flask app factory, blueprint registration, default admin
config.py               DB config (MySQL via env vars, SQLite fallback)
extensions.py            db / login_manager instances
models.py                AdminUser, Person, AttendanceLog, Settings
recognition.py           face detection (Haar) + recognition (LBPH)
schema.sql                manual MySQL schema, optional
blueprints/
  auth.py                 /login /logout
  dashboard.py              /
  scan.py                    /scan  +  /scan/recognize (JSON API)
  people.py                   /people  +  enroll/sample, enroll/save, delete
  logs.py                      /logs  +  /logs/export
  settings.py                   /settings
templates/                base.html + one template per page
static/css/style.css       design system + animations
static/js/                 main.js (scroll reveal), scan.js, enroll.js
instance/faces/            saved face samples per person (created at runtime)
instance/model/            trained LBPH model (created at runtime)
```

## Design & animation notes
- Palette: `#194569 #5F84A2 #91AEC4 #B7C0E1 #CADEEB #E9EEF4`. Type: Fraunces
  (headings), Inter (body/UI), JetBrains Mono (data/timestamps).
- Animated ambient background (slow drifting blurred gradient), page
  fade-in on load, scroll-reveal on every major section (`.reveal` class +
  `IntersectionObserver` in `main.js`), card hover-lift, growing weekly
  bars, a pulsing face-lock scan ring that turns solid green on a match,
  staggered check-in list entries, and `prefers-reduced-motion` support
  throughout.

## Honest limitations (read before submitting this as a final project)
- **Auth** is functional but minimal — one hardcoded default admin, no
  "forgot password" or registration flow. Fine for a solo-admin demo, not
  production-grade multi-admin auth.
- **LBPH recognition** is lightweight and dependency-free (why it's used
  here), but less accurate than embedding-based recognition (e.g.
  `face_recognition`/dlib, or a deep model like FaceNet/ArcFace). Capture
  5+ samples per person under varied lighting for best results. Swapping
  in a stronger model later only touches `recognition.py` — nothing else
  in the app needs to change.
- **Webcam access requires HTTPS or localhost** — browsers block camera
  access on plain HTTP from a non-localhost address, so this needs to run
  on `localhost` (as above) or behind HTTPS if you deploy it.
- I was not able to test the live face-recognition path against a real
  photo in the environment I built this in (no camera, no sample face
  images available) — I tested every route, the database layer, and all
  the error-handling paths (no face detected, no model trained yet,
  malformed requests) directly, and the detection/recognition code itself
  is the same logic already exercised in the earlier Streamlit build. Test
  the actual camera flow on your machine before treating it as final.
