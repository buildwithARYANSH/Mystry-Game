-- =====================================================================
-- SQL DETECTIVE — DATABASE MYSTERY GAME
-- DATABASE SCHEMA (18 Tables in 3NF Normalization)
-- Target: SQLite 3 / PostgreSQL Compatible
-- =====================================================================

PRAGMA foreign_keys = ON;

-- ---------------------------------------------------------------------
-- 1. DEPARTMENT & PERSONNEL
-- ---------------------------------------------------------------------

DROP TABLE IF EXISTS Evidence;
DROP TABLE IF EXISTS Incident;
DROP TABLE IF EXISTS Message;
DROP TABLE IF EXISTS InventoryTransaction;
DROP TABLE IF EXISTS InventoryItem;
DROP TABLE IF EXISTS VehicleLog;
DROP TABLE IF EXISTS Vehicle;
DROP TABLE IF EXISTS CameraLog;
DROP TABLE IF EXISTS Camera;
DROP TABLE IF EXISTS AccessLog;
DROP TABLE IF EXISTS AccessCard;
DROP TABLE IF EXISTS Room;
DROP TABLE IF EXISTS Building;
DROP TABLE IF EXISTS Visitor;
DROP TABLE IF EXISTS SecurityGuard;
DROP TABLE IF EXISTS Employee;
DROP TABLE IF EXISTS Person;
DROP TABLE IF EXISTS Department;
DROP TABLE IF EXISTS AuditLog;
DROP TABLE IF EXISTS UnlockedClue;

-- Table: Department
CREATE TABLE Department (
    department_id INTEGER PRIMARY KEY AUTOINCREMENT,
    department_name TEXT NOT NULL UNIQUE,
    building_id INTEGER,
    budget REAL DEFAULT 0.0
);

-- Table: Person (Supertype for all individuals on campus)
CREATE TABLE Person (
    person_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER CHECK(age >= 18 AND age <= 100),
    role TEXT NOT NULL CHECK(role IN ('Director', 'Engineer', 'Researcher', 'Security', 'Admin', 'Visitor', 'Technician')),
    department_id INTEGER,
    phone_number TEXT UNIQUE,
    email TEXT UNIQUE,
    FOREIGN KEY (department_id) REFERENCES Department(department_id) ON DELETE SET NULL
);

-- Table: Employee (Subtype of Person)
CREATE TABLE Employee (
    employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
    person_id INTEGER NOT NULL UNIQUE,
    clearance_level INTEGER CHECK(clearance_level BETWEEN 1 AND 5),
    joining_date DATE NOT NULL,
    salary REAL,
    FOREIGN KEY (person_id) REFERENCES Person(person_id) ON DELETE CASCADE
);

-- Table: SecurityGuard (Subtype of Person)
CREATE TABLE SecurityGuard (
    guard_id INTEGER PRIMARY KEY AUTOINCREMENT,
    person_id INTEGER NOT NULL UNIQUE,
    badge_number TEXT NOT NULL UNIQUE,
    shift_start TIME NOT NULL,
    shift_end TIME NOT NULL,
    assigned_zone TEXT NOT NULL,
    FOREIGN KEY (person_id) REFERENCES Person(person_id) ON DELETE CASCADE
);

-- Table: Visitor (Subtype of Person)
CREATE TABLE Visitor (
    visitor_id INTEGER PRIMARY KEY AUTOINCREMENT,
    person_id INTEGER NOT NULL UNIQUE,
    host_id INTEGER,
    visit_purpose TEXT NOT NULL,
    pass_issued_at DATETIME NOT NULL,
    pass_expires_at DATETIME NOT NULL,
    FOREIGN KEY (person_id) REFERENCES Person(person_id) ON DELETE CASCADE,
    FOREIGN KEY (host_id) REFERENCES Person(person_id) ON DELETE SET NULL
);

-- ---------------------------------------------------------------------
-- 2. FACILITY & HARDWARE INFRASTRUCTURE
-- ---------------------------------------------------------------------

-- Table: Building
CREATE TABLE Building (
    building_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    location TEXT NOT NULL,
    total_floors INTEGER DEFAULT 4
);

-- Table: Room
CREATE TABLE Room (
    room_id INTEGER PRIMARY KEY AUTOINCREMENT,
    building_id INTEGER NOT NULL,
    room_number TEXT NOT NULL,
    room_name TEXT NOT NULL,
    security_level INTEGER CHECK(security_level BETWEEN 1 AND 5),
    FOREIGN KEY (building_id) REFERENCES Building(building_id) ON DELETE CASCADE,
    UNIQUE(building_id, room_number)
);

-- Table: AccessCard
CREATE TABLE AccessCard (
    card_id INTEGER PRIMARY KEY,
    person_id INTEGER NOT NULL,
    clearance_level INTEGER CHECK(clearance_level BETWEEN 1 AND 5),
    issued_date DATE NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('ACTIVE', 'SUSPENDED', 'REVOKED', 'REPORTED_LOST', 'EXPIRED')),
    FOREIGN KEY (person_id) REFERENCES Person(person_id) ON DELETE CASCADE
);

