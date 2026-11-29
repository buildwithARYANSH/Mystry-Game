-- =====================================================================
-- SQL DETECTIVE — DATABASE MYSTERY GAME
-- POSTGRESQL / MYSQL COMPATIBLE LAB SCHEMA (3NF NORMALIZED)
-- =====================================================================

DROP TABLE IF EXISTS Evidence CASCADE;
DROP TABLE IF EXISTS Incident CASCADE;
DROP TABLE IF EXISTS Message CASCADE;
DROP TABLE IF EXISTS InventoryTransaction CASCADE;
DROP TABLE IF EXISTS InventoryItem CASCADE;
DROP TABLE IF EXISTS VehicleLog CASCADE;
DROP TABLE IF EXISTS Vehicle CASCADE;
DROP TABLE IF EXISTS CameraLog CASCADE;
DROP TABLE IF EXISTS Camera CASCADE;
DROP TABLE IF EXISTS AccessLog CASCADE;
DROP TABLE IF EXISTS AccessCard CASCADE;
DROP TABLE IF EXISTS Room CASCADE;
DROP TABLE IF EXISTS Building CASCADE;
DROP TABLE IF EXISTS Visitor CASCADE;
DROP TABLE IF EXISTS SecurityGuard CASCADE;
DROP TABLE IF EXISTS Employee CASCADE;
DROP TABLE IF EXISTS Person CASCADE;
DROP TABLE IF EXISTS Department CASCADE;
DROP TABLE IF EXISTS AuditLog CASCADE;

CREATE TABLE Department (
    department_id SERIAL PRIMARY KEY,
    department_name VARCHAR(100) NOT NULL UNIQUE,
    building_id INT,
    budget NUMERIC(12,2) DEFAULT 0.0
);

CREATE TABLE Person (
    person_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    age INT CHECK (age >= 18 AND age <= 100),
    role VARCHAR(50) NOT NULL CHECK (role IN ('Director', 'Engineer', 'Researcher', 'Security', 'Admin', 'Visitor', 'Technician')),
    department_id INT REFERENCES Department(department_id) ON DELETE SET NULL,
    phone_number VARCHAR(25) UNIQUE,
    email VARCHAR(100) UNIQUE
);

CREATE TABLE Employee (
    employee_id SERIAL PRIMARY KEY,
    person_id INT NOT NULL UNIQUE REFERENCES Person(person_id) ON DELETE CASCADE,
    clearance_level INT CHECK (clearance_level BETWEEN 1 AND 5),
    joining_date DATE NOT NULL,
    salary NUMERIC(10,2)
);

CREATE TABLE SecurityGuard (
    guard_id SERIAL PRIMARY KEY,
    person_id INT NOT NULL UNIQUE REFERENCES Person(person_id) ON DELETE CASCADE,
    badge_number VARCHAR(30) NOT NULL UNIQUE,
    shift_start TIME NOT NULL,
    shift_end TIME NOT NULL,
    assigned_zone VARCHAR(100) NOT NULL
);

CREATE TABLE Visitor (
    visitor_id SERIAL PRIMARY KEY,
    person_id INT NOT NULL UNIQUE REFERENCES Person(person_id) ON DELETE CASCADE,
    host_id INT REFERENCES Person(person_id) ON DELETE SET NULL,
    visit_purpose VARCHAR(255) NOT NULL,
    pass_issued_at TIMESTAMP NOT NULL,
    pass_expires_at TIMESTAMP NOT NULL
);

CREATE TABLE Building (
    building_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    location VARCHAR(200) NOT NULL,
    total_floors INT DEFAULT 4
);

CREATE TABLE Room (
    room_id SERIAL PRIMARY KEY,
    building_id INT NOT NULL REFERENCES Building(building_id) ON DELETE CASCADE,
    room_number VARCHAR(20) NOT NULL,
    room_name VARCHAR(100) NOT NULL,
    security_level INT CHECK (security_level BETWEEN 1 AND 5),
    UNIQUE(building_id, room_number)
);

CREATE TABLE AccessCard (
    card_id INT PRIMARY KEY,
    person_id INT NOT NULL REFERENCES Person(person_id) ON DELETE CASCADE,
    clearance_level INT CHECK (clearance_level BETWEEN 1 AND 5),
    issued_date DATE NOT NULL,
    status VARCHAR(30) NOT NULL CHECK (status IN ('ACTIVE', 'SUSPENDED', 'REVOKED', 'REPORTED_LOST', 'EXPIRED'))
);

