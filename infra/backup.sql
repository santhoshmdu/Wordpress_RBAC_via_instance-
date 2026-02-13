-- MariaDB dump 10.19  Distrib 10.4.32-MariaDB, for Win64 (AMD64)
--
-- Host: localhost    Database: wp_rbac
-- ------------------------------------------------------
-- Server version	10.4.32-MariaDB

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `activation_tokens`
--

DROP TABLE IF EXISTS `activation_tokens`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `activation_tokens` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `token` varchar(255) NOT NULL,
  `user_id` varchar(50) NOT NULL,
  `created_at` datetime DEFAULT current_timestamp(),
  `expires_at` datetime NOT NULL,
  `is_used` tinyint(1) DEFAULT NULL,
  `used_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_activation_tokens_token` (`token`),
  KEY `user_id` (`user_id`),
  KEY `ix_activation_tokens_id` (`id`),
  CONSTRAINT `activation_tokens_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `activation_tokens`
--

LOCK TABLES `activation_tokens` WRITE;
/*!40000 ALTER TABLE `activation_tokens` DISABLE KEYS */;
/*!40000 ALTER TABLE `activation_tokens` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `api_rate_limits`
--

DROP TABLE IF EXISTS `api_rate_limits`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `api_rate_limits` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `scope` varchar(50) DEFAULT NULL,
  `limit` int(11) DEFAULT NULL,
  `window_seconds` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_api_rate_limits_id` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `api_rate_limits`
--

