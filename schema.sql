CREATE TABLE IF NOT EXISTS dining_tables (
  id INT PRIMARY KEY,
  capacity INT NOT NULL CHECK (capacity > 0)
) ENGINE=InnoDB;

INSERT IGNORE INTO dining_tables (id,capacity) VALUES (1,2),(2,4),(3,6),(4,8);

CREATE TABLE IF NOT EXISTS reservations (
  id INT AUTO_INCREMENT PRIMARY KEY,
  table_id INT NOT NULL,
  restaurant_name VARCHAR(100) NOT NULL,
  name VARCHAR(100) NOT NULL,
  address VARCHAR(250) NOT NULL,
  email VARCHAR(254) NOT NULL,
  phone VARCHAR(20) NOT NULL,
  reservation_date CHAR(10) NOT NULL,
  reservation_time CHAR(5) NOT NULL,
  guests INT NOT NULL CHECK (guests BETWEEN 1 AND 8),
  status VARCHAR(12) NOT NULL DEFAULT 'Pending' CHECK (status IN ('Pending','Confirmed','Cancelled')),
  created_at VARCHAR(32) NOT NULL,
  FOREIGN KEY (table_id) REFERENCES dining_tables(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS customers (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(254) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS customer_bookings (
  reservation_id INT PRIMARY KEY,
  customer_id INT NOT NULL,
  FOREIGN KEY (reservation_id) REFERENCES reservations(id) ON DELETE CASCADE,
  FOREIGN KEY (customer_id) REFERENCES customers(id)
) ENGINE=InnoDB;

INSERT IGNORE INTO dining_tables (id,capacity) VALUES
 (5,2),(6,4),(7,6),(8,8),(9,2),(10,4),(11,6),(12,8);

CREATE TABLE IF NOT EXISTS entry_passes (
 reservation_id INT PRIMARY KEY,
 code CHAR(32) NOT NULL UNIQUE,
 checked_at VARCHAR(32),
 FOREIGN KEY (reservation_id) REFERENCES reservations(id) ON DELETE CASCADE
) ENGINE=InnoDB;