CREATE TABLE AccessLog (
    log_id SERIAL PRIMARY KEY,
    card_id INT NOT NULL REFERENCES AccessCard(card_id),
    room_id INT NOT NULL REFERENCES Room(room_id),
    entry_time TIME NOT NULL,
    exit_time TIME,
    action VARCHAR(50) NOT NULL CHECK (action IN ('ENTRY_GRANTED', 'ENTRY_DENIED', 'EXIT_RECORDED', 'DOOR_HELD_OPEN'))
);

CREATE TABLE Camera (
    camera_id SERIAL PRIMARY KEY,
    room_id INT NOT NULL REFERENCES Room(room_id) ON DELETE CASCADE,
    camera_code VARCHAR(30) NOT NULL UNIQUE,
    model VARCHAR(100) NOT NULL,
    status VARCHAR(30) NOT NULL CHECK (status IN ('ONLINE', 'OFFLINE', 'MAINTENANCE', 'DEGRADED'))
);

CREATE TABLE CameraLog (
    camera_log_id SERIAL PRIMARY KEY,
    camera_id INT NOT NULL REFERENCES Camera(camera_id) ON DELETE CASCADE,
    timestamp TIME NOT NULL,
    event_type VARCHAR(50) NOT NULL,
    description TEXT NOT NULL
);

CREATE TABLE Vehicle (
    vehicle_id SERIAL PRIMARY KEY,
    person_id INT NOT NULL REFERENCES Person(person_id) ON DELETE CASCADE,
    registration_number VARCHAR(30) NOT NULL UNIQUE,
    make_model VARCHAR(100) NOT NULL,
    color VARCHAR(30) NOT NULL
);

CREATE TABLE VehicleLog (
    vehicle_log_id SERIAL PRIMARY KEY,
    vehicle_id INT NOT NULL REFERENCES Vehicle(vehicle_id) ON DELETE CASCADE,
    gate_id VARCHAR(50) NOT NULL,
    timestamp TIME NOT NULL,
    direction VARCHAR(10) NOT NULL CHECK (direction IN ('ENTRY', 'EXIT'))
);

CREATE TABLE InventoryItem (
    item_id SERIAL PRIMARY KEY,
    item_name VARCHAR(150) NOT NULL,
    serial_no VARCHAR(50) NOT NULL UNIQUE,
    category VARCHAR(50) NOT NULL,
    room_id INT NOT NULL REFERENCES Room(room_id),
    status VARCHAR(50) NOT NULL
);

CREATE TABLE InventoryTransaction (
    transaction_id SERIAL PRIMARY KEY,
    item_id INT NOT NULL REFERENCES InventoryItem(item_id),
    performed_by INT NOT NULL REFERENCES Person(person_id),
    timestamp TIME NOT NULL,
    action VARCHAR(50) NOT NULL,
    old_location VARCHAR(100) NOT NULL,
    new_location VARCHAR(100) NOT NULL,
    notes TEXT
);

CREATE TABLE Message (
    message_id SERIAL PRIMARY KEY,
    sender_id INT NOT NULL REFERENCES Person(person_id),
    receiver_id INT NOT NULL REFERENCES Person(person_id),
    timestamp TIME NOT NULL,
    message_text TEXT NOT NULL,
    is_encrypted BOOLEAN DEFAULT FALSE
);

CREATE TABLE Incident (
    incident_id SERIAL PRIMARY KEY,
    incident_code VARCHAR(50) NOT NULL UNIQUE,
    incident_type VARCHAR(100) NOT NULL,
    location_id INT NOT NULL REFERENCES Room(room_id),
    reported_at TIME NOT NULL,
    description TEXT NOT NULL,
    status VARCHAR(30) NOT NULL
);

CREATE TABLE AuditLog (
    audit_id SERIAL PRIMARY KEY,
    user_name VARCHAR(50) NOT NULL,
    timestamp TIME NOT NULL,
    operation VARCHAR(20) NOT NULL,
    table_name VARCHAR(50) NOT NULL,
    record_id INT NOT NULL,
    old_value TEXT,
    new_value TEXT
);

CREATE TABLE Evidence (
    evidence_id SERIAL PRIMARY KEY,
    incident_id INT NOT NULL REFERENCES Incident(incident_id),
    evidence_type VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    discovered_at TIME NOT NULL,
    room_id INT REFERENCES Room(room_id)
);

-- Indices
CREATE INDEX idx_pg_accesslog_card_time ON AccessLog(card_id, entry_time);
CREATE INDEX idx_pg_accesslog_room_time ON AccessLog(room_id, entry_time);
CREATE INDEX idx_pg_cameralog_time ON CameraLog(camera_id, timestamp);
CREATE INDEX idx_pg_vehiclelog_time ON VehicleLog(vehicle_id, timestamp);
CREATE INDEX idx_pg_auditlog_table ON AuditLog(table_name, timestamp);