LOCK TABLES `api_rate_limits` WRITE;
/*!40000 ALTER TABLE `api_rate_limits` DISABLE KEYS */;
/*!40000 ALTER TABLE `api_rate_limits` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `audit_logs`
--

DROP TABLE IF EXISTS `audit_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `audit_logs` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `event_type` varchar(100) DEFAULT NULL,
  `actor_user_id` varchar(50) DEFAULT NULL,
  `target_user_id` varchar(50) DEFAULT NULL,
  `resource_type` varchar(50) DEFAULT NULL,
  `resource_id` varchar(255) DEFAULT NULL,
  `ip_address` varchar(50) DEFAULT NULL,
  `user_agent` varchar(500) DEFAULT NULL,
  `metadata_info` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`metadata_info`)),
  `created_at` datetime DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `ix_audit_logs_id` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=216 DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `audit_logs`
--

LOCK TABLES `audit_logs` WRITE;
/*!40000 ALTER TABLE `audit_logs` DISABLE KEYS */;
INSERT INTO `audit_logs` VALUES (1,'LOGIN_FAILED',NULL,NULL,NULL,NULL,'127.0.0.1',NULL,'{\"email\": \"test@test.com\", \"reason\": \"Invalid credentials\"}','2025-12-20 19:02:25'),(2,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 19:03:57'),(3,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 19:06:49'),(4,'ROLE_PRIVILEGES_UPDATED','u-superadmin',NULL,'ROLE','ROLE_CREATOR',NULL,NULL,'{\"old_privileges\": [], \"new_privileges\": [\"POST_CREATE\", \"ROLE_CREATE\", \"USER_CREATE\"]}','2025-12-20 19:26:31'),(5,'ROLE_PRIVILEGES_UPDATED','u-superadmin',NULL,'ROLE','ROLE_CREATOR',NULL,NULL,'{\"old_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\"], \"new_privileges\": [\"POST_CREATE\", \"ROLE_CREATE\", \"USER_CREATE\"]}','2025-12-20 19:26:35'),(6,'ROLE_PRIVILEGES_UPDATED','u-superadmin',NULL,'ROLE','ROLE_CREATOR',NULL,NULL,'{\"old_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\"], \"new_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\"]}','2025-12-20 19:26:47'),(7,'ROLE_PRIVILEGES_UPDATED','u-superadmin',NULL,'ROLE','ROLE_CREATOR',NULL,NULL,'{\"old_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\"], \"new_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\"]}','2025-12-20 19:26:48'),(8,'ROLE_PRIVILEGES_UPDATED','u-superadmin',NULL,'ROLE','ROLE_CREATOR',NULL,NULL,'{\"old_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\"], \"new_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\"]}','2025-12-20 19:26:48'),(9,'ROLE_PRIVILEGES_UPDATED','u-superadmin',NULL,'ROLE','ROLE_CREATOR',NULL,NULL,'{\"old_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\"], \"new_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\"]}','2025-12-20 19:26:48'),(10,'ROLE_PRIVILEGES_UPDATED','u-superadmin',NULL,'ROLE','ROLE_CREATOR',NULL,NULL,'{\"old_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\"], \"new_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\"]}','2025-12-20 19:26:48'),(11,'ROLE_PRIVILEGES_UPDATED','u-superadmin',NULL,'ROLE','ROLE_CREATOR',NULL,NULL,'{\"old_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\"], \"new_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\"]}','2025-12-20 19:26:50'),(12,'ROLE_PRIVILEGES_UPDATED','u-superadmin',NULL,'ROLE','ROLE_CREATOR',NULL,NULL,'{\"old_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\"], \"new_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\", \"CREATE_CREATE\"]}','2025-12-20 19:27:49'),(13,'ROLE_PRIVILEGES_UPDATED','u-superadmin',NULL,'ROLE','ROLE_CREATOR',NULL,NULL,'{\"old_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\", \"CREATE_CREATE\"], \"new_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\", \"CREATE_CREATE\"]}','2025-12-20 19:27:50'),(14,'ROLE_PRIVILEGES_UPDATED','u-superadmin',NULL,'ROLE','ROLE_CREATOR',NULL,NULL,'{\"old_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\", \"CREATE_CREATE\"], \"new_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\", \"CREATE_CREATE\"]}','2025-12-20 19:27:50'),(15,'ROLE_PRIVILEGES_UPDATED','u-superadmin',NULL,'ROLE','ROLE_CREATOR',NULL,NULL,'{\"old_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\", \"CREATE_CREATE\"], \"new_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\"]}','2025-12-20 19:36:07'),(16,'ROLE_PRIVILEGES_UPDATED','u-superadmin',NULL,'ROLE','ROLE_CREATOR',NULL,NULL,'{\"old_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\"], \"new_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\", \"AUDIT_READ\", \"CREATE_CREATE\", \"MEDIA_DELETE\", \"MEDIA_READ\", \"MEDIA_UPLOAD\"]}','2025-12-20 19:38:02'),(17,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 19:45:28'),(18,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 19:57:13'),(19,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 20:08:58'),(20,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 19}','2025-12-20 20:09:00'),(21,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 19}','2025-12-20 20:10:11'),(22,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 19}','2025-12-20 20:10:16'),(23,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 19}','2025-12-20 20:10:40'),(24,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 19}','2025-12-20 20:11:53'),(25,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 20:37:51'),(26,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 49}','2025-12-20 20:37:56'),(27,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 20:57:46'),(28,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 20:58:24'),(29,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 49}','2025-12-20 21:23:18'),(30,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 49}','2025-12-20 21:30:47'),(31,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 21:39:54'),(32,'GIT_CONTENT_SCANNED','u-superadmin',NULL,'GIT_REPO','https://github.com/santhoshmdu/wp_rbac.git',NULL,NULL,'{\"imported_count\": 0, \"updated_count\": 0, \"error_count\": 0}','2025-12-20 21:42:25'),(33,'GIT_CONTENT_SCANNED','u-superadmin',NULL,'GIT_REPO','https://github.com/santhoshmdu/wp_rbac.git',NULL,NULL,'{\"imported_count\": 3, \"updated_count\": 0, \"error_count\": 0}','2025-12-20 21:49:44'),(34,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 49}','2025-12-20 21:54:26'),(35,'CONTENT_SUBMITTED','u-superadmin',NULL,'CONTENT','content-266148ef',NULL,NULL,'{\"previous_state\": \"DRAFT\", \"new_state\": \"REVIEW\"}','2025-12-20 21:58:59'),(36,'CONTENT_APPROVED','u-superadmin',NULL,'CONTENT','content-266148ef',NULL,NULL,'{\"commit_hash\": \"8796b97780a152f2786ba647a6aef2b1ef65aca9\"}','2025-12-20 22:01:26'),(37,'CONTENT_SUBMITTED','u-superadmin',NULL,'CONTENT','content-4041116c',NULL,NULL,'{\"previous_state\": \"DRAFT\", \"new_state\": \"REVIEW\"}','2025-12-20 22:01:28'),(38,'CONTENT_APPROVED','u-superadmin',NULL,'CONTENT','content-4041116c',NULL,NULL,'{\"commit_hash\": \"8796b97780a152f2786ba647a6aef2b1ef65aca9\"}','2025-12-20 22:03:08'),(39,'CONTENT_SUBMITTED','u-superadmin',NULL,'CONTENT','content-d5f01fb3',NULL,NULL,'{\"previous_state\": \"DRAFT\", \"new_state\": \"REVIEW\"}','2025-12-20 22:03:10'),(40,'CONTENT_APPROVED','u-superadmin',NULL,'CONTENT','content-d5f01fb3',NULL,NULL,'{\"commit_hash\": \"8796b97780a152f2786ba647a6aef2b1ef65aca9\"}','2025-12-20 22:03:11'),(41,'GIT_CONTENT_SCANNED','u-superadmin',NULL,'GIT_REPO','https://github.com/santhoshmdu/wp_rbac.git',NULL,NULL,'{\"imported_count\": 0, \"updated_count\": 2, \"error_count\": 0}','2025-12-20 22:05:18'),(42,'LOGIN_SUCCESS','u-28f3293c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:06:13'),(43,'WP_SSO_REQUESTED','u-28f3293c',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 19}','2025-12-20 22:06:20'),(44,'LOGIN_SUCCESS','u-2499edb5',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:06:52'),(45,'WP_SSO_REQUESTED','u-2499edb5',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 0}','2025-12-20 22:06:54'),(46,'WP_SSO_REQUESTED','u-2499edb5',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 0}','2025-12-20 22:07:01'),(47,'WP_SSO_REQUESTED','u-2499edb5',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 3}','2025-12-20 22:09:30'),(48,'LOGIN_SUCCESS','u-28f3293c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:40:12'),(49,'LOGIN_SUCCESS','u-31c8469c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:40:14'),(50,'LOGIN_SUCCESS','u-af58b600',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:40:16'),(51,'LOGIN_SUCCESS','u-28f3293c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:42:57'),(52,'LOGIN_SUCCESS','u-31c8469c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:43:00'),(53,'LOGIN_SUCCESS','u-af58b600',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:43:02'),(54,'LOGIN_SUCCESS','u-28f3293c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:43:35'),(55,'LOGIN_SUCCESS','u-31c8469c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:43:37'),(56,'LOGIN_SUCCESS','u-af58b600',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:43:39'),(57,'LOGIN_SUCCESS','u-28f3293c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:45:35'),(58,'LOGIN_SUCCESS','u-31c8469c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:45:37'),(59,'LOGIN_SUCCESS','u-af58b600',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:45:39'),(60,'LOGIN_SUCCESS','u-28f3293c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:46:14'),(61,'LOGIN_SUCCESS','u-31c8469c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:46:16'),(62,'LOGIN_SUCCESS','u-af58b600',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:46:18'),(63,'LOGIN_SUCCESS','u-28f3293c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:46:52'),(64,'LOGIN_SUCCESS','u-31c8469c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:46:54'),(65,'LOGIN_SUCCESS','u-af58b600',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:46:57'),(66,'CONTENT_CREATED','u-28f3293c',NULL,'CONTENT','content-16ec9d28',NULL,NULL,'{\"title\": \"Git First Test Post\", \"git_path\": \"content/test-post-3efdcf35.md\", \"repo\": \"file:///C:/Users/Sandy/AppData/Local/Temp/rbac_editor_origins/editor_repo_u-28f3293c.git\", \"commit\": \"d9ba8386b22fdeee353d52a8cc2fd27fe98346c4\"}','2025-12-20 22:46:59'),(67,'CONTENT_SUBMITTED','u-28f3293c',NULL,'CONTENT','content-16ec9d28',NULL,NULL,'{\"previous_state\": \"DRAFT\", \"new_state\": \"REVIEW\"}','2025-12-20 22:47:04'),(68,'CONTENT_APPROVED','u-31c8469c',NULL,'CONTENT','content-16ec9d28',NULL,NULL,'{\"commit_hash\": \"d9ba8386b22fdeee353d52a8cc2fd27fe98346c4\"}','2025-12-20 22:47:06'),(69,'CONTENT_READY_FOR_DEPLOY','u-31c8469c',NULL,'CONTENT','content-16ec9d28',NULL,NULL,'{\"commit_hash\": \"d9ba8386b22fdeee353d52a8cc2fd27fe98346c4\"}','2025-12-20 22:47:08'),(70,'LOGIN_SUCCESS','u-28f3293c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:47:46'),(71,'LOGIN_SUCCESS','u-31c8469c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:47:48'),(72,'LOGIN_SUCCESS','u-af58b600',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:47:50'),(73,'CONTENT_CREATED','u-28f3293c',NULL,'CONTENT','content-c1633955',NULL,NULL,'{\"title\": \"Git First Test Post\", \"git_path\": \"content/test-post-5af84b9d.md\", \"repo\": \"file:///C:/Users/Sandy/AppData/Local/Temp/rbac_editor_origins/editor_repo_u-28f3293c.git\", \"commit\": \"7d9e0dd85c27de9f906f6977014e34ad2c8b81bf\"}','2025-12-20 22:47:53'),(74,'CONTENT_SUBMITTED','u-28f3293c',NULL,'CONTENT','content-c1633955',NULL,NULL,'{\"previous_state\": \"DRAFT\", \"new_state\": \"REVIEW\"}','2025-12-20 22:47:57'),(75,'CONTENT_APPROVED','u-31c8469c',NULL,'CONTENT','content-c1633955',NULL,NULL,'{\"commit_hash\": \"7d9e0dd85c27de9f906f6977014e34ad2c8b81bf\"}','2025-12-20 22:47:59'),(76,'CONTENT_READY_FOR_DEPLOY','u-31c8469c',NULL,'CONTENT','content-c1633955',NULL,NULL,'{\"commit_hash\": \"7d9e0dd85c27de9f906f6977014e34ad2c8b81bf\"}','2025-12-20 22:48:01'),(77,'LOGIN_SUCCESS','u-28f3293c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:49:35'),(78,'LOGIN_SUCCESS','u-31c8469c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:49:37'),(79,'LOGIN_SUCCESS','u-af58b600',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:49:39'),(80,'CONTENT_CREATED','u-28f3293c',NULL,'CONTENT','content-de5157f1',NULL,NULL,'{\"title\": \"Git First Test Post\", \"git_path\": \"content/test-post-507ce919.md\", \"repo\": \"file:///C:/Users/Sandy/AppData/Local/Temp/rbac_editor_origins/editor_repo_u-28f3293c.git\", \"commit\": \"a90c2ef6f290ae113ce068dcdbea0e7a87d86149\"}','2025-12-20 22:49:42'),(81,'CONTENT_SUBMITTED','u-28f3293c',NULL,'CONTENT','content-de5157f1',NULL,NULL,'{\"previous_state\": \"DRAFT\", \"new_state\": \"REVIEW\"}','2025-12-20 22:49:46'),(82,'CONTENT_APPROVED','u-31c8469c',NULL,'CONTENT','content-de5157f1',NULL,NULL,'{\"commit_hash\": \"a90c2ef6f290ae113ce068dcdbea0e7a87d86149\"}','2025-12-20 22:49:48'),(83,'CONTENT_READY_FOR_DEPLOY','u-31c8469c',NULL,'CONTENT','content-de5157f1',NULL,NULL,'{\"commit_hash\": \"a90c2ef6f290ae113ce068dcdbea0e7a87d86149\"}','2025-12-20 22:49:50'),(84,'LOGIN_SUCCESS','u-28f3293c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:50:25'),(85,'LOGIN_SUCCESS','u-31c8469c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:50:27'),(86,'LOGIN_SUCCESS','u-af58b600',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:50:29'),(87,'CONTENT_CREATED','u-28f3293c',NULL,'CONTENT','content-688a63d9',NULL,NULL,'{\"title\": \"Git First Test Post\", \"git_path\": \"content/test-post-cd00803e.md\", \"repo\": \"file:///C:/Users/Sandy/AppData/Local/Temp/rbac_editor_origins/editor_repo_u-28f3293c.git\", \"commit\": \"f38ef728616268fc01ebf3f91727d8c328f0fa62\"}','2025-12-20 22:50:32'),(88,'CONTENT_SUBMITTED','u-28f3293c',NULL,'CONTENT','content-688a63d9',NULL,NULL,'{\"previous_state\": \"DRAFT\", \"new_state\": \"REVIEW\"}','2025-12-20 22:50:36'),(89,'CONTENT_APPROVED','u-31c8469c',NULL,'CONTENT','content-688a63d9',NULL,NULL,'{\"commit_hash\": \"f38ef728616268fc01ebf3f91727d8c328f0fa62\"}','2025-12-20 22:50:38'),(90,'CONTENT_READY_FOR_DEPLOY','u-31c8469c',NULL,'CONTENT','content-688a63d9',NULL,NULL,'{\"commit_hash\": \"f38ef728616268fc01ebf3f91727d8c328f0fa62\"}','2025-12-20 22:50:40'),(91,'LOGIN_SUCCESS','u-28f3293c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:51:49'),(92,'LOGIN_SUCCESS','u-31c8469c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:51:51'),(93,'LOGIN_SUCCESS','u-af58b600',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:51:53'),(94,'CONTENT_CREATED','u-28f3293c',NULL,'CONTENT','content-b35af3c4',NULL,NULL,'{\"title\": \"Git First Test Post\", \"git_path\": \"content/test-post-48f7a4ed.md\", \"repo\": \"file:///C:/Users/Sandy/AppData/Local/Temp/rbac_editor_origins/editor_repo_u-28f3293c.git\", \"commit\": \"2f8daa0358e582e327b6874c7f002b0b692ac150\"}','2025-12-20 22:51:56'),(95,'CONTENT_SUBMITTED','u-28f3293c',NULL,'CONTENT','content-b35af3c4',NULL,NULL,'{\"previous_state\": \"DRAFT\", \"new_state\": \"REVIEW\"}','2025-12-20 22:52:00'),(96,'CONTENT_APPROVED','u-31c8469c',NULL,'CONTENT','content-b35af3c4',NULL,NULL,'{\"commit_hash\": \"2f8daa0358e582e327b6874c7f002b0b692ac150\"}','2025-12-20 22:52:02'),(97,'CONTENT_READY_FOR_DEPLOY','u-31c8469c',NULL,'CONTENT','content-b35af3c4',NULL,NULL,'{\"commit_hash\": \"2f8daa0358e582e327b6874c7f002b0b692ac150\"}','2025-12-20 22:52:04'),(98,'LOGIN_SUCCESS','u-28f3293c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:53:16'),(99,'LOGIN_SUCCESS','u-31c8469c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:53:18'),(100,'LOGIN_SUCCESS','u-af58b600',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:53:21'),(101,'CONTENT_CREATED','u-28f3293c',NULL,'CONTENT','content-d849b6cd',NULL,NULL,'{\"title\": \"Git First Test Post\", \"git_path\": \"content/test-post-4f27f328.md\", \"repo\": \"file:///C:/Users/Sandy/AppData/Local/Temp/rbac_editor_origins/editor_repo_u-28f3293c.git\", \"commit\": \"045c1cb496e3ee478f2801a57ff7a5d27fb65474\"}','2025-12-20 22:53:23'),(102,'CONTENT_SUBMITTED','u-28f3293c',NULL,'CONTENT','content-d849b6cd',NULL,NULL,'{\"previous_state\": \"DRAFT\", \"new_state\": \"REVIEW\"}','2025-12-20 22:53:28'),(103,'CONTENT_APPROVED','u-31c8469c',NULL,'CONTENT','content-d849b6cd',NULL,NULL,'{\"commit_hash\": \"045c1cb496e3ee478f2801a57ff7a5d27fb65474\"}','2025-12-20 22:53:30'),(104,'CONTENT_READY_FOR_DEPLOY','u-31c8469c',NULL,'CONTENT','content-d849b6cd',NULL,NULL,'{\"commit_hash\": \"045c1cb496e3ee478f2801a57ff7a5d27fb65474\"}','2025-12-20 22:53:32'),(105,'LOGIN_SUCCESS','u-28f3293c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:57:12'),(106,'LOGIN_SUCCESS','u-31c8469c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:57:14'),(107,'LOGIN_SUCCESS','u-af58b600',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 22:57:16'),(108,'CONTENT_CREATED','u-28f3293c',NULL,'CONTENT','content-be5d2507',NULL,NULL,'{\"title\": \"Git First Test Post\", \"git_path\": \"content/test-post-24c98847.md\", \"repo\": \"file:///C:/Users/Sandy/AppData/Local/Temp/rbac_editor_origins/editor_repo_u-28f3293c.git\", \"commit\": \"a7e86ea0f3911ee872f43d7a3583fca30e4ee609\"}','2025-12-20 22:57:19'),(109,'CONTENT_SUBMITTED','u-28f3293c',NULL,'CONTENT','content-be5d2507',NULL,NULL,'{\"previous_state\": \"DRAFT\", \"new_state\": \"REVIEW\"}','2025-12-20 22:57:23'),(110,'CONTENT_APPROVED','u-31c8469c',NULL,'CONTENT','content-be5d2507',NULL,NULL,'{\"commit_hash\": \"a7e86ea0f3911ee872f43d7a3583fca30e4ee609\"}','2025-12-20 22:57:25'),(111,'CONTENT_READY_FOR_DEPLOY','u-31c8469c',NULL,'CONTENT','content-be5d2507',NULL,NULL,'{\"commit_hash\": \"a7e86ea0f3911ee872f43d7a3583fca30e4ee609\"}','2025-12-20 22:57:27'),(112,'LOGIN_SUCCESS','u-28f3293c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 23:01:11'),(113,'LOGIN_SUCCESS','u-31c8469c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 23:01:13'),(114,'LOGIN_SUCCESS','u-af58b600',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 23:01:15'),(115,'CONTENT_CREATED','u-28f3293c',NULL,'CONTENT','content-b6455c3c',NULL,NULL,'{\"title\": \"Feature Test\", \"git_path\": \"content/test-feat-071595.md\", \"repo\": \"file:///C:/Users/Sandy/AppData/Local/Temp/rbac_editor_origins/editor_repo_u-28f3293c.git\", \"commit\": \"36c6810e37dcd52701c25f79b96d7092fbd5a00f\"}','2025-12-20 23:01:18'),(116,'CONTENT_SUBMITTED','u-28f3293c',NULL,'CONTENT','content-b6455c3c',NULL,NULL,'{\"previous_state\": \"DRAFT\", \"new_state\": \"REVIEW\"}','2025-12-20 23:01:20'),(117,'CONTENT_REJECTED','u-31c8469c',NULL,'CONTENT','content-b6455c3c',NULL,NULL,'{\"reason\": \"Fix typos\", \"new_state\": \"DRAFT\"}','2025-12-20 23:01:24'),(118,'CONTENT_SUBMITTED','u-28f3293c',NULL,'CONTENT','content-b6455c3c',NULL,NULL,'{\"previous_state\": \"DRAFT\", \"new_state\": \"REVIEW\"}','2025-12-20 23:01:28'),(119,'CONTENT_APPROVED','u-31c8469c',NULL,'CONTENT','content-b6455c3c',NULL,NULL,'{\"commit_hash\": \"36c6810e37dcd52701c25f79b96d7092fbd5a00f\"}','2025-12-20 23:01:32'),(120,'CONTENT_STATE_REVERTED','u-31c8469c',NULL,'CONTENT','content-b6455c3c',NULL,NULL,'{\"old_state\": \"APPROVED\", \"new_state\": \"REVIEW\"}','2025-12-20 23:01:37'),(121,'CONTENT_APPROVED','u-31c8469c',NULL,'CONTENT','content-b6455c3c',NULL,NULL,'{\"commit_hash\": \"36c6810e37dcd52701c25f79b96d7092fbd5a00f\"}','2025-12-20 23:01:41'),(122,'CONTENT_READY_FOR_DEPLOY','u-31c8469c',NULL,'CONTENT','content-b6455c3c',NULL,NULL,'{\"commit_hash\": \"36c6810e37dcd52701c25f79b96d7092fbd5a00f\"}','2025-12-20 23:01:43'),(123,'CONTENT_STATE_REVERTED','u-31c8469c',NULL,'CONTENT','content-b6455c3c',NULL,NULL,'{\"old_state\": \"READY_FOR_DEPLOY\", \"new_state\": \"APPROVED\"}','2025-12-20 23:01:49'),(124,'CONTENT_STATE_REVERTED','u-31c8469c',NULL,'CONTENT','content-b6455c3c',NULL,NULL,'{\"old_state\": \"APPROVED\", \"new_state\": \"REVIEW\"}','2025-12-20 23:01:51'),(125,'CONTENT_REJECTED','u-31c8469c',NULL,'CONTENT','content-b6455c3c',NULL,NULL,'{\"reason\": \"Need changes\", \"new_state\": \"DRAFT\"}','2025-12-20 23:01:53'),(126,'CONTENT_SUBMITTED','u-28f3293c',NULL,'CONTENT','content-b6455c3c',NULL,NULL,'{\"previous_state\": \"DRAFT\", \"new_state\": \"REVIEW\"}','2025-12-20 23:01:57'),(127,'CONTENT_APPROVED','u-31c8469c',NULL,'CONTENT','content-b6455c3c',NULL,NULL,'{\"commit_hash\": \"36c6810e37dcd52701c25f79b96d7092fbd5a00f\"}','2025-12-20 23:01:59'),(128,'CONTENT_READY_FOR_DEPLOY','u-31c8469c',NULL,'CONTENT','content-b6455c3c',NULL,NULL,'{\"commit_hash\": \"36c6810e37dcd52701c25f79b96d7092fbd5a00f\"}','2025-12-20 23:02:01'),(129,'CONTENT_ROLLBACK','u-af58b600',NULL,'CONTENT','content-b6455c3c',NULL,NULL,'{\"target_commit\": \"36c6810e37dcd52701c25f79b96d7092fbd5a00f\", \"new_commit\": \"36c6810e37dcd52701c25f79b96d7092fbd5a00f\"}','2025-12-20 23:02:11'),(130,'LOGIN_SUCCESS','u-28f3293c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 23:03:42'),(131,'LOGIN_SUCCESS','u-31c8469c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 23:03:44'),(132,'LOGIN_SUCCESS','u-af58b600',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 23:03:46'),(133,'CONTENT_CREATED','u-28f3293c',NULL,'CONTENT','content-ce25fe42',NULL,NULL,'{\"title\": \"Feature Test\", \"git_path\": \"content/test-feat-5d64da.md\", \"repo\": \"file:///C:/Users/Sandy/AppData/Local/Temp/rbac_editor_origins/editor_repo_u-28f3293c.git\", \"commit\": \"8fc6fc08cbd031892bb86b690b4edd0e51c2b938\"}','2025-12-20 23:03:49'),(134,'CONTENT_SUBMITTED','u-28f3293c',NULL,'CONTENT','content-ce25fe42',NULL,NULL,'{\"previous_state\": \"DRAFT\", \"new_state\": \"REVIEW\"}','2025-12-20 23:03:51'),(135,'CONTENT_REJECTED','u-31c8469c',NULL,'CONTENT','content-ce25fe42',NULL,NULL,'{\"reason\": \"Fix typos\", \"new_state\": \"DRAFT\"}','2025-12-20 23:03:55'),(136,'CONTENT_SUBMITTED','u-28f3293c',NULL,'CONTENT','content-ce25fe42',NULL,NULL,'{\"previous_state\": \"DRAFT\", \"new_state\": \"REVIEW\"}','2025-12-20 23:03:59'),(137,'CONTENT_APPROVED','u-31c8469c',NULL,'CONTENT','content-ce25fe42',NULL,NULL,'{\"commit_hash\": \"8fc6fc08cbd031892bb86b690b4edd0e51c2b938\"}','2025-12-20 23:04:03'),(138,'CONTENT_STATE_REVERTED','u-31c8469c',NULL,'CONTENT','content-ce25fe42',NULL,NULL,'{\"old_state\": \"APPROVED\", \"new_state\": \"REVIEW\"}','2025-12-20 23:04:07'),(139,'CONTENT_APPROVED','u-31c8469c',NULL,'CONTENT','content-ce25fe42',NULL,NULL,'{\"commit_hash\": \"8fc6fc08cbd031892bb86b690b4edd0e51c2b938\"}','2025-12-20 23:04:12'),(140,'CONTENT_READY_FOR_DEPLOY','u-31c8469c',NULL,'CONTENT','content-ce25fe42',NULL,NULL,'{\"commit_hash\": \"8fc6fc08cbd031892bb86b690b4edd0e51c2b938\"}','2025-12-20 23:04:14'),(141,'CONTENT_STATE_REVERTED','u-31c8469c',NULL,'CONTENT','content-ce25fe42',NULL,NULL,'{\"old_state\": \"READY_FOR_DEPLOY\", \"new_state\": \"APPROVED\"}','2025-12-20 23:04:20'),(142,'CONTENT_STATE_REVERTED','u-31c8469c',NULL,'CONTENT','content-ce25fe42',NULL,NULL,'{\"old_state\": \"APPROVED\", \"new_state\": \"REVIEW\"}','2025-12-20 23:04:22'),(143,'CONTENT_REJECTED','u-31c8469c',NULL,'CONTENT','content-ce25fe42',NULL,NULL,'{\"reason\": \"Need changes\", \"new_state\": \"DRAFT\"}','2025-12-20 23:04:24'),(144,'CONTENT_UPDATED','u-28f3293c',NULL,'CONTENT','content-ce25fe42',NULL,NULL,'{\"commit\": \"7dbfa448019fbcc87684ee7115843453cee8511d\", \"change_type\": \"major\"}','2025-12-20 23:04:27'),(145,'CONTENT_SUBMITTED','u-28f3293c',NULL,'CONTENT','content-ce25fe42',NULL,NULL,'{\"previous_state\": \"DRAFT\", \"new_state\": \"REVIEW\"}','2025-12-20 23:04:29'),(146,'CONTENT_APPROVED','u-31c8469c',NULL,'CONTENT','content-ce25fe42',NULL,NULL,'{\"commit_hash\": \"7dbfa448019fbcc87684ee7115843453cee8511d\"}','2025-12-20 23:04:31'),(147,'CONTENT_READY_FOR_DEPLOY','u-31c8469c',NULL,'CONTENT','content-ce25fe42',NULL,NULL,'{\"commit_hash\": \"7dbfa448019fbcc87684ee7115843453cee8511d\"}','2025-12-20 23:04:33'),(148,'CONTENT_ROLLBACK','u-af58b600',NULL,'CONTENT','content-ce25fe42',NULL,NULL,'{\"target_commit\": \"8fc6fc08cbd031892bb86b690b4edd0e51c2b938\", \"new_commit\": \"7dbfa448019fbcc87684ee7115843453cee8511d\"}','2025-12-20 23:04:42'),(149,'LOGIN_SUCCESS','u-af58b600',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 23:06:32'),(150,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 23:07:46'),(151,'LOGIN_SUCCESS','u-af58b600',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 23:08:14'),(152,'CONTENT_READY_FOR_DEPLOY','u-superadmin',NULL,'CONTENT','content-266148ef',NULL,NULL,'{\"commit_hash\": \"7d5d18f955f99a4aa6b40fd384bd62a3fe7cd764\"}','2025-12-20 23:08:39'),(153,'CONTENT_READY_FOR_DEPLOY','u-superadmin',NULL,'CONTENT','content-d5f01fb3',NULL,NULL,'{\"commit_hash\": \"7d5d18f955f99a4aa6b40fd384bd62a3fe7cd764\"}','2025-12-20 23:08:48'),(154,'CONTENT_READY_FOR_DEPLOY','u-superadmin',NULL,'CONTENT','content-4041116c',NULL,NULL,'{\"commit_hash\": \"8796b97780a152f2786ba647a6aef2b1ef65aca9\"}','2025-12-20 23:08:50'),(155,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 53}','2025-12-20 23:08:55'),(156,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 23:09:27'),(157,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 53}','2025-12-20 23:09:31'),(158,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 53}','2025-12-20 23:09:40'),(159,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 23:10:03'),(160,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 53}','2025-12-20 23:10:06'),(161,'LOGIN_SUCCESS','u-af58b600',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 23:11:02'),(162,'PRODUCTION_DEPLOYMENT','u-af58b600',NULL,'CONTENT','content-4041116c',NULL,NULL,'{\"commit_hash\": \"8796b97780a152f2786ba647a6aef2b1ef65aca9\", \"wp_post_id\": 16, \"action\": \"DEPLOY\"}','2025-12-20 23:11:08'),(163,'LOGIN_SUCCESS','u-28f3293c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 23:11:21'),(164,'LOGIN_SUCCESS','u-31c8469c',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 23:11:23'),(165,'LOGIN_SUCCESS','u-af58b600',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 23:11:25'),(166,'CONTENT_CREATED','u-28f3293c',NULL,'CONTENT','content-9037ee8b',NULL,NULL,'{\"title\": \"Feature Test\", \"git_path\": \"content/test-feat-c303b9.md\", \"repo\": \"file:///C:/Users/Sandy/AppData/Local/Temp/rbac_editor_origins/editor_repo_u-28f3293c.git\", \"commit\": \"65eb9fe4ef2c2aa73572e4fe68d950af24ae9275\"}','2025-12-20 23:11:28'),(167,'CONTENT_SUBMITTED','u-28f3293c',NULL,'CONTENT','content-9037ee8b',NULL,NULL,'{\"previous_state\": \"DRAFT\", \"new_state\": \"REVIEW\"}','2025-12-20 23:11:30'),(168,'CONTENT_REJECTED','u-31c8469c',NULL,'CONTENT','content-9037ee8b',NULL,NULL,'{\"reason\": \"Fix typos\", \"new_state\": \"DRAFT\"}','2025-12-20 23:11:35'),(169,'CONTENT_SUBMITTED','u-28f3293c',NULL,'CONTENT','content-9037ee8b',NULL,NULL,'{\"previous_state\": \"DRAFT\", \"new_state\": \"REVIEW\"}','2025-12-20 23:11:39'),(170,'CONTENT_APPROVED','u-31c8469c',NULL,'CONTENT','content-9037ee8b',NULL,NULL,'{\"commit_hash\": \"65eb9fe4ef2c2aa73572e4fe68d950af24ae9275\"}','2025-12-20 23:11:43'),(171,'CONTENT_STATE_REVERTED','u-31c8469c',NULL,'CONTENT','content-9037ee8b',NULL,NULL,'{\"old_state\": \"APPROVED\", \"new_state\": \"REVIEW\"}','2025-12-20 23:11:47'),(172,'CONTENT_APPROVED','u-31c8469c',NULL,'CONTENT','content-9037ee8b',NULL,NULL,'{\"commit_hash\": \"65eb9fe4ef2c2aa73572e4fe68d950af24ae9275\"}','2025-12-20 23:11:51'),(173,'CONTENT_READY_FOR_DEPLOY','u-31c8469c',NULL,'CONTENT','content-9037ee8b',NULL,NULL,'{\"commit_hash\": \"65eb9fe4ef2c2aa73572e4fe68d950af24ae9275\"}','2025-12-20 23:11:53'),(174,'CONTENT_STATE_REVERTED','u-31c8469c',NULL,'CONTENT','content-9037ee8b',NULL,NULL,'{\"old_state\": \"READY_FOR_DEPLOY\", \"new_state\": \"APPROVED\"}','2025-12-20 23:11:59'),(175,'CONTENT_STATE_REVERTED','u-31c8469c',NULL,'CONTENT','content-9037ee8b',NULL,NULL,'{\"old_state\": \"APPROVED\", \"new_state\": \"REVIEW\"}','2025-12-20 23:12:01'),(176,'CONTENT_REJECTED','u-31c8469c',NULL,'CONTENT','content-9037ee8b',NULL,NULL,'{\"reason\": \"Need changes\", \"new_state\": \"DRAFT\"}','2025-12-20 23:12:04'),(177,'CONTENT_UPDATED','u-28f3293c',NULL,'CONTENT','content-9037ee8b',NULL,NULL,'{\"commit\": \"e78d3f711cb6242411c468d5c460807458b95954\", \"change_type\": \"major\"}','2025-12-20 23:12:06'),(178,'CONTENT_SUBMITTED','u-28f3293c',NULL,'CONTENT','content-9037ee8b',NULL,NULL,'{\"previous_state\": \"DRAFT\", \"new_state\": \"REVIEW\"}','2025-12-20 23:12:09'),(179,'CONTENT_APPROVED','u-31c8469c',NULL,'CONTENT','content-9037ee8b',NULL,NULL,'{\"commit_hash\": \"e78d3f711cb6242411c468d5c460807458b95954\"}','2025-12-20 23:12:11'),(180,'CONTENT_READY_FOR_DEPLOY','u-31c8469c',NULL,'CONTENT','content-9037ee8b',NULL,NULL,'{\"commit_hash\": \"e78d3f711cb6242411c468d5c460807458b95954\"}','2025-12-20 23:12:13'),(181,'PRODUCTION_DEPLOYMENT','u-af58b600',NULL,'CONTENT','content-9037ee8b',NULL,NULL,'{\"commit_hash\": \"e78d3f711cb6242411c468d5c460807458b95954\", \"wp_post_id\": 17, \"action\": \"DEPLOY\"}','2025-12-20 23:12:19'),(182,'CONTENT_ROLLBACK','u-af58b600',NULL,'CONTENT','content-9037ee8b',NULL,NULL,'{\"target_commit\": \"65eb9fe4ef2c2aa73572e4fe68d950af24ae9275\", \"new_commit\": \"e78d3f711cb6242411c468d5c460807458b95954\"}','2025-12-20 23:12:23'),(183,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 23:21:54'),(184,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 59}','2025-12-20 23:21:59'),(185,'LOGIN_SUCCESS','user-contributor',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 23:22:45'),(186,'WP_SSO_REQUESTED','user-contributor',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 10}','2025-12-20 23:22:48'),(187,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-20 23:23:04'),(188,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 59}','2025-12-20 23:23:06'),(189,'ROLE_PRIVILEGES_UPDATED','u-superadmin',NULL,'ROLE','ROLE_CREATOR',NULL,NULL,'{\"old_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\", \"MEDIA_UPLOAD\", \"MEDIA_DELETE\", \"MEDIA_READ\", \"CREATE_CREATE\", \"AUDIT_READ\"], \"new_privileges\": [\"ROLE_CREATE\", \"POST_CREATE\", \"USER_CREATE\", \"MEDIA_UPLOAD\", \"MEDIA_DELETE\", \"MEDIA_READ\", \"CREATE_CREATE\"]}','2025-12-20 23:42:56'),(190,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 59}','2025-12-20 23:44:56'),(191,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 59}','2025-12-20 23:52:45'),(192,'REPO_ADDED','u-superadmin',NULL,'GIT_REPO','https://github.com/santhoshmdu/wp_rbac.git',NULL,NULL,'{\"name\": \"Main\", \"is_master\": true}','2025-12-21 00:00:18'),(193,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-21 00:27:52'),(194,'PRODUCTION_DEPLOYMENT','u-superadmin',NULL,'CONTENT','content-266148ef',NULL,NULL,'{\"commit_hash\": \"7d5d18f955f99a4aa6b40fd384bd62a3fe7cd764\", \"wp_post_id\": 29, \"action\": \"DEPLOY\"}','2025-12-21 00:54:22'),(195,'PRODUCTION_DEPLOYMENT','u-superadmin',NULL,'CONTENT','content-4041116c',NULL,NULL,'{\"commit_hash\": \"7d5d18f955f99a4aa6b40fd384bd62a3fe7cd764\", \"wp_post_id\": 16, \"action\": \"DEPLOY\"}','2025-12-21 00:55:06'),(196,'PRODUCTION_DEPLOYMENT','u-superadmin',NULL,'CONTENT','content-9037ee8b',NULL,NULL,'{\"commit_hash\": \"e78d3f711cb6242411c468d5c460807458b95954\", \"wp_post_id\": 17, \"action\": \"DEPLOY\"}','2025-12-21 00:55:11'),(197,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-21 10:48:33'),(198,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-21 10:48:54'),(199,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-21 10:48:56'),(200,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-21 10:50:22'),(201,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-21 10:52:28'),(202,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-21 10:52:34'),(203,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-21 10:54:27'),(204,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-21 10:54:38'),(205,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-21 10:54:39'),(206,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-21 10:54:47'),(207,'LOGIN_SUCCESS','u-editor-seed',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-21 10:58:43'),(208,'LOGIN_SUCCESS','u-superadmin',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-21 10:58:48'),(209,'LOGIN_SUCCESS','u-editor-seed',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-21 10:59:42'),(210,'LOGIN_SUCCESS','u-editor-seed',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-21 11:02:43'),(211,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 59}','2025-12-21 11:03:55'),(212,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 59}','2025-12-21 11:04:26'),(213,'WP_SSO_REQUESTED','u-superadmin',NULL,'WORDPRESS',NULL,NULL,NULL,'{\"privileges_count\": 59}','2025-12-21 11:18:02'),(214,'LOGIN_SUCCESS','u-editor-seed',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-21 11:21:56'),(215,'LOGIN_SUCCESS','u-editor-seed',NULL,NULL,NULL,'127.0.0.1',NULL,'null','2025-12-21 11:22:50');
/*!40000 ALTER TABLE `audit_logs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `content_approvals`
--

DROP TABLE IF EXISTS `content_approvals`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `content_approvals` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `content_id` varchar(50) NOT NULL,
  `approver_user_id` varchar(50) NOT NULL,
  `action` enum('APPROVED','REJECTED','CHANGES_REQUESTED') NOT NULL,
  `comment` text DEFAULT NULL,
  `created_at` datetime DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `approver_user_id` (`approver_user_id`),
  KEY `ix_content_approvals_content_id` (`content_id`),
  CONSTRAINT `content_approvals_ibfk_1` FOREIGN KEY (`content_id`) REFERENCES `content_items` (`id`),
  CONSTRAINT `content_approvals_ibfk_2` FOREIGN KEY (`approver_user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `content_approvals`
--

LOCK TABLES `content_approvals` WRITE;
/*!40000 ALTER TABLE `content_approvals` DISABLE KEYS */;
/*!40000 ALTER TABLE `content_approvals` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `content_items`
--

DROP TABLE IF EXISTS `content_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `content_items` (
  `id` varchar(50) NOT NULL,
  `title` varchar(255) NOT NULL,
  `slug` varchar(255) NOT NULL,
  `body` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`body`)),
  `frontmatter` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`frontmatter`)),
  `current_state` enum('DRAFT','REVIEW','APPROVED','ARCHIVED') DEFAULT NULL,
  `author_user_id` varchar(50) DEFAULT NULL,
  `created_at` datetime DEFAULT current_timestamp(),
  `updated_at` datetime DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_content_items_slug` (`slug`),
  KEY `author_user_id` (`author_user_id`),
  KEY `ix_content_items_current_state` (`current_state`),
  CONSTRAINT `content_items_ibfk_1` FOREIGN KEY (`author_user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `content_items`
--

LOCK TABLES `content_items` WRITE;
/*!40000 ALTER TABLE `content_items` DISABLE KEYS */;
/*!40000 ALTER TABLE `content_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `content_syncs`
--

DROP TABLE IF EXISTS `content_syncs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `content_syncs` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `content_id` varchar(50) NOT NULL,
  `commit_hash` varchar(40) NOT NULL,
  `branch` varchar(100) DEFAULT NULL,
  `sync_status` enum('PENDING','IN_PROGRESS','SUCCESS','FAILED') NOT NULL,
  `wp_post_id` int(11) DEFAULT NULL,
  `error_message` text DEFAULT NULL,
  `triggered_by_user_id` varchar(50) DEFAULT NULL,
  `trigger_source` varchar(50) DEFAULT NULL,
  `synced_at` datetime DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `triggered_by_user_id` (`triggered_by_user_id`),
  KEY `ix_content_syncs_content_id` (`content_id`),
  CONSTRAINT `content_syncs_ibfk_1` FOREIGN KEY (`content_id`) REFERENCES `content_items` (`id`),
  CONSTRAINT `content_syncs_ibfk_2` FOREIGN KEY (`triggered_by_user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `content_syncs`
--

LOCK TABLES `content_syncs` WRITE;
/*!40000 ALTER TABLE `content_syncs` DISABLE KEYS */;
INSERT INTO `content_syncs` VALUES (1,'content-4041116c','8796b97780a152f2786ba647a6aef2b1ef65aca9','main','SUCCESS',16,NULL,'u-af58b600','super_admin_dashboard','2025-12-20 23:11:08'),(2,'content-9037ee8b','e78d3f711cb6242411c468d5c460807458b95954','main','SUCCESS',17,NULL,'u-af58b600','super_admin_dashboard','2025-12-20 23:12:19'),(3,'content-266148ef','7d5d18f955f99a4aa6b40fd384bd62a3fe7cd764','main','SUCCESS',29,NULL,'u-superadmin','super_admin_dashboard','2025-12-21 00:54:22'),(4,'content-4041116c','7d5d18f955f99a4aa6b40fd384bd62a3fe7cd764','main','SUCCESS',16,NULL,'u-superadmin','super_admin_dashboard','2025-12-21 00:55:06'),(5,'content-9037ee8b','e78d3f711cb6242411c468d5c460807458b95954','main','SUCCESS',17,NULL,'u-superadmin','super_admin_dashboard','2025-12-21 00:55:11');
/*!40000 ALTER TABLE `content_syncs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `email_logs`
--

DROP TABLE IF EXISTS `email_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `email_logs` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `email_type` varchar(50) NOT NULL,
  `recipient_email` varchar(255) NOT NULL,
  `subject` varchar(255) DEFAULT NULL,
  `sent_at` datetime DEFAULT current_timestamp(),
  `status` varchar(20) NOT NULL,
  `error_message` varchar(1000) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_email_logs_recipient_email` (`recipient_email`),
  KEY `ix_email_logs_id` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `email_logs`
--

LOCK TABLES `email_logs` WRITE;
/*!40000 ALTER TABLE `email_logs` DISABLE KEYS */;
/*!40000 ALTER TABLE `email_logs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `failed_login_attempts`
--

DROP TABLE IF EXISTS `failed_login_attempts`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `failed_login_attempts` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `email` varchar(255) NOT NULL,
  `ip_address` varchar(50) NOT NULL,
  `attempted_at` datetime DEFAULT current_timestamp(),
  `captcha_required` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_failed_login_attempts_email` (`email`),
  KEY `ix_failed_login_attempts_id` (`id`),
  KEY `ix_failed_login_attempts_ip_address` (`ip_address`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `failed_login_attempts`
--

LOCK TABLES `failed_login_attempts` WRITE;
/*!40000 ALTER TABLE `failed_login_attempts` DISABLE KEYS */;
/*!40000 ALTER TABLE `failed_login_attempts` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `git_webhook_events`
--

DROP TABLE IF EXISTS `git_webhook_events`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `git_webhook_events` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `event_type` varchar(50) NOT NULL,
  `source` varchar(50) DEFAULT NULL,
  `payload` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`payload`)),
  `repository` varchar(255) DEFAULT NULL,
  `branch` varchar(100) DEFAULT NULL,
  `commit_hash` varchar(40) DEFAULT NULL,
  `pr_number` int(11) DEFAULT NULL,
  `processed` int(11) DEFAULT NULL,
  `process_result` text DEFAULT NULL,
  `received_at` datetime DEFAULT current_timestamp(),
  `processed_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_git_webhook_events_event_type` (`event_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `git_webhook_events`
--

LOCK TABLES `git_webhook_events` WRITE;
/*!40000 ALTER TABLE `git_webhook_events` DISABLE KEYS */;
/*!40000 ALTER TABLE `git_webhook_events` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ip_policies`
--

DROP TABLE IF EXISTS `ip_policies`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `ip_policies` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `mode` varchar(20) DEFAULT NULL,
  `cidr` varchar(50) DEFAULT NULL,
  `description` varchar(255) DEFAULT NULL,
  `is_active` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_ip_policies_id` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ip_policies`
--

LOCK TABLES `ip_policies` WRITE;
/*!40000 ALTER TABLE `ip_policies` DISABLE KEYS */;
/*!40000 ALTER TABLE `ip_policies` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `managed_repositories`
--

DROP TABLE IF EXISTS `managed_repositories`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `managed_repositories` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `repo_url` varchar(255) NOT NULL,
  `default_branch` varchar(100) DEFAULT NULL,
  `content_dir` varchar(100) DEFAULT NULL,
  `is_master` tinyint(1) DEFAULT NULL,
  `auto_import` tinyint(1) DEFAULT NULL,
  `last_scanned_at` datetime DEFAULT NULL,
  `created_at` datetime DEFAULT current_timestamp(),
  `updated_at` datetime DEFAULT NULL,
  `owner_user_id` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `repo_url` (`repo_url`),
  KEY `owner_user_id` (`owner_user_id`),
  CONSTRAINT `managed_repositories_ibfk_1` FOREIGN KEY (`owner_user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `managed_repositories`
--

LOCK TABLES `managed_repositories` WRITE;
/*!40000 ALTER TABLE `managed_repositories` DISABLE KEYS */;
INSERT INTO `managed_repositories` VALUES (1,'Main','https://github.com/santhoshmdu/wp_rbac.git','main','/',1,1,NULL,'2025-12-21 00:00:18',NULL,'u-superadmin');
/*!40000 ALTER TABLE `managed_repositories` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `password_reset_tokens`
--

DROP TABLE IF EXISTS `password_reset_tokens`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `password_reset_tokens` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `token` varchar(255) NOT NULL,
  `user_id` varchar(50) NOT NULL,
  `created_at` datetime DEFAULT current_timestamp(),
  `expires_at` datetime NOT NULL,
  `is_used` tinyint(1) DEFAULT NULL,
  `used_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_password_reset_tokens_token` (`token`),
  KEY `user_id` (`user_id`),
  KEY `ix_password_reset_tokens_id` (`id`),
  CONSTRAINT `password_reset_tokens_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `password_reset_tokens`
--

LOCK TABLES `password_reset_tokens` WRITE;
/*!40000 ALTER TABLE `password_reset_tokens` DISABLE KEYS */;
/*!40000 ALTER TABLE `password_reset_tokens` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `privileges`
--

DROP TABLE IF EXISTS `privileges`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `privileges` (
  `code` varchar(100) NOT NULL,
  `resource` varchar(50) DEFAULT NULL,
  `action` varchar(50) DEFAULT NULL,
  `description` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`code`),
  KEY `ix_privileges_code` (`code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `privileges`
--

LOCK TABLES `privileges` WRITE;
/*!40000 ALTER TABLE `privileges` DISABLE KEYS */;
INSERT INTO `privileges` VALUES ('AUDIT_READ','AUDIT','READ','View audit logs'),('COMMENT_MODERATE','COMMENT','MODERATE','Moderate comments'),('COMMENT_READ','COMMENT','READ','Read comments'),('CONTENT_APPROVE','CONTENT','APPROVE','Approve content'),('CONTENT_CREATE','CONTENT','CREATE','Create new content'),('CONTENT_DELETE','CONTENT','DELETE','Delete any content'),('CONTENT_DEPLOY','CONTENT','DEPLOY','Deploy content'),('CONTENT_EDIT','CONTENT','EDIT','Edit content (Submit)'),('CONTENT_EDIT_OWN','CONTENT','EDIT_OWN','Edit own content'),('CONTENT_PUBLISH','CONTENT','PUBLISH','Publish content'),('CONTENT_READ','CONTENT','READ','View content'),('CREATE_CREATE','CREATE','CREATE','creator privileage'),('ELEVATED_ADMIN','SYSTEM','ADMIN','Elevated admin privileges'),('MEDIA_DELETE','MEDIA','DELETE','Delete media'),('MEDIA_READ','MEDIA','READ','View media'),('MEDIA_UPLOAD','MEDIA','UPLOAD','Upload media'),('NETWORK_MANAGE','NETWORK','MANAGE','Manage network settings'),('PAGE_CREATE','PAGE','CREATE','Create pages'),('PAGE_DELETE','PAGE','DELETE','Delete pages'),('PAGE_EDIT','PAGE','EDIT','Edit pages'),('PAGE_READ','PAGE','READ','Read pages'),('PLUGIN_ACTIVATE','PLUGIN','ACTIVATE','Activate/deactivate plugins'),('PLUGIN_DELETE','PLUGIN','DELETE','Delete plugins'),('PLUGIN_EDIT','PLUGIN','EDIT','Edit plugin files'),('PLUGIN_INSTALL','PLUGIN','INSTALL','Install plugins'),('PLUGIN_READ','PLUGIN','READ','View plugins'),('POST_CREATE','POST','CREATE','Create posts'),('POST_DELETE','POST','DELETE','Delete posts'),('POST_DELETE_OTHERS','POST','DELETE_OTHERS','Delete others posts'),('POST_EDIT','POST','EDIT','Edit posts'),('POST_EDIT_OTHERS','POST','EDIT_OTHERS','Edit others posts'),('POST_PUBLISH','POST','PUBLISH','Publish posts'),('POST_READ','POST','READ','View posts'),('PROFILE_EDIT','PROFILE','EDIT','Edit own profile'),('PROFILE_MANAGE','USER','MANAGE_SELF','Manage own profile'),('PROFILE_READ','PROFILE','READ','View own profile'),('ROLE_CREATE','ROLE','CREATE','Create roles'),('ROLE_DELETE','ROLE','DELETE','Delete roles'),('ROLE_EDIT','ROLE','EDIT','Edit roles'),('ROLE_READ','ROLE','READ','View roles'),('SECURITY_EDIT','SECURITY','EDIT','Edit security settings'),('SECURITY_READ','SECURITY','READ','View security settings'),('SETTINGS_EDIT','SETTINGS','EDIT','Edit site settings'),('SETTINGS_READ','SETTINGS','READ','View site settings'),('SITE_CREATE','SITE','CREATE','Create new sites'),('SITE_DELETE','SITE','DELETE','Delete sites'),('TAXONOMY_MANAGE','TAXONOMY','MANAGE','Manage categories and tags'),('THEME_CUSTOMIZE','THEME','CUSTOMIZE','Customize theme options'),('THEME_EDIT','THEME','EDIT','Edit theme files'),('THEME_INSTALL','THEME','INSTALL','Install themes'),('THEME_READ','THEME','READ','View themes'),('THEME_SWITCH','THEME','SWITCH','Switch themes'),('TOOLS_EXPORT','TOOLS','EXPORT','Export content'),('TOOLS_IMPORT','TOOLS','IMPORT','Import content'),('USER_CREATE','USER','CREATE','Create users'),('USER_DELETE','USER','DELETE','Delete users'),('USER_EDIT','USER','EDIT','Edit users'),('USER_READ','USER','READ','View users'),('USER_ROLE_ASSIGN','USER','ROLE_ASSIGN','Assign roles to users');
/*!40000 ALTER TABLE `privileges` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `role_privileges`
--

DROP TABLE IF EXISTS `role_privileges`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `role_privileges` (
  `role_id` varchar(50) DEFAULT NULL,
  `privilege_code` varchar(100) DEFAULT NULL,
  KEY `role_id` (`role_id`),
  KEY `privilege_code` (`privilege_code`),
  CONSTRAINT `role_privileges_ibfk_1` FOREIGN KEY (`role_id`) REFERENCES `roles` (`id`),
  CONSTRAINT `role_privileges_ibfk_2` FOREIGN KEY (`privilege_code`) REFERENCES `privileges` (`code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `role_privileges`
--

LOCK TABLES `role_privileges` WRITE;
/*!40000 ALTER TABLE `role_privileges` DISABLE KEYS */;
INSERT INTO `role_privileges` VALUES ('ROLE_SUPER_ADMIN','USER_EDIT'),('ROLE_SUPER_ADMIN','MEDIA_READ'),('ROLE_SUPER_ADMIN','USER_DELETE'),('ROLE_SUPER_ADMIN','MEDIA_UPLOAD'),('ROLE_SUPER_ADMIN','ROLE_READ'),('ROLE_SUPER_ADMIN','MEDIA_DELETE'),('ROLE_SUPER_ADMIN','ROLE_CREATE'),('ROLE_SUPER_ADMIN','SECURITY_READ'),('ROLE_SUPER_ADMIN','ROLE_EDIT'),('ROLE_SUPER_ADMIN','SECURITY_EDIT'),('ROLE_SUPER_ADMIN','ROLE_DELETE'),('ROLE_SUPER_ADMIN','AUDIT_READ'),('ROLE_SUPER_ADMIN','POST_READ'),('ROLE_SUPER_ADMIN','POST_CREATE'),('ROLE_SUPER_ADMIN','POST_EDIT'),('ROLE_SUPER_ADMIN','USER_READ'),('ROLE_SUPER_ADMIN','POST_DELETE'),('ROLE_SUPER_ADMIN','USER_CREATE'),('ROLE_SUPER_ADMIN','POST_PUBLISH'),('ROLE_CREATOR','ROLE_CREATE'),('ROLE_CREATOR','POST_CREATE'),('ROLE_CREATOR','USER_CREATE'),('ROLE_CREATOR','MEDIA_UPLOAD'),('ROLE_CREATOR','MEDIA_DELETE'),('ROLE_CREATOR','MEDIA_READ'),('ROLE_CREATOR','CREATE_CREATE'),('ROLE_SUPER_ADMIN','PAGE_EDIT'),('ROLE_SUPER_ADMIN','TOOLS_EXPORT'),('ROLE_SUPER_ADMIN','POST_EDIT_OTHERS'),('ROLE_SUPER_ADMIN','SETTINGS_EDIT'),('ROLE_SUPER_ADMIN','COMMENT_MODERATE'),('ROLE_SUPER_ADMIN','PAGE_READ'),('ROLE_SUPER_ADMIN','TOOLS_IMPORT'),('ROLE_SUPER_ADMIN','COMMENT_READ'),('ROLE_SUPER_ADMIN','SETTINGS_READ'),('ROLE_SUPER_ADMIN','PLUGIN_ACTIVATE'),('ROLE_SUPER_ADMIN','CREATE_CREATE'),('ROLE_SUPER_ADMIN','SITE_CREATE'),('ROLE_SUPER_ADMIN','PLUGIN_DELETE'),('ROLE_SUPER_ADMIN','PROFILE_EDIT'),('ROLE_SUPER_ADMIN','SITE_DELETE'),('ROLE_SUPER_ADMIN','PLUGIN_EDIT'),('ROLE_SUPER_ADMIN','PROFILE_READ'),('ROLE_SUPER_ADMIN','TAXONOMY_MANAGE'),('ROLE_SUPER_ADMIN','PLUGIN_INSTALL'),('ROLE_SUPER_ADMIN','THEME_CUSTOMIZE'),('ROLE_SUPER_ADMIN','PLUGIN_READ'),('ROLE_SUPER_ADMIN','USER_ROLE_ASSIGN'),('ROLE_SUPER_ADMIN','THEME_EDIT'),('ROLE_SUPER_ADMIN','NETWORK_MANAGE'),('ROLE_SUPER_ADMIN','THEME_INSTALL'),('ROLE_SUPER_ADMIN','PAGE_CREATE'),('ROLE_SUPER_ADMIN','THEME_READ'),('ROLE_SUPER_ADMIN','POST_DELETE_OTHERS'),('ROLE_SUPER_ADMIN','PAGE_DELETE'),('ROLE_SUPER_ADMIN','THEME_SWITCH'),('ROLE_ADMINISTRATOR','SECURITY_READ'),('ROLE_ADMINISTRATOR','AUDIT_READ'),('ROLE_ADMINISTRATOR','PAGE_EDIT'),('ROLE_ADMINISTRATOR','TOOLS_EXPORT'),('ROLE_ADMINISTRATOR','POST_EDIT_OTHERS'),('ROLE_ADMINISTRATOR','SETTINGS_EDIT'),('ROLE_ADMINISTRATOR','COMMENT_MODERATE'),('ROLE_ADMINISTRATOR','TOOLS_IMPORT'),('ROLE_ADMINISTRATOR','PAGE_READ'),('ROLE_ADMINISTRATOR','POST_PUBLISH'),('ROLE_ADMINISTRATOR','COMMENT_READ'),('ROLE_ADMINISTRATOR','SETTINGS_READ'),('ROLE_ADMINISTRATOR','PLUGIN_ACTIVATE'),('ROLE_ADMINISTRATOR','USER_CREATE'),('ROLE_ADMINISTRATOR','POST_READ'),('ROLE_ADMINISTRATOR','USER_DELETE'),('ROLE_ADMINISTRATOR','PLUGIN_DELETE'),('ROLE_ADMINISTRATOR','PROFILE_EDIT'),('ROLE_ADMINISTRATOR','MEDIA_DELETE'),('ROLE_ADMINISTRATOR','USER_EDIT'),('ROLE_ADMINISTRATOR','PLUGIN_EDIT'),('ROLE_ADMINISTRATOR','PROFILE_READ'),('ROLE_ADMINISTRATOR','TAXONOMY_MANAGE'),('ROLE_ADMINISTRATOR','USER_READ'),('ROLE_ADMINISTRATOR','PLUGIN_INSTALL'),('ROLE_ADMINISTRATOR','MEDIA_READ'),('ROLE_ADMINISTRATOR','ROLE_CREATE'),('ROLE_ADMINISTRATOR','THEME_CUSTOMIZE'),('ROLE_ADMINISTRATOR','PLUGIN_READ'),('ROLE_ADMINISTRATOR','USER_ROLE_ASSIGN'),('ROLE_ADMINISTRATOR','MEDIA_UPLOAD'),('ROLE_ADMINISTRATOR','ROLE_DELETE'),('ROLE_ADMINISTRATOR','THEME_EDIT'),('ROLE_ADMINISTRATOR','POST_CREATE'),('ROLE_ADMINISTRATOR','ROLE_EDIT'),('ROLE_ADMINISTRATOR','THEME_INSTALL'),('ROLE_ADMINISTRATOR','POST_DELETE'),('ROLE_ADMINISTRATOR','PAGE_CREATE'),('ROLE_ADMINISTRATOR','ROLE_READ'),('ROLE_ADMINISTRATOR','THEME_READ'),('ROLE_ADMINISTRATOR','POST_DELETE_OTHERS'),('ROLE_ADMINISTRATOR','PAGE_DELETE'),('ROLE_ADMINISTRATOR','SECURITY_EDIT'),('ROLE_ADMINISTRATOR','THEME_SWITCH'),('ROLE_ADMINISTRATOR','POST_EDIT'),('ROLE_EDITOR','PAGE_EDIT'),('ROLE_EDITOR','POST_EDIT_OTHERS'),('ROLE_EDITOR','COMMENT_MODERATE'),('ROLE_EDITOR','PAGE_READ'),('ROLE_EDITOR','POST_PUBLISH'),('ROLE_EDITOR','COMMENT_READ'),('ROLE_EDITOR','POST_READ'),('ROLE_EDITOR','PROFILE_EDIT'),('ROLE_EDITOR','MEDIA_DELETE'),('ROLE_EDITOR','PROFILE_READ'),('ROLE_EDITOR','TAXONOMY_MANAGE'),('ROLE_EDITOR','MEDIA_READ'),('ROLE_EDITOR','MEDIA_UPLOAD'),('ROLE_EDITOR','POST_CREATE'),('ROLE_EDITOR','POST_DELETE'),('ROLE_EDITOR','PAGE_CREATE'),('ROLE_EDITOR','POST_DELETE_OTHERS'),('ROLE_EDITOR','PAGE_DELETE'),('ROLE_EDITOR','POST_EDIT'),('ROLE_AUTHOR','POST_READ'),('ROLE_AUTHOR','PROFILE_READ'),('ROLE_AUTHOR','MEDIA_READ'),('ROLE_AUTHOR','POST_DELETE'),('ROLE_AUTHOR','PROFILE_EDIT'),('ROLE_AUTHOR','MEDIA_UPLOAD'),('ROLE_AUTHOR','COMMENT_READ'),('ROLE_AUTHOR','POST_PUBLISH'),('ROLE_AUTHOR','POST_CREATE'),('ROLE_AUTHOR','POST_EDIT'),('ROLE_CONTRIBUTOR','POST_READ'),('ROLE_CONTRIBUTOR','PROFILE_READ'),('ROLE_CONTRIBUTOR','PROFILE_EDIT'),('ROLE_CONTRIBUTOR','COMMENT_READ'),('ROLE_CONTRIBUTOR','POST_CREATE'),('ROLE_CONTRIBUTOR','POST_EDIT'),('ROLE_SUBSCRIBER','POST_READ'),('ROLE_SUBSCRIBER','PROFILE_READ'),('ROLE_SUBSCRIBER','COMMENT_READ'),('ROLE_SUBSCRIBER','PROFILE_EDIT'),('ROLE_VIEWER','ROLE_READ'),('ROLE_VIEWER','USER_READ'),('ROLE_VIEWER','CONTENT_READ'),('ROLE_SUPER_ADMIN','CONTENT_APPROVE'),('ROLE_SUPER_ADMIN','CONTENT_READ'),('ROLE_SUPER_ADMIN','CONTENT_EDIT'),('ROLE_SUPER_ADMIN','CONTENT_DEPLOY'),('ROLE_ADMINISTRATOR','NETWORK_MANAGE'),('ROLE_ADMINISTRATOR','CREATE_CREATE'),('ROLE_ADMINISTRATOR','SITE_CREATE'),('ROLE_ADMINISTRATOR','CONTENT_READ'),('ROLE_ADMINISTRATOR','SITE_DELETE'),('ROLE_ADMINISTRATOR','CONTENT_APPROVE'),('ROLE_ADMINISTRATOR','CONTENT_DEPLOY'),('ROLE_ADMINISTRATOR','CONTENT_EDIT'),('ROLE_EDITOR','CONTENT_READ'),('ROLE_EDITOR','USER_READ'),('ROLE_EDITOR','CONTENT_EDIT'),('ROLE_SUBSCRIBER','PROFILE_MANAGE'),('ROLE_VIEWER','PROFILE_MANAGE'),('ROLE_CONTRIBUTOR','PROFILE_MANAGE'),('ROLE_AUTHOR','PROFILE_MANAGE'),('ROLE_EDITOR','PROFILE_MANAGE'),('ROLE_SUPER_ADMIN','PROFILE_MANAGE'),('ROLE_ADMINISTRATOR','PROFILE_MANAGE'),('ROLE_CONTRIBUTOR','CONTENT_CREATE'),('ROLE_AUTHOR','CONTENT_CREATE'),('ROLE_EDITOR','CONTENT_CREATE'),('ROLE_SUPER_ADMIN','CONTENT_CREATE'),('ROLE_ADMINISTRATOR','CONTENT_CREATE'),('ROLE_SUPER_ADMIN','ELEVATED_ADMIN'),('ROLE_ADMINISTRATOR','ELEVATED_ADMIN'),('ROLE_CONTRIBUTOR','CONTENT_EDIT_OWN'),('ROLE_AUTHOR','CONTENT_EDIT_OWN'),('ROLE_EDITOR','CONTENT_EDIT_OWN'),('ROLE_SUPER_ADMIN','CONTENT_EDIT_OWN'),('ROLE_ADMINISTRATOR','CONTENT_EDIT_OWN'),('ROLE_EDITOR','CONTENT_DELETE'),('ROLE_SUPER_ADMIN','CONTENT_DELETE'),('ROLE_ADMINISTRATOR','CONTENT_DELETE'),('ROLE_SUBSCRIBER','CONTENT_READ'),('ROLE_CONTRIBUTOR','CONTENT_READ'),('ROLE_AUTHOR','CONTENT_READ'),('ROLE_AUTHOR','CONTENT_PUBLISH'),('ROLE_SUPER_ADMIN','CONTENT_PUBLISH'),('ROLE_ADMINISTRATOR','CONTENT_PUBLISH');
/*!40000 ALTER TABLE `role_privileges` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `roles`
--

DROP TABLE IF EXISTS `roles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `roles` (
  `id` varchar(50) NOT NULL,
  `name` varchar(100) DEFAULT NULL,
  `description` varchar(255) DEFAULT NULL,
  `is_system_role` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_roles_id` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `roles`
--

LOCK TABLES `roles` WRITE;
/*!40000 ALTER TABLE `roles` DISABLE KEYS */;
INSERT INTO `roles` VALUES ('ROLE_ADMINISTRATOR','Administrator','Full site control. Can manage users, plugins, themes, and all content.',1),('ROLE_AUTHOR','Author','Can write, edit, publish own posts. Upload media. Cannot edit others\' content.',1),('ROLE_CONTRIBUTOR','Contributor','Can write and edit own posts (draft only). Cannot publish or upload media.',1),('ROLE_CREATOR','creator','',0),('ROLE_EDITOR','Editor','Content manager. Can publish, edit, delete any post/page. Moderate comments.',1),('ROLE_SUBSCRIBER','Subscriber','Read content and manage own profile. No content creation or admin access.',1),('ROLE_SUPER_ADMIN','Super Admin','Full control over entire network (multisite). Highest authority.',1),('ROLE_VIEWER','Viewer','Sample ROLE_VIEWER',0);
/*!40000 ALTER TABLE `roles` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `security_policies`
--

DROP TABLE IF EXISTS `security_policies`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `security_policies` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `password_min_length` int(11) DEFAULT NULL,
  `password_complexity_regex` varchar(255) DEFAULT NULL,
  `password_history_size` int(11) DEFAULT NULL,
  `password_expiry_days` int(11) DEFAULT NULL,
  `lockout_threshold` int(11) DEFAULT NULL,
  `lockout_duration_minutes` int(11) DEFAULT NULL,
  `mfa_required_for_admin` tinyint(1) DEFAULT NULL,
  `session_timeout_minutes` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_security_policies_id` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `security_policies`
--

LOCK TABLES `security_policies` WRITE;
/*!40000 ALTER TABLE `security_policies` DISABLE KEYS */;
INSERT INTO `security_policies` VALUES (1,12,'^(?=.*[a-z])(?=.*[A-Z])(?=.*\\d)(?=.*[@$!%*?&])[A-Za-z\\d@$!%*?&]{8,}$',3,90,5,30,0,60);
/*!40000 ALTER TABLE `security_policies` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `snapshots`
--

DROP TABLE IF EXISTS `snapshots`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `snapshots` (
  `id` varchar(64) NOT NULL,
  `storage_path` varchar(500) NOT NULL,
  `status` enum('CREATED','DEPLOYING','DEPLOYED','FAILED','ROLLED_BACK') DEFAULT NULL,
  `created_by_user_id` varchar(50) NOT NULL,
  `created_at` datetime DEFAULT current_timestamp(),
  `deploy_logs` text DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `created_by_user_id` (`created_by_user_id`),
  KEY `ix_snapshots_status` (`status`),
  CONSTRAINT `snapshots_ibfk_1` FOREIGN KEY (`created_by_user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `snapshots`
--

LOCK TABLES `snapshots` WRITE;
/*!40000 ALTER TABLE `snapshots` DISABLE KEYS */;
INSERT INTO `snapshots` VALUES ('4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945','c:/xampp/htdocs/RBAC/snapshots\\4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945.json','CREATED','u-superadmin','2025-12-21 11:17:47',NULL);
/*!40000 ALTER TABLE `snapshots` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `super_admins`
--

DROP TABLE IF EXISTS `super_admins`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `super_admins` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` varchar(50) NOT NULL,
  `granted_at` datetime DEFAULT current_timestamp(),
  `granted_by` varchar(50) DEFAULT NULL,
  `mfa_enforced` tinyint(1) DEFAULT NULL,
  `ip_restricted` tinyint(1) DEFAULT NULL,
  `allowed_ips` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`allowed_ips`)),
  `is_active` tinyint(1) DEFAULT NULL,
  `last_accessed_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`),
  KEY `granted_by` (`granted_by`),
  KEY `ix_super_admins_id` (`id`),
  CONSTRAINT `super_admins_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`),
  CONSTRAINT `super_admins_ibfk_2` FOREIGN KEY (`granted_by`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `super_admins`
--

LOCK TABLES `super_admins` WRITE;
/*!40000 ALTER TABLE `super_admins` DISABLE KEYS */;
INSERT INTO `super_admins` VALUES (1,'u-superadmin','2025-12-20 19:03:37',NULL,0,0,NULL,1,NULL);
/*!40000 ALTER TABLE `super_admins` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `user_roles`
--

DROP TABLE IF EXISTS `user_roles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `user_roles` (
  `user_id` varchar(50) DEFAULT NULL,
  `role_id` varchar(50) DEFAULT NULL,
  KEY `user_id` (`user_id`),
  KEY `role_id` (`role_id`),
  CONSTRAINT `user_roles_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`),
  CONSTRAINT `user_roles_ibfk_2` FOREIGN KEY (`role_id`) REFERENCES `roles` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `user_roles`
--

LOCK TABLES `user_roles` WRITE;
/*!40000 ALTER TABLE `user_roles` DISABLE KEYS */;
INSERT INTO `user_roles` VALUES ('u-superadmin','ROLE_SUPER_ADMIN'),('u-af58b600','ROLE_SUPER_ADMIN'),('u-31c8469c','ROLE_ADMINISTRATOR'),('u-28f3293c','ROLE_EDITOR'),('u-2499edb5','ROLE_VIEWER'),('user-contributor','ROLE_CONTRIBUTOR'),('user-subscriber','ROLE_SUBSCRIBER'),('user-author','ROLE_AUTHOR'),('u-editor-seed','ROLE_EDITOR');
/*!40000 ALTER TABLE `user_roles` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `users` (
  `id` varchar(50) NOT NULL,
  `email` varchar(255) DEFAULT NULL,
  `display_name` varchar(100) DEFAULT NULL,
  `hashed_password` varchar(255) DEFAULT NULL,
  `mfa_secret` varchar(255) DEFAULT NULL,
  `status` varchar(20) DEFAULT NULL,
  `created_at` datetime DEFAULT current_timestamp(),
  `updated_at` datetime DEFAULT NULL,
  `last_login_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_users_email` (`email`),
  KEY `ix_users_id` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES ('u-2499edb5','viewer@example.com','Viewer','$pbkdf2-sha256$29000$VEpp7R2jtFYKgVAKobQWog$wSxbRjh55AeHjejzrPG87r.v937bKkNnalzk4EbG3JM',NULL,'ACTIVE','2025-12-20 22:05:35','2025-12-20 23:20:43','2025-12-20 16:36:52'),('u-28f3293c','editor@example.com','Editor','$pbkdf2-sha256$29000$GeNcS.l97917b.1dCyEk5A$05iQrcI9e5bcXVpeNVQpUagS2TPOcuDV4ByZiruc60U',NULL,'ACTIVE','2025-12-20 22:05:35','2025-12-20 23:20:43','2025-12-20 17:41:21'),('u-31c8469c','admin@example.com','Administrator','$pbkdf2-sha256$29000$AWDMmXOuVUqpNSbknJPyHg$S4o2A76LbRqKFvkmFm.Y.tFYs7iD1SJq6wJ8H/UoKQY',NULL,'ACTIVE','2025-12-20 22:05:35','2025-12-20 23:20:43','2025-12-20 17:41:23'),('u-af58b600','super@example.com','Super Admin','$pbkdf2-sha256$29000$P.e8956zNoaQ0tq7l7K29g$kLn5IwddAZxk9mFVZXUJGdHegueBjF9vO.BOhvvKx5A',NULL,'ACTIVE','2025-12-20 22:05:35','2025-12-20 23:20:43','2025-12-20 17:41:25'),('u-DXV55X6S','sahash1903@gmail.com','Santhosh','$pbkdf2-sha256$29000$gNB6jxFCKEUoBeCc0zpHyA$uLzHMNtXLwenI80JMvmZRk4bdYFexqj7FkKpgjZiIwA',NULL,'ACTIVE','2025-12-20 19:06:41','2025-12-20 13:36:57',NULL),('u-editor-seed','editor@company.com','Content Editor','$pbkdf2-sha256$29000$n7P2Pqe0FgIAwNhb6z0nhA$273BfBDVRMHUixqSpgKJcgVnbVqzcHdk1fiabCL/ZJw',NULL,'ACTIVE','2025-12-21 10:52:01','2025-12-21 11:22:50','2025-12-21 05:52:50'),('u-superadmin','admin@company.com','Super Admin','$pbkdf2-sha256$29000$hTDGmLM2RggBgJAyxphTSg$H9Y02qrcUWtDcuDBojgAUPW9FZ8K0cixWjnFE6Aqex0',NULL,'ACTIVE','2025-12-20 19:03:37','2025-12-21 10:58:48','2025-12-21 05:28:48'),('user-author','author@example.com','Author','$pbkdf2-sha256$29000$2ztHiBGilNL6fy.FMAaAcA$A3ssvWRyYSzsi6KrBm0YD/OeIq0qK2zHH8HPVM/t4vg',NULL,'ACTIVE','2025-12-20 23:20:43',NULL,NULL),('user-contributor','contributor@example.com','Contributor','$pbkdf2-sha256$29000$5vx/LyUEoLSWEsLY21vrPQ$Y5HIjSCk.eOC.zmw26OPXYsH25dFgFM43FROwyO7liU',NULL,'ACTIVE','2025-12-20 23:20:43','2025-12-20 23:22:45','2025-12-20 17:52:45'),('user-subscriber','subscriber@example.com','Subscriber','$pbkdf2-sha256$29000$nZMSQoiRkvI.5zzn/D.HMA$f/SRP/gtF9kjV0go3yXooNlM6MyFvH2n8pXmix7WNZs',NULL,'ACTIVE','2025-12-20 23:20:43',NULL,NULL);
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `workflow_transitions`
--

DROP TABLE IF EXISTS `workflow_transitions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `workflow_transitions` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `workflow_id` int(11) NOT NULL,
  `from_state` varchar(50) DEFAULT NULL,
  `to_state` varchar(50) NOT NULL,
  `transitioned_by` varchar(50) NOT NULL,
  `transitioned_at` datetime DEFAULT current_timestamp(),
  `comment` varchar(1000) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `workflow_id` (`workflow_id`),
  KEY `transitioned_by` (`transitioned_by`),
  KEY `ix_workflow_transitions_id` (`id`),
  CONSTRAINT `workflow_transitions_ibfk_1` FOREIGN KEY (`workflow_id`) REFERENCES `workflows` (`id`),
  CONSTRAINT `workflow_transitions_ibfk_2` FOREIGN KEY (`transitioned_by`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `workflow_transitions`
--

LOCK TABLES `workflow_transitions` WRITE;
/*!40000 ALTER TABLE `workflow_transitions` DISABLE KEYS */;
INSERT INTO `workflow_transitions` VALUES (1,2,'DRAFT','REVIEW','u-superadmin','2025-12-20 20:44:02',NULL),(2,3,'DRAFT','REVIEW','u-superadmin','2025-12-20 21:52:01',NULL),(3,3,'REVIEW','APPROVED','u-superadmin','2025-12-20 21:52:02',NULL),(4,3,'APPROVED','PUBLISHED','u-superadmin','2025-12-20 21:52:04',NULL),(5,2,'REVIEW','APPROVED','u-superadmin','2025-12-20 23:45:28',NULL),(6,2,'APPROVED','PUBLISHED','u-superadmin','2025-12-20 23:45:29',NULL),(7,4,'DRAFT','REVIEW','u-superadmin','2025-12-21 00:28:13',NULL),(8,4,'REVIEW','APPROVED','u-superadmin','2025-12-21 00:28:13',NULL),(9,4,'APPROVED','PUBLISHED','u-superadmin','2025-12-21 00:28:14',NULL),(10,5,'DRAFT','REVIEW','u-superadmin','2025-12-21 00:49:53',NULL),(11,5,'REVIEW','APPROVED','u-superadmin','2025-12-21 00:50:01',NULL),(12,5,'APPROVED','PUBLISHED','u-superadmin','2025-12-21 00:50:03',NULL),(13,6,'DRAFT','REVIEW','u-superadmin','2025-12-21 00:50:13',NULL),(14,6,'REVIEW','APPROVED','u-superadmin','2025-12-21 00:50:15',NULL),(15,6,'APPROVED','PUBLISHED','u-superadmin','2025-12-21 00:50:19',NULL);
/*!40000 ALTER TABLE `workflow_transitions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `workflows`
--

DROP TABLE IF EXISTS `workflows`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `workflows` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `resource_type` varchar(50) DEFAULT NULL,
  `resource_id` varchar(50) DEFAULT NULL,
  `state` varchar(50) DEFAULT NULL,
  `created_by` varchar(255) DEFAULT NULL,
  `updated_by` varchar(255) DEFAULT NULL,
  `updated_at` datetime DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `ix_workflows_id` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `workflows`
--

LOCK TABLES `workflows` WRITE;
/*!40000 ALTER TABLE `workflows` DISABLE KEYS */;
INSERT INTO `workflows` VALUES (1,'POST','wp-1766237730161','PUBLISHED','admin@company.com','admin@company.com','2025-12-20 13:43:56'),(2,'POST','wp-1766243641120','PUBLISHED','admin@company.com','admin@company.com','2025-12-20 18:15:29'),(3,'POST','wp-1766246727809','PUBLISHED','admin@company.com','admin@company.com','2025-12-20 16:22:04'),(4,'POST','wp-1766257090851','PUBLISHED','admin@company.com','admin@company.com','2025-12-20 18:58:14'),(5,'POST','wp-1766258390902','PUBLISHED','admin@company.com','admin@company.com','2025-12-20 19:20:03'),(6,'POST','wp-1766258409284','PUBLISHED','admin@company.com','admin@company.com','2025-12-20 19:20:19');
/*!40000 ALTER TABLE `workflows` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `wp_sync_logs`
--

DROP TABLE IF EXISTS `wp_sync_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `wp_sync_logs` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `wp_post_id` int(11) DEFAULT NULL,
  `wp_user_id` int(11) DEFAULT NULL,
  `sync_type` varchar(50) NOT NULL,
  `status` varchar(20) NOT NULL,
  `error_message` varchar(1000) DEFAULT NULL,
  `synced_at` datetime DEFAULT current_timestamp(),
  `metadata_info` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`metadata_info`)),
  PRIMARY KEY (`id`),
  KEY `ix_wp_sync_logs_id` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `wp_sync_logs`
--

LOCK TABLES `wp_sync_logs` WRITE;
/*!40000 ALTER TABLE `wp_sync_logs` DISABLE KEYS */;
/*!40000 ALTER TABLE `wp_sync_logs` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-12-21 11:51:02
