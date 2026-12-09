CREATE DATABASE IF NOT EXISTS civicshield
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE civicshield;

-- ============ SHARED ============
CREATE TABLE users (
  id            INT AUTO_INCREMENT PRIMARY KEY,
  full_name     VARCHAR(100) NOT NULL,
  email         VARCHAR(120) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role          ENUM('user','admin') NOT NULL DEFAULT 'user',
  created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE contact_messages (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  name       VARCHAR(100) NOT NULL,
  email      VARCHAR(120) NOT NULL,
  message    TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============ MODULE A: URBAN SAFETY ============
CREATE TABLE complaints (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  complaint_no VARCHAR(20) NOT NULL UNIQUE,       -- e.g. CS-2026-0001
  user_id      INT NOT NULL,
  category     ENUM('pothole','streetlight','garbage','water_leakage','other') NOT NULL,
  ai_suggested_category VARCHAR(50) NULL,
  description  TEXT,
  address      VARCHAR(255),
  latitude     DECIMAL(10,7),
  longitude    DECIMAL(10,7),
  status       ENUM('submitted','under_review','in_progress','resolved','rejected')
               NOT NULL DEFAULT 'submitted',
  created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE complaint_images (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  complaint_id INT NOT NULL,
  image_path   VARCHAR(255) NOT NULL,
  uploaded_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE
);

CREATE TABLE complaint_status_history (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  complaint_id INT NOT NULL,
  old_status   VARCHAR(20),
  new_status   VARCHAR(20) NOT NULL,
  changed_by   INT NOT NULL,
  remarks      VARCHAR(255),
  changed_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE,
  FOREIGN KEY (changed_by)   REFERENCES users(id)
);

-- ============ MODULE B: DIGITAL SAFETY ============
CREATE TABLE threat_checks (
  id            INT AUTO_INCREMENT PRIMARY KEY,
  user_id       INT NOT NULL,
  input_type    ENUM('message','url') NOT NULL,
  input_excerpt VARCHAR(200) NOT NULL,   -- short excerpt only, never full text
  risk_level    ENUM('low','medium','high') NOT NULL,
  indicators    TEXT,                    -- warning signs found
  checked_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE assessment_questions (
  id            INT AUTO_INCREMENT PRIMARY KEY,
  question_text VARCHAR(255) NOT NULL,
  topic         VARCHAR(50) NOT NULL,    -- passwords, mfa, updates, phishing...
  weight        INT NOT NULL DEFAULT 1,
  recommendation VARCHAR(255)            -- shown if answered unsafely
);

CREATE TABLE assessment_results (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  user_id     INT NOT NULL,
  score       INT NOT NULL,
  result      ENUM('good','needs_improvement','at_risk') NOT NULL,
  main_concern VARCHAR(100),
  taken_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE lessons (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  title      VARCHAR(150) NOT NULL,
  category   VARCHAR(50)  NOT NULL,
  content    TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE quiz_questions (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  question_text  VARCHAR(255) NOT NULL,
  option_a       VARCHAR(150) NOT NULL,
  option_b       VARCHAR(150) NOT NULL,
  option_c       VARCHAR(150) NOT NULL,
  option_d       VARCHAR(150) NOT NULL,
  correct_option CHAR(1) NOT NULL,
  explanation    VARCHAR(255)
);

CREATE TABLE quiz_attempts (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  user_id     INT NOT NULL,
  score       INT NOT NULL,
  total       INT NOT NULL,
  attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);