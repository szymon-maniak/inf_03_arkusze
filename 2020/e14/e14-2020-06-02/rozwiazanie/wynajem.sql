/*M!999999\- enable the sandbox mode */ 
-- MariaDB dump 10.20-13.1.2-MariaDB, for osx10.23 (arm64)
--
-- Host: localhost    Database: wynajem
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
-- Table structure for table `pokoje`
--

DROP TABLE IF EXISTS `pokoje`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE TABLE `pokoje` (
  `id` int(10) unsigned NOT NULL,
  `nazwa` varchar(20) DEFAULT NULL,
  `cena` float DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
SET character_set_client = @saved_cs_client;

--
-- Dumping data for table `pokoje`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `pokoje` WRITE;
ALTER TABLE `pokoje` DISABLE KEYS;
INSERT INTO `pokoje` VALUES
(1,'jednoosobowy',115),
(2,'dwuosobowy',195.5),
(3,'trzyosobowy',241.5);
ALTER TABLE `pokoje` ENABLE KEYS;
UNLOCK TABLES;
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;

--
-- Table structure for table `rezerwacje`
--

DROP TABLE IF EXISTS `rezerwacje`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE TABLE `rezerwacje` (
  `id_rez` int(10) unsigned NOT NULL,
  `id_pok` int(10) unsigned DEFAULT NULL,
  `liczba_dn` int(10) unsigned DEFAULT NULL,
  `sezon` char(10) DEFAULT NULL,
  PRIMARY KEY (`id_rez`),
  KEY `id_pok` (`id_pok`),
  CONSTRAINT `1` FOREIGN KEY (`id_pok`) REFERENCES `pokoje` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
SET character_set_client = @saved_cs_client;

--
-- Dumping data for table `rezerwacje`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `rezerwacje` WRITE;
ALTER TABLE `rezerwacje` DISABLE KEYS;
INSERT INTO `rezerwacje` VALUES
(1,1,10,'lato'),
(2,2,2,'zima'),
(3,1,5,'lato'),
(4,2,6,'zima'),
(5,1,5,'lato'),
(6,3,9,'zima'),
(7,1,8,'zima'),
(8,2,3,'lato'),
(9,1,3,'lato'),
(10,3,4,'lato');
ALTER TABLE `rezerwacje` ENABLE KEYS;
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

-- Dump completed on 2026-12-18 18:56:30
