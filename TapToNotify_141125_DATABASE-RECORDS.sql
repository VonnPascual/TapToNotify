-- MySQL dump 10.13  Distrib 8.0.43, for Win64 (x86_64)
--
-- Host: 127.0.0.1    Database: taptonotify_v2
-- ------------------------------------------------------
-- Server version	8.0.43

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `admin`
--

DROP TABLE IF EXISTS `admin`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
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
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `admin`
--

LOCK TABLES `admin` WRITE;
/*!40000 ALTER TABLE `admin` DISABLE KEYS */;
INSERT INTO `admin` VALUES (1,'VonnP','admin123','Vonn Dominic B. Pascual','vonnpascual60205@gmail.com','2025-11-11 22:49:21');
/*!40000 ALTER TABLE `admin` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `attendance`
--

DROP TABLE IF EXISTS `attendance`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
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
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `attendance`
--

LOCK TABLES `attendance` WRITE;
/*!40000 ALTER TABLE `attendance` DISABLE KEYS */;
INSERT INTO `attendance` VALUES (2,6,'2025-11-12','18:21:20','19:40:06','Not Yet'),(3,6,'2025-11-12','20:21:41',NULL,'Not Yet'),(5,8,'2025-11-13','23:17:50','23:17:58','Not Yet'),(6,8,'2025-11-13','23:18:04',NULL,'Not Yet'),(7,8,'2025-11-14','00:36:32','00:36:41','Not Yet'),(8,8,'2025-11-14','00:36:47','01:57:06','Not Yet'),(9,9,'2025-11-14','00:47:54','00:48:01','Not Yet'),(10,9,'2025-11-14','00:48:07','01:56:59','Not Yet'),(11,10,'2025-11-14','01:00:10','01:00:38','Not Yet'),(12,10,'2025-11-14','01:43:07','01:43:33','Not Yet'),(13,10,'2025-11-14','01:43:41','01:43:53','Not Yet'),(14,10,'2025-11-14','01:57:15','01:57:24','Not Yet'),(15,10,'2025-11-14','02:19:33','02:19:47','Not Yet'),(16,8,'2025-11-14','06:42:48','06:43:01','Not Yet'),(17,9,'2025-11-14','07:39:20','07:39:30','Not Yet'),(18,10,'2025-11-14','09:53:23','09:53:34','Not Yet'),(19,11,'2025-11-14','10:09:10','10:09:36','Not Yet'),(20,11,'2025-11-14','10:09:45','10:09:54','Not Yet'),(21,11,'2025-11-14','10:10:00','10:10:20','Not Yet');
/*!40000 ALTER TABLE `attendance` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `gradelevels`
--

DROP TABLE IF EXISTS `gradelevels`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `gradelevels` (
  `grade_id` int NOT NULL AUTO_INCREMENT,
  `grade_name` varchar(50) NOT NULL,
  PRIMARY KEY (`grade_id`),
  UNIQUE KEY `grade_name` (`grade_name`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `gradelevels`
--

LOCK TABLES `gradelevels` WRITE;
/*!40000 ALTER TABLE `gradelevels` DISABLE KEYS */;
INSERT INTO `gradelevels` VALUES (1,'Grade 1'),(2,'Grade 2'),(3,'Grade 3'),(4,'Grade 4'),(5,'Grade 5'),(6,'Grade 6');
/*!40000 ALTER TABLE `gradelevels` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `parent`
--

DROP TABLE IF EXISTS `parent`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `parent` (
  `parent_id` int NOT NULL AUTO_INCREMENT,
  `parent_username` varchar(100) DEFAULT NULL,
  `parent_name` varchar(100) NOT NULL,
  `parent_email` varchar(100) NOT NULL,
  `parent_password_hash` varchar(255) NOT NULL,
  `created_on` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`parent_id`),
  UNIQUE KEY `parent_email` (`parent_email`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `parent`
--

LOCK TABLES `parent` WRITE;
/*!40000 ALTER TABLE `parent` DISABLE KEYS */;
INSERT INTO `parent` VALUES (1,NULL,'testparent','testparent@gmail.com','test123','2025-11-12 14:36:17'),(2,NULL,'TEST2','test2@gmail.com','123','2025-11-12 20:24:45'),(3,NULL,'TEST3','test3@gmail.com','123','2025-11-12 20:58:46'),(4,NULL,'VonnP','raidenshogunshallcomehome@gmail.com','123','2025-11-14 00:56:37'),(5,NULL,'Vilma Pascual','pascualvim@gmail.com','pass123','2025-11-14 00:58:31'),(6,NULL,'Junnifer Cruz','boni266@gmail.com','qwertyui','2025-11-14 10:05:13');
/*!40000 ALTER TABLE `parent` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `report`
--

DROP TABLE IF EXISTS `report`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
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
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `report`
--

LOCK TABLES `report` WRITE;
/*!40000 ALTER TABLE `report` DISABLE KEYS */;
/*!40000 ALTER TABLE `report` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `student`
--

DROP TABLE IF EXISTS `student`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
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
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `student`
--

LOCK TABLES `student` WRITE;
/*!40000 ALTER TABLE `student` DISABLE KEYS */;
INSERT INTO `student` VALUES (5,'2025-1-00003','Jane','Doe','2','5','static/qr_codes\\student_5.png',3,'inactive','2025-11-12 16:15:56','2025-11-12 20:58:46'),(6,'2025-1-00004','Vonn Dominic','Pascual','3','6','static/qr_codes\\student_6.png',2,'inactive','2025-11-12 16:16:45','2025-11-12 20:24:45'),(7,'2025-1-00007','Test1','Test1','3','7','static/qr_codes\\student_7.png',2,'active','2025-11-12 21:03:32','2025-11-12 21:03:32'),(8,'2025-1-00008','Victoria','Phrixus','4','8','static/qr_codes\\student_8.png',NULL,'active','2025-11-13 22:47:48','2025-11-14 00:59:02'),(9,'2025-1-00009','July','Cassidy','5','9','static/qr_codes\\student_9.png',NULL,'active','2025-11-14 00:45:20','2025-11-14 00:45:20'),(10,'2025-1-00010','Tory','Steph','6','10','static/qr_codes\\student_10.png',5,'active','2025-11-14 00:59:25','2025-11-14 00:59:25'),(11,'2025-1-00005','Bonibell','Cruz','2','11','static/qr_codes\\student_11.png',6,'active','2025-11-14 10:02:45','2025-11-14 10:05:13');
/*!40000 ALTER TABLE `student` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `system_log`
--

DROP TABLE IF EXISTS `system_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `system_log` (
  `log_id` int NOT NULL AUTO_INCREMENT,
  `user_type` enum('Admin','Parent') NOT NULL,
  `user_id` int NOT NULL,
  `action` varchar(255) NOT NULL,
  `timestamp` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`log_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `system_log`
--

LOCK TABLES `system_log` WRITE;
/*!40000 ALTER TABLE `system_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `system_log` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-11-14 12:57:54
