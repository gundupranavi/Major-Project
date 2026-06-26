-- -------------------------------------
-- Database: cybersecurity_db
-- -------------------------------------
DROP DATABASE IF EXISTS cybersecurity_db;
CREATE DATABASE cybersecurity_db;
USE cybersecurity_db;

-- -------------------------------------
-- Table structure for table `threats`
-- -------------------------------------
DROP TABLE IF EXISTS `threats`;
CREATE TABLE `threats` (
  `id` int NOT NULL AUTO_INCREMENT,
  `short_description` text,
  `cvss` float,
  `complexity` varchar(10),
  `uploadtime` varchar(30),
  `prediction` varchar(30),
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- -------------------------------------
-- Table structure for table `users`
-- -------------------------------------
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `fullname` varchar(100) NOT NULL,
  `email` varchar(100) NOT NULL UNIQUE,
  `password` varchar(255) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;