-- Table: AccessLog (Physical door badge swipes)
CREATE TABLE AccessLog (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    card_id INTEGER NOT NULL,
    room_id INTEGER NOT NULL,
    entry_time TIME NOT NULL,
    exit_time TIME,
    action TEXT NOT NULL CHECK(action IN ('ENTRY_GRANTED', 'ENTRY_DENIED', 'EXIT_RECORDED', 'DOOR_HELD_OPEN')),
    FOREIGN KEY (card_id) REFERENCES AccessCard(card_id),
    FOREIGN KEY (room_id) REFERENCES Room(room_id)
);

-- Table: Camera
CREATE TABLE Camera (
    camera_id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_id INTEGER NOT NULL,
    camera_code TEXT NOT NULL UNIQUE,
    model TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('ONLINE', 'OFFLINE', 'MAINTENANCE', 'DEGRADED')),
    FOREIGN KEY (room_id) REFERENCES Room(room_id) ON DELETE CASCADE
);

-- Table: CameraLog
CREATE TABLE CameraLog (
    camera_log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    camera_id INTEGER NOT NULL,
    timestamp TIME NOT NULL,
    event_type TEXT NOT NULL CHECK(event_type IN ('MOTION_DETECTED', 'STATUS_CHANGE', 'FACE_RECOGNIZED', 'ANOMALY', 'CONNECTION_LOST', 'CONNECTION_RESTORED')),
    description TEXT NOT NULL,
    FOREIGN KEY (camera_id) REFERENCES Camera(camera_id) ON DELETE CASCADE
);

-- Table: Vehicle
CREATE TABLE Vehicle (
    vehicle_id INTEGER PRIMARY KEY AUTOINCREMENT,
    person_id INTEGER NOT NULL,
    registration_number TEXT NOT NULL UNIQUE,
    make_model TEXT NOT NULL,
    color TEXT NOT NULL,
    FOREIGN KEY (person_id) REFERENCES Person(person_id) ON DELETE CASCADE
);

-- Table: VehicleLog (Campus gate checkpoints)
CREATE TABLE VehicleLog (
    vehicle_log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id INTEGER NOT NULL,
    gate_id TEXT NOT NULL CHECK(gate_id IN ('Gate_1_North', 'Gate_2_South', 'Gate_3_Loading')),
    timestamp TIME NOT NULL,
    direction TEXT NOT NULL CHECK(direction IN ('ENTRY', 'EXIT')),
    FOREIGN KEY (vehicle_id) REFERENCES Vehicle(vehicle_id) ON DELETE CASCADE
);

-- ---------------------------------------------------------------------
-- 3. INVENTORY & COMMUNICATIONS
-- ---------------------------------------------------------------------

-- Table: InventoryItem
CREATE TABLE InventoryItem (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_name TEXT NOT NULL,
    serial_no TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL CHECK(category IN ('Prototype', 'Hardware', 'Document', 'Chemical', 'Tool')),
    room_id INTEGER NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('SECURE', 'CHECKED_OUT', 'IN_TRANSIT', 'MISSING', 'COMPROMISED')),
    FOREIGN KEY (room_id) REFERENCES Room(room_id)
);

-- Table: InventoryTransaction
CREATE TABLE InventoryTransaction (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL,
    performed_by INTEGER NOT NULL,
    timestamp TIME NOT NULL,
    action TEXT NOT NULL CHECK(action IN ('TRANSFER', 'CHECK_OUT', 'CHECK_IN', 'INSPECTION', 'LOCATION_UPDATE')),
    old_location TEXT NOT NULL,
    new_location TEXT NOT NULL,
    notes TEXT,
    FOREIGN KEY (item_id) REFERENCES InventoryItem(item_id),
    FOREIGN KEY (performed_by) REFERENCES Person(person_id)
);

-- Table: Message (Internal communication logs)
CREATE TABLE Message (
    message_id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender_id INTEGER NOT NULL,
    receiver_id INTEGER NOT NULL,
    timestamp TIME NOT NULL,
    message_text TEXT NOT NULL,
    is_encrypted BOOLEAN DEFAULT 0,
    FOREIGN KEY (sender_id) REFERENCES Person(person_id),
    FOREIGN KEY (receiver_id) REFERENCES Person(person_id)
);

-- ---------------------------------------------------------------------
-- 4. FORENSIC AUDITING & CASE MANAGEMENT
-- ---------------------------------------------------------------------

-- Table: Incident
CREATE TABLE Incident (
    incident_id INTEGER PRIMARY KEY AUTOINCREMENT,
    incident_code TEXT NOT NULL UNIQUE,
    incident_type TEXT NOT NULL,
    location_id INTEGER NOT NULL,
    reported_at TIME NOT NULL,
    description TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('OPEN', 'INVESTIGATING', 'SOLVED', 'CLOSED')),
    FOREIGN KEY (location_id) REFERENCES Room(room_id)
);

