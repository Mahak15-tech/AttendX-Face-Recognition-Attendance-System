# AttendX — Face Recognition Attendance System

AttendX is an AI-powered attendance management system that uses **face recognition** to automatically identify registered individuals and record their attendance.

The system provides a web-based interface for managing people, scanning faces, viewing attendance logs, and configuring attendance settings.

## Features

* 🔐 User authentication and login
* 👤 Person enrollment and management
* 📷 Computer webcam support
* 📱 Phone/IP camera support
* 🤖 AI-based face recognition using InsightFace
* 🧠 CNN-based 512-dimensional face embeddings
* ✅ Automatic attendance marking
* 📊 Attendance status and confidence score
* 📅 Daily attendance records
* 📋 Attendance logs
* ⚙️ Attendance and system settings
* 📈 Attendance prediction using machine learning
* 📱 Responsive interface for different screen sizes

## Technology Stack

### Frontend

* HTML5
* CSS3
* JavaScript
* Jinja2 Templates

### Backend

* Python
* Flask
* Flask-SQLAlchemy
* Flask-Login

### AI / Machine Learning

* InsightFace
* OpenCV
* NumPy
* Scikit-learn
* CNN-based face embeddings
* Cosine similarity

### Database

* SQLite / SQL database
* SQLAlchemy ORM

## How Face Recognition Works

AttendX follows these steps:

1. A person is enrolled in the system.
2. Face samples are captured and converted into face embeddings.
3. The embeddings are stored in the database.
4. During live scanning, a camera captures the person's face.
5. InsightFace detects the face and generates a 512-dimensional embedding.
6. The live embedding is compared with stored embeddings using cosine similarity.
7. The system selects the best matching person.
8. A similarity threshold is applied to prevent low-confidence matches.
9. If the match is accepted, attendance is automatically recorded.
10. The attendance result is displayed on the dashboard.

## Camera Support

AttendX supports two camera options:

### Computer Camera

Uses the computer's built-in or connected webcam through the browser.

### Phone / IP Camera

A phone can be used as an IP camera and streamed to AttendX over the local network.

The camera source can be selected directly from the Live Scan page.

## Project Structure

```text
AttendX/
│
├── app.py
├── config.py
├── extensions.py
├── models.py
├── recognition.py
├── requirements.txt
├── schema.sql
│
├── blueprints/
│   ├── auth.py
│   ├── dashboard.py
│   ├── logs.py
│   ├── people.py
│   ├── scan.py
│   └── settings.py
│
├── dataset/
│   └── Attendance_Prediction.csv
│
├── ml/
│   ├── attendance_model.pkl
│   ├── predict_attendance.py
│   └── train_attendance.py
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       ├── enroll.js
│       ├── main.js
│       └── scan.js
│
└── templates/
    ├── base.html
    ├── dashboard.html
    ├── login.html
    ├── logs.html
    ├── people.html
    ├── profile.html
    ├── scan.html
    ├── settings.html
    └── signup.html
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Mahak15-tech/AttendX-Face-Recognition-Attendance-System.git
cd AttendX-Face-Recognition-Attendance-System
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows:

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file based on `.env.example` and add the required configuration.

### 6. Run the application

```bash
python app.py
```

Open the application in your browser using the local address displayed by Flask.

## Recognition Configuration

The face recognition system uses cosine similarity to compare live face embeddings with enrolled embeddings.

The recognition threshold can be adjusted in the scanning configuration depending on camera quality, lighting, and recognition requirements.

A higher threshold provides stricter matching, while a lower threshold allows more matches but may increase the possibility of false positives.

## Camera Requirements

For reliable recognition:

* Use good lighting.
* Keep the face clearly visible.
* Avoid excessive movement.
* Keep the camera at a reasonable distance.
* Enroll multiple face samples when possible.
* Make sure the phone/IP camera and computer are connected to the same local network when using an IP camera.

## Security Notes

Do not commit sensitive files such as:

```text
.env
*.db
.venv/
venv/
```

Keep credentials, secret keys, and other private configuration outside the public repository.

## Future Improvements

Possible future enhancements include:

* Multi-camera support
* Cloud deployment
* Mobile application
* Advanced attendance analytics
* Email/SMS notifications
* Improved anti-spoofing
* GPU-accelerated recognition
* Export attendance reports
* Admin analytics dashboard
* Automatic absence notifications

## Author

**Mahak Sunil Kamble**

Computer Science & Engineering — Data Science

## License

This project is intended for educational, academic, and portfolio purposes.
