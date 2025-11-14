-- =============================================
-- Tap to Notify Database Backup
-- Complete Database Backup
-- Generated: 2025-11-14 09:54:07
-- Database: TAPTONOTIFY_V2
-- =============================================

SET FOREIGN_KEY_CHECKS=0;
SET SQL_MODE='NO_AUTO_VALUE_ON_ZERO';
SET NAMES utf8mb4;


-- 
-- Table structure for table `admin`
-- 
DROP TABLE IF EXISTS `admin`;
CREATE TABLE `admin` (
  `admin_id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `full_name` varchar(100) NOT NULL,
  `email` varchar(100) NOT NULL,
  `created_on` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`admin_id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 
-- Dumping data for table `admin` (1 records)
-- 
INSERT INTO `admin` (`admin_id`, `username`, `password_hash`, `full_name`, `email`, `created_on`) VALUES (1, 'VonnP', 'admin123', 'Vonn Dominic B. Pascual', 'vonnpascual60205@gmail.com', '2025-11-11 22:49:21');

-- 
-- Table structure for table `attendance`
-- 
DROP TABLE IF EXISTS `attendance`;
CREATE TABLE `attendance` (
  `attendance_id` int NOT NULL AUTO_INCREMENT,
  `student_id` int NOT NULL,
  `date` date NOT NULL,
  `log_in_time` time DEFAULT NULL,
  `log_out_time` time DEFAULT NULL,
  `status` enum('Present','Absent','Late','On Time','Not Yet') DEFAULT 'Not Yet',
  PRIMARY KEY (`attendance_id`),
  KEY `student_id` (`student_id`),
  CONSTRAINT `attendance_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `student` (`student_id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=19 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 
-- Dumping data for table `attendance` (16 records)
-- 
INSERT INTO `attendance` (`attendance_id`, `student_id`, `date`, `log_in_time`, `log_out_time`, `status`) VALUES (2, 6, '2025-11-12', '18:21:20', '19:40:06', 'Not Yet');
INSERT INTO `attendance` (`attendance_id`, `student_id`, `date`, `log_in_time`, `log_out_time`, `status`) VALUES (3, 6, '2025-11-12', '20:21:41', NULL, 'Not Yet');
INSERT INTO `attendance` (`attendance_id`, `student_id`, `date`, `log_in_time`, `log_out_time`, `status`) VALUES (5, 8, '2025-11-13', '23:17:50', '23:17:58', 'Not Yet');
INSERT INTO `attendance` (`attendance_id`, `student_id`, `date`, `log_in_time`, `log_out_time`, `status`) VALUES (6, 8, '2025-11-13', '23:18:04', NULL, 'Not Yet');
INSERT INTO `attendance` (`attendance_id`, `student_id`, `date`, `log_in_time`, `log_out_time`, `status`) VALUES (7, 8, '2025-11-14', '0:36:32', '0:36:41', 'Not Yet');
INSERT INTO `attendance` (`attendance_id`, `student_id`, `date`, `log_in_time`, `log_out_time`, `status`) VALUES (8, 8, '2025-11-14', '0:36:47', '1:57:06', 'Not Yet');
INSERT INTO `attendance` (`attendance_id`, `student_id`, `date`, `log_in_time`, `log_out_time`, `status`) VALUES (9, 9, '2025-11-14', '0:47:54', '0:48:01', 'Not Yet');
INSERT INTO `attendance` (`attendance_id`, `student_id`, `date`, `log_in_time`, `log_out_time`, `status`) VALUES (10, 9, '2025-11-14', '0:48:07', '1:56:59', 'Not Yet');
INSERT INTO `attendance` (`attendance_id`, `student_id`, `date`, `log_in_time`, `log_out_time`, `status`) VALUES (11, 10, '2025-11-14', '1:00:10', '1:00:38', 'Not Yet');
INSERT INTO `attendance` (`attendance_id`, `student_id`, `date`, `log_in_time`, `log_out_time`, `status`) VALUES (12, 10, '2025-11-14', '1:43:07', '1:43:33', 'Not Yet');
INSERT INTO `attendance` (`attendance_id`, `student_id`, `date`, `log_in_time`, `log_out_time`, `status`) VALUES (13, 10, '2025-11-14', '1:43:41', '1:43:53', 'Not Yet');
INSERT INTO `attendance` (`attendance_id`, `student_id`, `date`, `log_in_time`, `log_out_time`, `status`) VALUES (14, 10, '2025-11-14', '1:57:15', '1:57:24', 'Not Yet');
INSERT INTO `attendance` (`attendance_id`, `student_id`, `date`, `log_in_time`, `log_out_time`, `status`) VALUES (15, 10, '2025-11-14', '2:19:33', '2:19:47', 'Not Yet');
INSERT INTO `attendance` (`attendance_id`, `student_id`, `date`, `log_in_time`, `log_out_time`, `status`) VALUES (16, 8, '2025-11-14', '6:42:48', '6:43:01', 'Not Yet');
INSERT INTO `attendance` (`attendance_id`, `student_id`, `date`, `log_in_time`, `log_out_time`, `status`) VALUES (17, 9, '2025-11-14', '7:39:20', '7:39:30', 'Not Yet');
INSERT INTO `attendance` (`attendance_id`, `student_id`, `date`, `log_in_time`, `log_out_time`, `status`) VALUES (18, 10, '2025-11-14', '9:53:23', '9:53:34', 'Not Yet');

-- 
-- Table structure for table `gradelevels`
-- 
DROP TABLE IF EXISTS `gradelevels`;
CREATE TABLE `gradelevels` (
  `grade_id` int NOT NULL AUTO_INCREMENT,
  `grade_name` varchar(50) NOT NULL,
  PRIMARY KEY (`grade_id`),
  UNIQUE KEY `grade_name` (`grade_name`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 
-- Dumping data for table `gradelevels` (6 records)
-- 
INSERT INTO `gradelevels` (`grade_id`, `grade_name`) VALUES (1, 'Grade 1');
INSERT INTO `gradelevels` (`grade_id`, `grade_name`) VALUES (2, 'Grade 2');
INSERT INTO `gradelevels` (`grade_id`, `grade_name`) VALUES (3, 'Grade 3');
INSERT INTO `gradelevels` (`grade_id`, `grade_name`) VALUES (4, 'Grade 4');
INSERT INTO `gradelevels` (`grade_id`, `grade_name`) VALUES (5, 'Grade 5');
INSERT INTO `gradelevels` (`grade_id`, `grade_name`) VALUES (6, 'Grade 6');

-- 
-- Table structure for table `parent`
-- 
DROP TABLE IF EXISTS `parent`;
CREATE TABLE `parent` (
  `parent_id` int NOT NULL AUTO_INCREMENT,
  `parent_username` varchar(100) DEFAULT NULL,
  `parent_name` varchar(100) NOT NULL,
  `parent_email` varchar(100) NOT NULL,
  `parent_password_hash` varchar(255) NOT NULL,
  `created_on` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`parent_id`),
  UNIQUE KEY `parent_email` (`parent_email`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 
-- Dumping data for table `parent` (5 records)
-- 
INSERT INTO `parent` (`parent_id`, `parent_username`, `parent_name`, `parent_email`, `parent_password_hash`, `created_on`) VALUES (1, NULL, 'testparent', 'testparent@gmail.com', 'test123', '2025-11-12 14:36:17');
INSERT INTO `parent` (`parent_id`, `parent_username`, `parent_name`, `parent_email`, `parent_password_hash`, `created_on`) VALUES (2, NULL, 'TEST2', 'test2@gmail.com', '123', '2025-11-12 20:24:45');
INSERT INTO `parent` (`parent_id`, `parent_username`, `parent_name`, `parent_email`, `parent_password_hash`, `created_on`) VALUES (3, NULL, 'TEST3', 'test3@gmail.com', '123', '2025-11-12 20:58:46');
INSERT INTO `parent` (`parent_id`, `parent_username`, `parent_name`, `parent_email`, `parent_password_hash`, `created_on`) VALUES (4, NULL, 'VonnP', 'raidenshogunshallcomehome@gmail.com', '123', '2025-11-14 00:56:37');
INSERT INTO `parent` (`parent_id`, `parent_username`, `parent_name`, `parent_email`, `parent_password_hash`, `created_on`) VALUES (5, NULL, 'Vilma Pascual', 'pascualvim@gmail.com', 'pass123', '2025-11-14 00:58:31');

-- 
-- Table structure for table `report`
-- 
DROP TABLE IF EXISTS `report`;
CREATE TABLE `report` (
  `report_id` int NOT NULL AUTO_INCREMENT,
  `generated_on` datetime DEFAULT CURRENT_TIMESTAMP,
  `report_type` enum('Daily','Weekly','Monthly','Custom') DEFAULT 'Daily',
  `generated_by` enum('Admin','Parent') NOT NULL,
  `generated_by_id` int NOT NULL,
  `file_path` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`report_id`),
  KEY `generated_by_id` (`generated_by_id`),
  CONSTRAINT `report_ibfk_1` FOREIGN KEY (`generated_by_id`) REFERENCES `admin` (`admin_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 
-- No data for table `report`
-- 

-- 
-- Table structure for table `student`
-- 
DROP TABLE IF EXISTS `student`;
CREATE TABLE `student` (
  `student_id` int NOT NULL AUTO_INCREMENT,
  `learner_number` varchar(50) NOT NULL,
  `first_name` varchar(100) NOT NULL,
  `last_name` varchar(100) NOT NULL,
  `grade_level` varchar(50) NOT NULL,
  `qr_data` text,
  `qr_image_path` varchar(255) DEFAULT NULL,
  `parent_id` int DEFAULT NULL,
  `status` enum('active','inactive','deleted') DEFAULT 'active',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`student_id`),
  UNIQUE KEY `learner_number` (`learner_number`),
  KEY `parent_id` (`parent_id`),
  CONSTRAINT `student_ibfk_1` FOREIGN KEY (`parent_id`) REFERENCES `parent` (`parent_id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 
-- Dumping data for table `student` (6 records)
-- 
INSERT INTO `student` (`student_id`, `learner_number`, `first_name`, `last_name`, `grade_level`, `qr_data`, `qr_image_path`, `parent_id`, `status`, `created_at`, `updated_at`) VALUES (5, '2025-1-00003', 'Jane', 'Doe', '2', '5', 'static/qr_codes\\student_5.png', 3, 'inactive', '2025-11-12 16:15:56', '2025-11-12 20:58:46');
INSERT INTO `student` (`student_id`, `learner_number`, `first_name`, `last_name`, `grade_level`, `qr_data`, `qr_image_path`, `parent_id`, `status`, `created_at`, `updated_at`) VALUES (6, '2025-1-00004', 'Vonn Dominic', 'Pascual', '3', '6', 'static/qr_codes\\student_6.png', 2, 'inactive', '2025-11-12 16:16:45', '2025-11-12 20:24:45');
INSERT INTO `student` (`student_id`, `learner_number`, `first_name`, `last_name`, `grade_level`, `qr_data`, `qr_image_path`, `parent_id`, `status`, `created_at`, `updated_at`) VALUES (7, '2025-1-00007', 'Test1', 'Test1', '3', '7', 'static/qr_codes\\student_7.png', 2, 'active', '2025-11-12 21:03:32', '2025-11-12 21:03:32');
INSERT INTO `student` (`student_id`, `learner_number`, `first_name`, `last_name`, `grade_level`, `qr_data`, `qr_image_path`, `parent_id`, `status`, `created_at`, `updated_at`) VALUES (8, '2025-1-00008', 'Victoria', 'Phrixus', '4', '8', 'static/qr_codes\\student_8.png', NULL, 'active', '2025-11-13 22:47:48', '2025-11-14 00:59:02');
INSERT INTO `student` (`student_id`, `learner_number`, `first_name`, `last_name`, `grade_level`, `qr_data`, `qr_image_path`, `parent_id`, `status`, `created_at`, `updated_at`) VALUES (9, '2025-1-00009', 'July', 'Cassidy', '5', '9', 'static/qr_codes\\student_9.png', NULL, 'active', '2025-11-14 00:45:20', '2025-11-14 00:45:20');
INSERT INTO `student` (`student_id`, `learner_number`, `first_name`, `last_name`, `grade_level`, `qr_data`, `qr_image_path`, `parent_id`, `status`, `created_at`, `updated_at`) VALUES (10, '2025-1-00010', 'Tory', 'Steph', '6', '10', 'static/qr_codes\\student_10.png', 5, 'active', '2025-11-14 00:59:25', '2025-11-14 00:59:25');

-- 
-- Table structure for table `system_log`
-- 
DROP TABLE IF EXISTS `system_log`;
CREATE TABLE `system_log` (
  `log_id` int NOT NULL AUTO_INCREMENT,
  `user_type` enum('Admin','Parent') NOT NULL,
  `user_id` int NOT NULL,
  `action` varchar(255) NOT NULL,
  `timestamp` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`log_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 
-- No data for table `system_log`
-- 

-- =============================================
-- Backup completed successfully
-- Total tables processed: 7/7
-- =============================================
SET FOREIGN_KEY_CHECKS=1;
