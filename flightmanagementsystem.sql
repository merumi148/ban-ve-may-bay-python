-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Aug 13, 2026 at 04:46 AM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `flightmanagementsystem`
--

DELIMITER $$
--
-- Procedures
--
CREATE DEFINER=`root`@`localhost` PROCEDURE `FillMissingFlights` ()   BEGIN
    DECLARE i INT DEFAULT 1;
    DECLARE route_id_val INT;
    DECLARE start_date DATETIME;
    
    WHILE i <= 50 DO -- Tạo thêm 50 chuyến bay
        -- Chọn ngẫu nhiên RouteID từ 1-7 (dựa trên ảnh bảng Routes của bạn)
        SET route_id_val = FLOOR(1 + (RAND() * 7));
        -- Ngày khởi hành ngẫu nhiên trong tháng 5 và tháng 6 năm 2026
        SET start_date = TIMESTAMP('2026-05-15 08:00:00') + INTERVAL FLOOR(RAND() * 1000) HOUR;
        
        INSERT INTO Flights (
            RouteID, DepartureTime, FlightTime, 
            Price_Economy, Price_Business, 
            TotalSeats_Economy, TotalSeats_Business,
            RemainingSeats_Economy, RemainingSeats_Business
        ) VALUES (
            route_id_val, start_date, 
            60 + (RAND() * 120), -- Thời gian bay từ 60-180 phút
            700000 + (FLOOR(RAND() * 10) * 100000), -- Giá vé từ 700k
            1500000 + (FLOOR(RAND() * 20) * 100000), 
            100, 20, 100, 20
        );
        SET i = i + 1;
    END WHILE;
END$$

CREATE DEFINER=`root`@`localhost` PROCEDURE `FillMissingTickets` ()   BEGIN
    DECLARE i INT DEFAULT 1;
    DECLARE flight_id_val INT;
    DECLARE customer_id_val INT;
    
    WHILE i <= 60 DO -- Tạo thêm 60 vé
        -- Lấy ngẫu nhiên FlightID (giả sử bạn đã có khoảng 60-70 chuyến)
        SET flight_id_val = (SELECT FlightID FROM Flights ORDER BY RAND() LIMIT 1);
        -- Lấy ngẫu nhiên CustomerID hiện có
        SET customer_id_val = (SELECT CustomerID FROM Customers ORDER BY RAND() LIMIT 1);
        
        INSERT INTO Tickets (FlightID, CustomerID, TicketClass, TotalPrice, Status)
        VALUES (
            flight_id_val, 
            customer_id_val, 
            IF(RAND() > 0.8, 'Business', 'Economy'),
            1200000, 
            'Paid'
        );
        SET i = i + 1;
    END WHILE;
END$$

DELIMITER ;

-- --------------------------------------------------------

--
-- Table structure for table `activitylogs`
--

