-- Optional: run this manually if you'd rather create the schema yourself
-- than let SQLAlchemy's db.create_all() do it on first launch.

CREATE DATABASE IF NOT EXISTS attendx CHARACTER SET utf8mb4;
USE attendx;

CREATE TABLE IF NOT EXISTS admin_users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  email VARCHAR(255) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS people (
  id VARCHAR(50) PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  department VARCHAR(255) NOT NULL,
  enrolled_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS attendance_logs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  person_id VARCHAR(50) NOT NULL,
  date DATE NOT NULL,
  time TIME NOT NULL,
  status VARCHAR(20) NOT NULL,
  confidence FLOAT,
  FOREIGN KEY (person_id) REFERENCES people(id) ON DELETE CASCADE,
  UNIQUE KEY uix_person_day (person_id, date)
);

CREATE TABLE IF NOT EXISTS settings (
  id INT PRIMARY KEY,
  sensitivity INT DEFAULT 65,
  late_cutoff VARCHAR(5) DEFAULT '09:15',
  sound_on_match BOOLEAN DEFAULT FALSE,
  camera_source VARCHAR(100) DEFAULT 'Built-in webcam',
  weekly_email BOOLEAN DEFAULT TRUE
);