-- Table: AuditLog (Tracks database tampering, trigger-fed)
CREATE TABLE AuditLog (
    audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_name TEXT NOT NULL,
    timestamp TIME NOT NULL,
    operation TEXT NOT NULL CHECK(operation IN ('INSERT', 'UPDATE', 'DELETE')),
    table_name TEXT NOT NULL,
    record_id INTEGER NOT NULL,
    old_value TEXT,
    new_value TEXT
);

-- Table: Evidence (Recovered forensic artifacts)
CREATE TABLE Evidence (
    evidence_id INTEGER PRIMARY KEY AUTOINCREMENT,
    incident_id INTEGER NOT NULL,
    evidence_type TEXT NOT NULL CHECK(evidence_type IN ('PHYSICAL', 'DIGITAL', 'TESTIMONY', 'DATABASE_LOG', 'SURVEILLANCE')),
    description TEXT NOT NULL,
    discovered_at TIME NOT NULL,
    room_id INTEGER,
    FOREIGN KEY (incident_id) REFERENCES Incident(incident_id),
    FOREIGN KEY (room_id) REFERENCES Room(room_id)
);

-- Table: UnlockedClue (State engine table for unlocked clues)
CREATE TABLE UnlockedClue (
    clue_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    query_trigger TEXT
);

-- ---------------------------------------------------------------------
-- 5. INDEXES (Demonstrates Performance & Query Optimization)
-- ---------------------------------------------------------------------

CREATE INDEX idx_accesslog_card_time ON AccessLog(card_id, entry_time);
CREATE INDEX idx_accesslog_room_time ON AccessLog(room_id, entry_time);
CREATE INDEX idx_cameralog_time ON CameraLog(camera_id, timestamp);
CREATE INDEX idx_vehiclelog_time ON VehicleLog(vehicle_id, timestamp);
CREATE INDEX idx_auditlog_table ON AuditLog(table_name, timestamp);
CREATE INDEX idx_message_time ON Message(timestamp);

-- ---------------------------------------------------------------------
-- 6. VIEWS (Demonstrates Abstract Forensic Dashboards)
-- ---------------------------------------------------------------------

-- View: Suspicious Activity Overview (Combines logs around incident window)
CREATE VIEW v_suspicious_activity AS
SELECT 
    al.log_id,
    p.name AS person_name,
    p.role,
    al.card_id,
    r.room_number,
    r.room_name,
    al.entry_time,
    al.exit_time,
    al.action
FROM AccessLog al
JOIN AccessCard ac ON al.card_id = ac.card_id
JOIN Person p ON ac.person_id = p.person_id
JOIN Room r ON al.room_id = r.room_id
WHERE al.entry_time BETWEEN '23:30:00' AND '23:59:00';

-- View: Security Presence Dashboard
CREATE VIEW v_security_dashboard AS
SELECT 
    p.name,
    sg.badge_number,
    sg.assigned_zone,
    sg.shift_start,
    sg.shift_end,
    COUNT(al.log_id) AS total_swipes
FROM SecurityGuard sg
JOIN Person p ON sg.person_id = p.person_id
LEFT JOIN AccessCard ac ON p.person_id = ac.person_id
LEFT JOIN AccessLog al ON ac.card_id = al.card_id
GROUP BY p.name, sg.badge_number, sg.assigned_zone, sg.shift_start, sg.shift_end;

-- View: Tampered Inventory Audit Trail
CREATE VIEW v_tampered_records AS
SELECT 
    audit_id,
    user_name,
    timestamp,
    operation,
    table_name,
    record_id,
    old_value,
    new_value
FROM AuditLog
WHERE table_name = 'InventoryItem';

-- ---------------------------------------------------------------------
-- 7. TRIGGERS (Demonstrates Active Database Automation & Audit Logging)
-- ---------------------------------------------------------------------

-- Trigger: Automatically logs any update to InventoryItem into the AuditLog
CREATE TRIGGER trg_audit_inventory_update
AFTER UPDATE ON InventoryItem
BEGIN
    INSERT INTO AuditLog (
        user_name,
        timestamp,
        operation,
        table_name,
        record_id,
        old_value,
        new_value
    )
    VALUES (
        'admin_02',
        strftime('%H:%M:%S', 'now'),
        'UPDATE',
        'InventoryItem',
        OLD.item_id,
        'Room:' || OLD.room_id || ' | Status:' || OLD.status,
        'Room:' || NEW.room_id || ' | Status:' || NEW.status
    );
END;

-- Trigger: Prevents deleting critical physical evidence while case is OPEN
CREATE TRIGGER trg_protect_evidence
BEFORE DELETE ON Evidence
BEGIN
    SELECT RAISE(ABORT, 'DBMS SECURITY ALERT: Evidence deletion prohibited while Incident is OPEN!');
END;