CREATE TABLE `activitylogs` (
  `LogID` int(11) NOT NULL,
  `UserID` int(11) DEFAULT NULL,
  `Action` varchar(255) DEFAULT NULL,
  `TargetTable` varchar(50) DEFAULT NULL,
  `TargetID` int(11) DEFAULT NULL,
  `Timestamp` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `airports`
--

CREATE TABLE `airports` (
  `AirportCode` varchar(10) NOT NULL,
  `AirportName` varchar(100) NOT NULL,
  `City` varchar(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `airports`
--

INSERT INTO `airports` (`AirportCode`, `AirportName`, `City`) VALUES
('CXR', 'Sân bay Quốc tế Cam Ranh', 'Nha Trang'),
('DAD', 'Sân bay Quốc tế Đà Nẵng', 'Đà Nẵng'),
('HAN', 'Sân bay Quốc tế Nội Bài', 'Hà Nội'),
('PQC', 'Sân bay Quốc tế Phú Quốc', 'Phú Quốc'),
('SGN', 'Sân bay Quốc tế Tân Sơn Nhất', 'TP. Hồ Chí Minh');

-- --------------------------------------------------------

--
-- Table structure for table `customers`
--

CREATE TABLE `customers` (
  `CustomerID` int(11) NOT NULL,
  `FullName` varchar(100) NOT NULL,
  `IDCard` varchar(20) NOT NULL,
  `PhoneNumber` varchar(15) DEFAULT NULL,
  `Email` varchar(100) DEFAULT NULL,
  `PasswordHash` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `customers`
--

INSERT INTO `customers` (`CustomerID`, `FullName`, `IDCard`, `PhoneNumber`, `Email`, `PasswordHash`) VALUES
(1, 'Nguyen Van A', '012345678901', '0901234567', 'vna@gmail.com', '$2b$12$nwZGuRDKTgpWn8dWBrmMY.P.rr5RlPoRZQh8lG.7pXajQnziAyK0.'),
(2, 'Tran Thi B', '012345678902', '0902345678', 'ttb@gmail.com', '$2b$12$nwZGuRDKTgpWn8dWBrmMY.P.rr5RlPoRZQh8lG.7pXajQnziAyK0.'),
(3, 'Le Van C', '012345678903', '0903456789', 'lvc@gmail.com', '$2b$12$nwZGuRDKTgpWn8dWBrmMY.P.rr5RlPoRZQh8lG.7pXajQnziAyK0.'),
(4, 'Pham Minh D', '012345678904', '0904567890', 'pmd@gmail.com', '$2b$12$nwZGuRDKTgpWn8dWBrmMY.P.rr5RlPoRZQh8lG.7pXajQnziAyK0.'),
(5, 'Hoang Anh E', '012345678905', '0905678901', 'hae@gmail.com', '$2b$12$nwZGuRDKTgpWn8dWBrmMY.P.rr5RlPoRZQh8lG.7pXajQnziAyK0.'),
(6, 'cong', '1234', '123', '', '$2b$12$WMDoW7FRJoTMiYOayPnOFO1R4TYsPkcpoCHDQUjSJWOKe79hlLZz6'),
(7, 'Lê Hoàng Nam', '012345678911', '0901112223', 'namlh@gmail.com', '$2b$12$nwZGuRDKTgpWn8dWBrmMY.P.rr5RlPoRZQh8lG.7pXajQnziAyK0.'),
(8, 'Phạm Thanh Thảo', '012345678912', '0902223334', 'thaopt@gmail.com', '$2b$12$nwZGuRDKTgpWn8dWBrmMY.P.rr5RlPoRZQh8lG.7pXajQnziAyK0.'),
(9, 'Hoàng Văn Thái', '012345678913', '0903334445', 'thaihv@gmail.com', '$2b$12$nwZGuRDKTgpWn8dWBrmMY.P.rr5RlPoRZQh8lG.7pXajQnziAyK0.'),
(10, 'Nguyễn Mai Chi', '012345678914', '0904445556', 'chinm@gmail.com', '$2b$12$nwZGuRDKTgpWn8dWBrmMY.P.rr5RlPoRZQh8lG.7pXajQnziAyK0.'),
(11, 'Vũ Hải Đăng', '012345678915', '0905556667', 'dangvh@gmail.com', '$2b$12$nwZGuRDKTgpWn8dWBrmMY.P.rr5RlPoRZQh8lG.7pXajQnziAyK0.'),
(12, 'Trần Bảo Ngọc', '012345678916', '0906667778', 'ngoctb@gmail.com', '$2b$12$nwZGuRDKTgpWn8dWBrmMY.P.rr5RlPoRZQh8lG.7pXajQnziAyK0.'),
(13, 'Đặng Quốc Bảo', '012345678917', '0907778889', 'baodq@gmail.com', '$2b$12$nwZGuRDKTgpWn8dWBrmMY.P.rr5RlPoRZQh8lG.7pXajQnziAyK0.'),
(14, 'Lý Thu Thủy', '012345678918', '0908889990', 'thuyit@gmail.com', '$2b$12$nwZGuRDKTgpWn8dWBrmMY.P.rr5RlPoRZQh8lG.7pXajQnziAyK0.'),
(15, 'Bùi Minh Tuấn', '012345678919', '0909990001', 'tuanbm@gmail.com', '$2b$12$nwZGuRDKTgpWn8dWBrmMY.P.rr5RlPoRZQh8lG.7pXajQnziAyK0.'),
(16, 'Trịnh Công Sơn', '012345678920', '0911112222', 'sontc@gmail.com', '$2b$12$nwZGuRDKTgpWn8dWBrmMY.P.rr5RlPoRZQh8lG.7pXajQnziAyK0.');

-- --------------------------------------------------------

--
-- Table structure for table `flights`
--

CREATE TABLE `flights` (
  `FlightID` int(11) NOT NULL,
  `RouteID` int(11) DEFAULT NULL,
  `DepartureTime` datetime NOT NULL,
  `FlightTime` int(11) NOT NULL,
  `Price_Economy` decimal(15,2) NOT NULL,
  `Price_Business` decimal(15,2) NOT NULL,
  `TotalSeats_Economy` int(11) NOT NULL,
  `TotalSeats_Business` int(11) NOT NULL,
  `RemainingSeats_Economy` int(11) NOT NULL,
  `RemainingSeats_Business` int(11) NOT NULL,
  `Status` enum('Scheduled','Delayed','Cancelled','Landed') DEFAULT 'Scheduled'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `flights`
--

INSERT INTO `flights` (`FlightID`, `RouteID`, `DepartureTime`, `FlightTime`, `Price_Economy`, `Price_Business`, `TotalSeats_Economy`, `TotalSeats_Business`, `RemainingSeats_Economy`, `RemainingSeats_Business`, `Status`) VALUES
(1, 1, '2026-06-01 08:00:00', 120, 1200000.00, 2500000.00, 100, 20, 100, 19, 'Scheduled'),
(2, 2, '2026-06-01 13:30:00', 120, 1150000.00, 2400000.00, 100, 20, 95, 19, 'Scheduled'),
(3, 3, '2026-06-02 09:15:00', 80, 800000.00, 1500000.00, 80, 10, 79, 10, 'Scheduled'),
(4, 4, '2026-06-02 15:45:00', 70, 950000.00, 1800000.00, 80, 10, 78, 10, 'Scheduled'),
(5, 5, '2026-06-03 10:00:00', 70, 700000.00, 1300000.00, 60, 5, 60, 5, 'Delayed'),
(6, 7, '2026-06-02 09:00:00', 90, 1200000.00, 2500000.00, 150, 20, 150, 20, 'Scheduled'),
(7, 7, '2026-06-02 15:30:00', 90, 1200000.00, 2500000.00, 150, 20, 150, 20, 'Scheduled'),
(8, 5, '2026-06-02 09:00:00', 90, 1200000.00, 2500000.00, 150, 20, 150, 20, 'Scheduled'),
(9, 5, '2026-06-02 15:30:00', 90, 1200000.00, 2500000.00, 150, 20, 150, 20, 'Scheduled'),
(10, 3, '2026-06-02 09:00:00', 90, 1200000.00, 2500000.00, 150, 20, 150, 20, 'Scheduled'),
(11, 3, '2026-06-02 15:30:00', 90, 1200000.00, 2500000.00, 150, 20, 150, 20, 'Scheduled'),
(12, 1, '2026-06-02 09:00:00', 90, 1200000.00, 2500000.00, 150, 20, 150, 20, 'Scheduled'),
(13, 1, '2026-06-02 15:30:00', 90, 1200000.00, 2500000.00, 150, 20, 150, 20, 'Scheduled'),
(14, 6, '2026-06-02 09:00:00', 90, 1200000.00, 2500000.00, 150, 20, 150, 20, 'Scheduled'),
(15, 6, '2026-06-02 15:30:00', 90, 1200000.00, 2500000.00, 150, 20, 150, 20, 'Scheduled'),
(16, 2, '2026-06-02 09:00:00', 90, 1200000.00, 2500000.00, 150, 20, 150, 20, 'Scheduled'),
(17, 2, '2026-06-02 15:30:00', 90, 1200000.00, 2500000.00, 150, 20, 150, 20, 'Scheduled'),
(18, 4, '2026-06-02 09:00:00', 90, 1200000.00, 2500000.00, 150, 20, 150, 20, 'Scheduled'),
(19, 4, '2026-06-02 15:30:00', 90, 1200000.00, 2500000.00, 150, 20, 150, 20, 'Scheduled'),
(20, 6, '2026-06-09 09:00:00', 159, 1000000.00, 1600000.00, 100, 20, 100, 20, 'Scheduled'),
(21, 3, '2026-06-17 07:00:00', 153, 1100000.00, 1600000.00, 100, 20, 100, 20, 'Scheduled'),
(22, 7, '2026-06-11 17:00:00', 101, 1400000.00, 2800000.00, 100, 20, 100, 20, 'Scheduled'),
(23, 2, '2026-06-13 15:00:00', 70, 1000000.00, 2000000.00, 100, 20, 100, 20, 'Scheduled'),
(24, 4, '2026-06-22 18:00:00', 171, 1500000.00, 2300000.00, 100, 20, 100, 20, 'Scheduled'),
(25, 5, '2026-05-24 12:00:00', 175, 800000.00, 3200000.00, 100, 20, 100, 20, 'Scheduled'),
(26, 6, '2026-06-11 04:00:00', 143, 1200000.00, 2600000.00, 100, 20, 100, 20, 'Scheduled'),
(27, 3, '2026-06-14 20:00:00', 154, 1400000.00, 2000000.00, 100, 20, 100, 20, 'Scheduled'),
(28, 2, '2026-05-18 14:00:00', 163, 700000.00, 2900000.00, 100, 20, 100, 21, 'Scheduled'),
(29, 4, '2026-06-03 06:00:00', 138, 1600000.00, 2600000.00, 100, 20, 100, 20, 'Scheduled'),
(30, 1, '2026-06-24 23:00:00', 116, 1000000.00, 2600000.00, 100, 20, 100, 20, 'Scheduled'),
(31, 6, '2026-05-18 05:00:00', 65, 1600000.00, 3200000.00, 100, 20, 100, 20, 'Scheduled'),
(32, 3, '2026-05-17 04:00:00', 89, 700000.00, 2700000.00, 100, 20, 100, 20, 'Scheduled'),
(33, 7, '2026-06-14 03:00:00', 159, 1600000.00, 2100000.00, 100, 20, 100, 20, 'Scheduled'),
(34, 6, '2026-05-23 02:00:00', 107, 1100000.00, 3300000.00, 100, 20, 100, 20, 'Scheduled'),
(35, 2, '2026-06-11 12:00:00', 113, 900000.00, 3300000.00, 100, 20, 100, 20, 'Scheduled'),
(36, 6, '2026-05-27 04:00:00', 62, 900000.00, 1600000.00, 100, 20, 100, 20, 'Scheduled'),
(37, 5, '2026-05-29 10:00:00', 126, 1400000.00, 3400000.00, 100, 20, 100, 20, 'Scheduled'),
(38, 6, '2026-06-20 21:00:00', 70, 1400000.00, 2600000.00, 100, 20, 100, 20, 'Scheduled'),
(39, 5, '2026-06-12 04:00:00', 91, 900000.00, 2900000.00, 100, 20, 100, 20, 'Scheduled'),
(40, 5, '2026-05-20 12:00:00', 140, 1600000.00, 3200000.00, 100, 20, 100, 18, 'Scheduled'),
(41, 4, '2026-06-13 17:00:00', 74, 1100000.00, 1500000.00, 100, 20, 100, 20, 'Scheduled'),
(42, 5, '2026-05-22 19:00:00', 176, 900000.00, 2600000.00, 100, 20, 100, 20, 'Scheduled'),
(43, 7, '2026-06-17 03:00:00', 93, 700000.00, 1900000.00, 100, 20, 100, 20, 'Scheduled'),
(44, 1, '2026-06-03 02:00:00', 85, 1400000.00, 3300000.00, 100, 20, 100, 20, 'Scheduled'),
(45, 3, '2026-05-30 08:00:00', 126, 1300000.00, 2900000.00, 100, 20, 100, 20, 'Scheduled'),
(46, 5, '2026-06-22 15:00:00', 148, 1500000.00, 2000000.00, 100, 20, 100, 19, 'Scheduled'),
(47, 6, '2026-05-16 21:00:00', 160, 700000.00, 2900000.00, 100, 20, 99, 19, 'Scheduled'),
(48, 4, '2026-05-24 00:00:00', 135, 1100000.00, 2600000.00, 100, 20, 100, 20, 'Scheduled'),
(49, 3, '2026-06-22 08:00:00', 135, 1000000.00, 3400000.00, 100, 20, 100, 20, 'Scheduled'),
(50, 6, '2026-06-21 23:00:00', 87, 1100000.00, 2200000.00, 100, 20, 100, 20, 'Scheduled'),
(51, 5, '2026-05-24 22:00:00', 75, 1600000.00, 2200000.00, 100, 20, 100, 20, 'Scheduled'),
(52, 7, '2026-06-19 00:00:00', 84, 1200000.00, 3300000.00, 100, 20, 100, 20, 'Scheduled'),
(53, 1, '2026-06-02 11:00:00', 70, 800000.00, 2100000.00, 100, 20, 100, 20, 'Scheduled'),
(54, 2, '2026-06-02 11:00:00', 100, 1000000.00, 2900000.00, 100, 20, 100, 20, 'Scheduled'),
(56, 2, '2026-06-04 19:00:00', 170, 800000.00, 3100000.00, 100, 20, 100, 20, 'Scheduled'),
(57, 6, '2026-06-14 04:00:00', 65, 700000.00, 1700000.00, 100, 20, 100, 20, 'Scheduled'),
(58, 4, '2026-05-21 12:00:00', 86, 1300000.00, 2400000.00, 100, 20, 100, 20, 'Scheduled'),
(59, 5, '2026-06-01 02:00:00', 94, 900000.00, 2000000.00, 100, 20, 100, 20, 'Scheduled'),
(60, 6, '2026-06-18 23:00:00', 174, 900000.00, 2200000.00, 100, 20, 100, 20, 'Scheduled'),
(61, 1, '2026-05-24 00:00:00', 165, 1400000.00, 1800000.00, 100, 20, 100, 20, 'Scheduled'),
(62, 5, '2026-06-11 12:00:00', 100, 1400000.00, 2500000.00, 100, 20, 100, 20, 'Scheduled'),
(63, 4, '2026-05-21 22:00:00', 76, 900000.00, 2700000.00, 100, 20, 99, 22, 'Scheduled'),
(64, 4, '2026-06-03 06:00:00', 167, 800000.00, 3100000.00, 100, 20, 100, 20, 'Scheduled'),
(65, 7, '2026-05-15 22:00:00', 101, 1300000.00, 2100000.00, 100, 20, 99, 18, 'Scheduled'),
(66, 5, '2026-06-03 09:00:00', 83, 1200000.00, 2100000.00, 100, 20, 100, 20, 'Scheduled'),
(67, 7, '2026-06-10 05:00:00', 100, 1500000.00, 1600000.00, 100, 20, 100, 19, 'Scheduled'),
(68, 6, '2026-06-25 23:00:00', 120, 1200000.00, 1500000.00, 100, 20, 100, 20, 'Scheduled'),
(69, 4, '2026-06-10 07:00:00', 124, 1400000.00, 2200000.00, 100, 20, 100, 20, 'Scheduled');

-- --------------------------------------------------------

--
-- Table structure for table `intermediateairports`
--

CREATE TABLE `intermediateairports` (
  `FlightID` int(11) NOT NULL,
  `AirportCode` varchar(10) NOT NULL,
  `StopDuration` int(11) NOT NULL,
  `Note` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `intermediateairports`
--

INSERT INTO `intermediateairports` (`FlightID`, `AirportCode`, `StopDuration`, `Note`) VALUES
(1, 'DAD', 30, 'Dừng kỹ thuật'),
(2, 'DAD', 45, 'Tiếp nhiên liệu'),
(3, 'CXR', 20, 'Dừng ngắn'),
(4, 'HAN', 40, 'Dừng đón khách'),
(5, 'SGN', 35, 'Dừng kỹ thuật');

-- --------------------------------------------------------

--
-- Table structure for table `routes`
--

CREATE TABLE `routes` (
  `RouteID` int(11) NOT NULL,
  `DepartureAirportCode` varchar(10) DEFAULT NULL,
  `ArrivalAirportCode` varchar(10) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `routes`
--

INSERT INTO `routes` (`RouteID`, `DepartureAirportCode`, `ArrivalAirportCode`) VALUES
(7, 'CXR', 'DAD'),
(5, 'DAD', 'CXR'),
(3, 'HAN', 'DAD'),
(1, 'HAN', 'SGN'),
(6, 'PQC', 'SGN'),
(2, 'SGN', 'HAN'),
(4, 'SGN', 'PQC');

-- --------------------------------------------------------

--
-- Table structure for table `systemsettings`
--

CREATE TABLE `systemsettings` (
  `SettingKey` varchar(50) NOT NULL,
  `SettingValue` int(11) NOT NULL,
  `Description` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `systemsettings`
--

INSERT INTO `systemsettings` (`SettingKey`, `SettingValue`, `Description`) VALUES
('LatestBookingTime', 12, 'Thời gian chậm nhất để đặt vé trước khi khởi hành (giờ)'),
('MaxIntermediateAirports', 2, 'Số sân bay trung chuyển tối đa'),
('MaxStopDuration', 30, 'Thời gian dừng tối đa (phút)'),
('MinFlightTime', 30, 'Thời gian bay tối thiểu (phút)'),
('MinStopDuration', 10, 'Thời gian dừng tối thiểu (phút)');

-- --------------------------------------------------------

--
-- Table structure for table `tickets`
--

CREATE TABLE `tickets` (
  `TicketID` int(11) NOT NULL,
  `FlightID` int(11) DEFAULT NULL,
  `CustomerID` int(11) DEFAULT NULL,
  `TicketClass` enum('Phổ thông','Thương gia') NOT NULL,
  `BookingDate` datetime DEFAULT current_timestamp(),
  `TotalPrice` decimal(15,2) NOT NULL,
  `Status` enum('Booked','Paid','Cancelled') DEFAULT 'Booked',
  `SeatNumber` varchar(10) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `tickets`
--

INSERT INTO `tickets` (`TicketID`, `FlightID`, `CustomerID`, `TicketClass`, `BookingDate`, `TotalPrice`, `Status`, `SeatNumber`) VALUES
(11, 1, 1, 'Phổ thông', '2026-05-06 10:58:42', 1200000.00, 'Paid', '14A'),
(12, 2, 2, 'Thương gia', '2026-05-06 10:58:42', 2400000.00, 'Cancelled', '1D'),
(13, 2, 3, 'Phổ thông', '2026-05-06 10:58:42', 1150000.00, 'Paid', '9D'),
(14, 4, 4, 'Phổ thông', '2026-05-06 10:58:42', 950000.00, 'Cancelled', '9B'),
(15, 1, 5, 'Thương gia', '2026-05-06 10:58:42', 2500000.00, 'Paid', '3C'),
(16, 1, 6, 'Phổ thông', '2026-05-08 12:33:35', 2500000.00, 'Paid', '4B'),
(17, 54, 8, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '11B'),
(18, 4, 12, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '9B'),
(19, 67, 12, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '15A'),
(20, 56, 14, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '16E'),
(21, 57, 2, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '11B'),
(22, 46, 12, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '21A'),
(23, 51, 2, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '15D'),
(24, 54, 8, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '21A'),
(25, 14, 16, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '21B'),
(26, 25, 10, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '8B'),
(27, 48, 16, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '17D'),
(28, 42, 15, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '22A'),
(29, 35, 7, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '9A'),
(30, 7, 12, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '19E'),
(31, 32, 9, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '22F'),
(32, 15, 14, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '14F'),
(33, 11, 15, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '19B'),
(34, 61, 11, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '11D'),
(35, 44, 11, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '22A'),
(36, 54, 16, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '8E'),
(37, 41, 12, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '15B'),
(38, 4, 12, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '21D'),
(39, 5, 7, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '7D'),
(40, 44, 9, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '8E'),
(41, 23, 8, 'Phổ thông', '2026-05-11 10:53:57', 1200000.00, 'Paid', '6A'),
(42, 60, 1, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '7B'),
(43, 59, 10, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '7D'),
(44, 26, 1, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '19B'),
(45, 45, 15, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '16C'),
(46, 2, 4, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '12C'),
(47, 50, 1, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '11B'),
(48, 14, 16, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '7E'),
(49, 8, 16, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '11D'),
(50, 13, 4, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '17F'),
(51, 15, 1, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '12B'),
(52, 62, 15, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '6B'),
(53, 11, 15, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '15F'),
(54, 47, 14, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '18A'),
(55, 65, 4, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '6A'),
(56, 13, 8, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '9E'),
(57, 35, 12, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '9E'),
(58, 63, 1, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '6F'),
(59, 9, 16, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '19A'),
(60, 67, 16, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '10A'),
(61, 62, 1, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '8D'),
(62, 22, 13, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '21C'),
(63, 6, 9, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '19D'),
(64, 7, 9, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '10E'),
(65, 28, 7, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '22D'),
(66, 36, 11, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '7D'),
(67, 28, 6, 'Phổ thông', '2026-05-11 10:53:58', 2900000.00, 'Cancelled', '1A'),
(68, 30, 6, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '20C'),
(69, 58, 13, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '14B'),
(70, 40, 9, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '16C'),
(71, 5, 15, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '15C'),
(72, 32, 4, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '10B'),
(73, 24, 15, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '6D'),
(74, 69, 3, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '6B'),
(75, 63, 6, '', '2026-05-11 10:53:58', 1200000.00, 'Cancelled', '10D'),
(76, 14, 14, 'Phổ thông', '2026-05-11 10:53:58', 1200000.00, 'Paid', '22B'),
(81, 65, 6, 'Phổ thông', '2026-05-11 14:35:33', 1300000.00, 'Paid', '4B'),
(82, 47, 6, 'Phổ thông', '2026-05-11 14:38:40', 2900000.00, 'Paid', '17D'),
(83, 67, 6, 'Thương gia', '2026-05-11 14:42:05', 1600000.00, 'Paid', '5C'),
(84, 3, 6, 'Phổ thông', '2026-05-11 16:58:34', 800000.00, 'Paid', '4D'),
(85, 47, 6, 'Thương gia', '2026-05-12 08:25:08', 2900000.00, 'Paid', '1B'),
(86, 65, 6, 'Thương gia', '2026-05-12 08:30:47', 2100000.00, 'Paid', '1A');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `UserID` int(11) NOT NULL,
  `Username` varchar(50) NOT NULL,
  `PasswordHash` varchar(255) NOT NULL,
  `FullName` varchar(100) DEFAULT NULL,
  `Role` enum('Admin','Staff') DEFAULT 'Staff',
  `CreatedAt` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`UserID`, `Username`, `PasswordHash`, `FullName`, `Role`, `CreatedAt`) VALUES
(1, 'admin', '$2b$12$nwZGuRDKTgpWn8dWBrmMY.P.rr5RlPoRZQh8lG.7pXajQnziAyK0.', 'Quản trị viên Hệ thống', 'Admin', '2026-05-08 03:54:46'),
(2, 'cong', '$2b$12$kcCPrAram1TFCM.uCIB7nuLG8OQXmBUMBbeY2L93weKoMIp90nTCm', 'cong', 'Staff', '2026-05-08 05:31:23');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `activitylogs`
--
ALTER TABLE `activitylogs`
  ADD PRIMARY KEY (`LogID`),
  ADD KEY `UserID` (`UserID`);

--
-- Indexes for table `airports`
--
ALTER TABLE `airports`
  ADD PRIMARY KEY (`AirportCode`);

--
-- Indexes for table `customers`
--
ALTER TABLE `customers`
  ADD PRIMARY KEY (`CustomerID`),
  ADD UNIQUE KEY `IDCard` (`IDCard`);

--
-- Indexes for table `flights`
--
ALTER TABLE `flights`
  ADD PRIMARY KEY (`FlightID`),
  ADD KEY `idx_flight_search` (`RouteID`,`DepartureTime`),
  ADD KEY `idx_departure_time` (`DepartureTime`);

--
-- Indexes for table `intermediateairports`
--
ALTER TABLE `intermediateairports`
  ADD PRIMARY KEY (`FlightID`,`AirportCode`),
  ADD KEY `AirportCode` (`AirportCode`);

--
-- Indexes for table `routes`
--
ALTER TABLE `routes`
  ADD PRIMARY KEY (`RouteID`),
  ADD UNIQUE KEY `Unique_Route` (`DepartureAirportCode`,`ArrivalAirportCode`),
  ADD KEY `idx_route_departure` (`DepartureAirportCode`),
  ADD KEY `idx_route_arrival` (`ArrivalAirportCode`);

--
-- Indexes for table `systemsettings`
--
ALTER TABLE `systemsettings`
  ADD PRIMARY KEY (`SettingKey`);

--
-- Indexes for table `tickets`
--
ALTER TABLE `tickets`
  ADD PRIMARY KEY (`TicketID`),
  ADD KEY `FlightID` (`FlightID`),
  ADD KEY `idx_ticket_status` (`Status`),
  ADD KEY `idx_ticket_customer` (`CustomerID`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`UserID`),
  ADD UNIQUE KEY `Username` (`Username`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `activitylogs`
--
ALTER TABLE `activitylogs`
  MODIFY `LogID` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `customers`
--
ALTER TABLE `customers`
  MODIFY `CustomerID` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=17;

--
-- AUTO_INCREMENT for table `flights`
--
ALTER TABLE `flights`
  MODIFY `FlightID` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=70;

--
-- AUTO_INCREMENT for table `routes`
--
ALTER TABLE `routes`
  MODIFY `RouteID` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT for table `tickets`
--
ALTER TABLE `tickets`
  MODIFY `TicketID` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=87;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `UserID` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `activitylogs`
--
ALTER TABLE `activitylogs`
  ADD CONSTRAINT `activitylogs_ibfk_1` FOREIGN KEY (`UserID`) REFERENCES `users` (`UserID`);

--
-- Constraints for table `flights`
--
ALTER TABLE `flights`
  ADD CONSTRAINT `flights_ibfk_1` FOREIGN KEY (`RouteID`) REFERENCES `routes` (`RouteID`);

--
-- Constraints for table `intermediateairports`
--
ALTER TABLE `intermediateairports`
  ADD CONSTRAINT `intermediateairports_ibfk_1` FOREIGN KEY (`FlightID`) REFERENCES `flights` (`FlightID`),
  ADD CONSTRAINT `intermediateairports_ibfk_2` FOREIGN KEY (`AirportCode`) REFERENCES `airports` (`AirportCode`);

--
-- Constraints for table `routes`
--
ALTER TABLE `routes`
  ADD CONSTRAINT `routes_ibfk_1` FOREIGN KEY (`DepartureAirportCode`) REFERENCES `airports` (`AirportCode`),
  ADD CONSTRAINT `routes_ibfk_2` FOREIGN KEY (`ArrivalAirportCode`) REFERENCES `airports` (`AirportCode`);

--
-- Constraints for table `tickets`
--
ALTER TABLE `tickets`
  ADD CONSTRAINT `tickets_ibfk_1` FOREIGN KEY (`FlightID`) REFERENCES `flights` (`FlightID`),
  ADD CONSTRAINT `tickets_ibfk_2` FOREIGN KEY (`CustomerID`) REFERENCES `customers` (`CustomerID`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
