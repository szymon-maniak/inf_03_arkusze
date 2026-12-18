/*M!999999\- enable the sandbox mode */ 
-- MariaDB dump 10.19  Distrib 10.11.19-MariaDB, for osx10.20 (arm64)
--
-- Host: localhost    Database: malarz
-- ------------------------------------------------------
-- Server version	10.11.19-MariaDB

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
-- Table structure for table `farby`
--

DROP TABLE IF EXISTS `farby`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `farby` (
  `id_farby` int(11) NOT NULL,
  `kolor` varchar(30) NOT NULL,
  `cena` int(11) NOT NULL,
  `pojemnosc` int(11) NOT NULL,
  PRIMARY KEY (`id_farby`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `farby`
--

LOCK TABLES `farby` WRITE;
/*!40000 ALTER TABLE `farby` DISABLE KEYS */;
INSERT INTO `farby` VALUES
(1,'biały',20,5),
(2,'czerwony',30,3),
(3,'niebieski',35,3),
(4,'żółty',22,4),
(5,'zielony',30,4),
(6,'czarny',50,2),
(7,'fioletowy',64,3);
/*!40000 ALTER TABLE `farby` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `malowanie`
--

DROP TABLE IF EXISTS `malowanie`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `malowanie` (
  `id_pomieszczenia` int(11) NOT NULL,
  `id_sciany` int(11) NOT NULL,
  `id_farby` int(11) NOT NULL,
  `liczba_puszek` int(11) NOT NULL,
  PRIMARY KEY (`id_pomieszczenia`,`id_sciany`),
  KEY `id_farby` (`id_farby`),
  CONSTRAINT `malowanie_ibfk_1` FOREIGN KEY (`id_farby`) REFERENCES `farby` (`id_farby`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `malowanie`
--

LOCK TABLES `malowanie` WRITE;
/*!40000 ALTER TABLE `malowanie` DISABLE KEYS */;
INSERT INTO `malowanie` VALUES
(1,1,1,3),
(1,2,3,2),
(1,3,1,3),
(1,4,1,2),
(2,1,7,4),
(2,2,6,3),
(2,3,5,5),
(2,4,3,2),
(3,1,5,2),
(3,2,2,2),
(4,4,5,2),
(5,1,2,2),
(5,2,6,4);
/*!40000 ALTER TABLE `malowanie` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-18 11:26:37
