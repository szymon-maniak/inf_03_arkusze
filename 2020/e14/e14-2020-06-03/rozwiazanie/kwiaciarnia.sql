/*M!999999\- enable the sandbox mode */ 
-- MariaDB dump 10.20-13.1.2-MariaDB, for osx10.23 (arm64)
--
-- Host: localhost    Database: kwiaciarnia
-- ------------------------------------------------------
-- Server version	13.1.2-MariaDB

SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT;
SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS;
SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION;
SET NAMES utf8mb4;
SET @OLD_TIME_ZONE=@@TIME_ZONE;
SET TIME_ZONE='+00:00';
SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0;
SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0;
SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO';
/*M!100616 SET @OLD_NOTE_VERBOSITY=@@NOTE_VERBOSITY, NOTE_VERBOSITY=0 */;

--
-- Table structure for table `kwiaciarnie`
--

DROP TABLE IF EXISTS `kwiaciarnie`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE TABLE `kwiaciarnie` (
  `id_kwiaciarni` int(11) NOT NULL AUTO_INCREMENT,
  `nazwa` varchar(50) DEFAULT NULL,
  `miasto` varchar(50) DEFAULT NULL,
  `ulica` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`id_kwiaciarni`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_polish_ci;
SET character_set_client = @saved_cs_client;

--
-- Dumping data for table `kwiaciarnie`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `kwiaciarnie` WRITE;
ALTER TABLE `kwiaciarnie` DISABLE KEYS;
INSERT INTO `kwiaciarnie` VALUES
(1,'Astra','Warszawa','Sobieskiego'),
(2,'Melisa','Malbork','Konopnickiej');
ALTER TABLE `kwiaciarnie` ENABLE KEYS;
UNLOCK TABLES;
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;

--
-- Table structure for table `zamowienia`
--

DROP TABLE IF EXISTS `zamowienia`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE TABLE `zamowienia` (
  `id_zam` int(11) NOT NULL AUTO_INCREMENT,
  `id_kwiaciarni` int(11) DEFAULT NULL,
  `data` date DEFAULT NULL,
  `kwiaty` varchar(50) DEFAULT NULL,
  `cena` int(11) DEFAULT NULL,
  PRIMARY KEY (`id_zam`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_polish_ci;
SET character_set_client = @saved_cs_client;

--
-- Dumping data for table `zamowienia`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `zamowienia` WRITE;
ALTER TABLE `zamowienia` DISABLE KEYS;
INSERT INTO `zamowienia` VALUES
(1,1,'2017-01-16','rÃ³Å¼a',250),
(2,1,'2017-01-10','gerbera',120),
(3,2,'2017-01-06','rÃ³Å¼a',200),
(4,2,'2017-01-09','goÅºdzik',170),
(5,1,'2017-01-07','rÃ³Å¼a',125),
(6,1,'2017-01-11','rÃ³Å¼a',75);
ALTER TABLE `zamowienia` ENABLE KEYS;
UNLOCK TABLES;
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;
SET TIME_ZONE=@OLD_TIME_ZONE;

SET SQL_MODE=@OLD_SQL_MODE;
SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS;
SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS;
SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT;
SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS;
SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION;
/*M!100616 SET NOTE_VERBOSITY=@OLD_NOTE_VERBOSITY */;

-- Dump completed on 2026-12-18 19:02:14
