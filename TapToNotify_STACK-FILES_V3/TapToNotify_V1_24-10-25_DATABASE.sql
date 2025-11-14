-- =============================================
-- DATABASE: tap_to_notify
-- DESCRIPTION: Core database schema for the
-- Tap to Notify: QR-Based ID System
-- Supports integration with Python, MySQL,
-- and front-end web application
-- =============================================

CREATE DATABASE IF NOT EXISTS TAPTONOTIFY_V2;
USE TAPTONOTIFY_V2;

-- ============================================================
-- 1. ADMIN TABLE
-- ============================================================
CREATE TABLE Admin (
    admin_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    created_on DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Predefined Admin Account
-- (Replace password_hash with actual hashed password later)
INSERT INTO Admin (username, password_hash, full_name, email)
VALUES ('VonnP', 'admin123', 'Vonn Dominic B. Pascual', 'vonnpascual60205@gmail.com');

-- ============================================================
-- 2. PARENT TABLE
-- ============================================================
CREATE TABLE Parent (
    parent_id INT AUTO_INCREMENT PRIMARY KEY,
    parent_name VARCHAR(100) NOT NULL,
    parent_email VARCHAR(100) NOT NULL UNIQUE,
    parent_password_hash VARCHAR(255) NOT NULL,
    created_on DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- 3. STUDENT TABLE
-- ============================================================
CREATE TABLE Student (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    learner_number VARCHAR(50) NOT NULL UNIQUE,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    grade_level VARCHAR(50) NOT NULL,
    qr_data TEXT NOT NULL,                -- stores QR text/data string
    qr_image_path VARCHAR(255) NOT NULL,  -- stores the image file path for QR
    parent_id INT,
    FOREIGN KEY (parent_id) REFERENCES Parent(parent_id) ON DELETE SET NULL
);

-- ============================================================
-- 4. ATTENDANCE TABLE
-- ============================================================
CREATE TABLE Attendance (
    attendance_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    date DATE NOT NULL,
    log_in_time TIME,
    log_out_time TIME,
    status ENUM('Present', 'Absent', 'Late', 'On Time', 'Not Yet') DEFAULT 'Not Yet',
    FOREIGN KEY (student_id) REFERENCES Student(student_id) ON DELETE CASCADE
);

-- This table will be dynamically updated when a student’s QR code is scanned.

-- ============================================================
-- 5. REPORT TABLE
-- ============================================================
CREATE TABLE Report (
    report_id INT AUTO_INCREMENT PRIMARY KEY,
    generated_on DATETIME DEFAULT CURRENT_TIMESTAMP,
    report_type ENUM('Daily', 'Weekly', 'Monthly', 'Custom') DEFAULT 'Daily',
    generated_by ENUM('Admin', 'Parent') NOT NULL,
    generated_by_id INT NOT NULL,
    file_path VARCHAR(255),  -- optional: if PDF report is stored
    FOREIGN KEY (generated_by_id) REFERENCES Admin(admin_id)
);

-- ============================================================
-- 6. SYSTEM LOGS 
-- ============================================================
CREATE TABLE System_Log (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    user_type ENUM('Admin', 'Parent') NOT NULL,
    user_id INT NOT NULL,
    action VARCHAR(255) NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

