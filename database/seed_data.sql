-- =====================================================================
-- SQL DETECTIVE — DATABASE MYSTERY GAME
-- SEED DATA: CASE #047 (PROJECT NIGHTFALL / THE MISSING PROTOTYPE)
-- =====================================================================

-- ---------------------------------------------------------------------
-- 1. DEPARTMENTS
-- ---------------------------------------------------------------------
INSERT INTO Department (department_id, department_name, building_id, budget) VALUES
(1, 'Quantum Hardware Research', 1, 4500000.0),
(2, 'Cybersecurity & Infrastructure', 1, 1800000.0),
(3, 'Facility & Campus Security', 2, 750000.0),
(4, 'Robotics & Automation', 3, 2200000.0);

-- ---------------------------------------------------------------------
-- 2. PERSONS (8 Employees + 4 Security Guards + 1 Visitor)
-- ---------------------------------------------------------------------
INSERT INTO Person (person_id, name, age, role, department_id, phone_number, email) VALUES
(1, 'Dr. Alok Nath', 54, 'Director', 1, '+91-98110-00001', 'alok.nath@nexastech.edu'),
(2, 'Arjun Mehra', 29, 'Engineer', 1, '+91-98110-00002', 'arjun.mehra@nexastech.edu'),
(3, 'Priya Shah', 31, 'Researcher', 1, '+91-98110-00003', 'priya.shah@nexastech.edu'),
(4, 'Sneha Roy', 26, 'Engineer', 1, '+91-98110-00004', 'sneha.roy@nexastech.edu'),
(5, 'Vikram Sethi', 42, 'Admin', 2, '+91-98110-00005', 'vikram.sethi@nexastech.edu'),
(6, 'Kavita Iyer', 35, 'Technician', 4, '+91-98110-00006', 'kavita.iyer@nexastech.edu'),
(7, 'Devendra Patel', 38, 'Engineer', 4, '+91-98110-00007', 'devendra.patel@nexastech.edu'),
(8, 'Tanvi Deshmukh', 28, 'Researcher', 1, '+91-98110-00008', 'tanvi.deshmukh@nexastech.edu'),
(9, 'Rohit Verma', 34, 'Security', 3, '+91-98110-00009', 'rohit.verma@nexastech.edu'),
(10, 'Ananya Rao', 27, 'Security', 3, '+91-98110-00010', 'ananya.rao@nexastech.edu'),
(11, 'Suresh Patel', 46, 'Security', 3, '+91-98110-00011', 'suresh.patel@nexastech.edu'),
(12, 'Deepak Joshi', 39, 'Security', 3, '+91-98110-00012', 'deepak.joshi@nexastech.edu'),
(13, 'Marcus Vance', 40, 'Visitor', NULL, '+1-555-019-2831', 'marcus.vance@vanguardcorp.com');

-- ---------------------------------------------------------------------
-- 3. EMPLOYEES
-- ---------------------------------------------------------------------
INSERT INTO Employee (employee_id, person_id, clearance_level, joining_date, salary) VALUES
(101, 1, 5, '2018-03-15', 250000.0),
(102, 2, 4, '2021-07-01', 110000.0),
(103, 3, 4, '2020-11-15', 125000.0),
(104, 4, 3, '2023-01-10', 85000.0),
(105, 5, 5, '2019-05-20', 140000.0),
(106, 6, 3, '2022-04-12', 78000.0),
(107, 7, 3, '2021-09-01', 95000.0),
(108, 8, 4, '2022-08-18', 105000.0);

-- ---------------------------------------------------------------------
-- 4. SECURITY GUARDS
-- ---------------------------------------------------------------------
INSERT INTO SecurityGuard (guard_id, person_id, badge_number, shift_start, shift_end, assigned_zone) VALUES
(201, 9, 'SEC-402', '20:00:00', '04:00:00', 'Advanced Research Wing & Storage'),
(202, 10, 'SEC-403', '20:00:00', '04:00:00', 'Main Gate & Perimeter'),
(203, 11, 'SEC-404', '16:00:00', '00:00:00', 'South Entrance & Parking'),
(204, 12, 'SEC-405', '00:00:00', '08:00:00', 'East Logistics Hub');

-- ---------------------------------------------------------------------
-- 5. VISITORS
-- ---------------------------------------------------------------------
INSERT INTO Visitor (visitor_id, person_id, host_id, visit_purpose, pass_issued_at, pass_expires_at) VALUES
(301, 13, 1, 'Quantum Partnership Audit', '2026-11-04 10:00:00', '2026-11-04 18:00:00');

-- ---------------------------------------------------------------------
-- 6. BUILDINGS & ROOMS
-- ---------------------------------------------------------------------
INSERT INTO Building (building_id, name, location, total_floors) VALUES
(1, 'Advanced Research Facility', 'North Campus Sector 4', 4),
(2, 'Administration & Security Hub', 'Central Campus Sector 1', 3),
(3, 'Logistics & Warehouse Annex', 'East Perimeter Sector 7', 2);

INSERT INTO Room (room_id, building_id, room_number, room_name, security_level) VALUES
(301, 1, 'LAB-301', 'Optics & Laser Lab', 3),
(302, 1, 'LAB-302', 'Quantum Research Lab (Incident Site)', 5),
(105, 1, 'STR-105', 'High-Security Component Storage', 4),
(201, 2, 'SEC-201', 'Central Security Control Room', 4),
(101, 2, 'LCK-101', 'Security Locker & Key Vault', 4),
(401, 1, 'SRV-401', 'Mainframe Server Room', 5),
(205, 3, 'LOG-205', 'Loading Dock Dispatch', 2);

-- ---------------------------------------------------------------------
-- 7. ACCESS CARDS (12 Cards)
-- ---------------------------------------------------------------------
INSERT INTO AccessCard (card_id, person_id, clearance_level, issued_date, status) VALUES
(100, 1, 5, '2020-01-01', 'ACTIVE'),
(101, 9, 4, '2022-03-10', 'ACTIVE'),    -- Rohit Verma (Guard)
(102, 5, 5, '2019-06-01', 'ACTIVE'),    -- Vikram Sethi (Admin)
(103, 10, 3, '2023-02-15', 'ACTIVE'),   -- Ananya Rao (Guard)
(104, 2, 4, '2021-07-05', 'ACTIVE'),    -- Arjun Mehra (Engineer - Confiscated/Left in locker!)
(105, 3, 4, '2020-11-20', 'ACTIVE'),    -- Priya Shah (Researcher)
(106, 4, 3, '2023-01-15', 'ACTIVE'),    -- Sneha Roy
(107, 6, 3, '2022-04-20', 'ACTIVE'),
(108, 7, 3, '2021-09-05', 'ACTIVE'),
(109, 8, 4, '2022-08-20', 'ACTIVE'),
(110, 11, 3, '2021-05-12', 'ACTIVE'),
(111, 12, 3, '2022-10-01', 'ACTIVE'),
(112, 13, 2, '2026-11-04', 'EXPIRED');

-- ---------------------------------------------------------------------
-- 8. ACCESS LOGS (Crucial Incident Timeline)
-- ---------------------------------------------------------------------
INSERT INTO AccessLog (log_id, card_id, room_id, entry_time, exit_time, action) VALUES
(501, 104, 301, '23:12:00', '23:25:00', 'ENTRY_GRANTED'),  -- Arjun in Lab 301
(502, 104, 105, '23:28:00', '23:33:00', 'ENTRY_GRANTED'),  -- Arjun in Storage
(503, 105, 105, '23:36:00', '23:38:00', 'ENTRY_GRANTED'),  -- Priya in Storage
(504, 101, 201, '23:39:00', '23:40:00', 'ENTRY_GRANTED'),  -- Rohit in Sec Control
(505, 105, 302, '23:41:00', '23:46:00', 'ENTRY_GRANTED'),  -- Priya in Lab 302
(506, 104, 105, '23:44:00', '23:45:00', 'ENTRY_GRANTED'),  -- SUSPICIOUS: Card 104 in Storage!
(507, 101, 101, '23:35:00', '23:37:00', 'ENTRY_GRANTED'),  -- Rohit in Locker room earlier!
(508, 106, 301, '22:15:00', '22:45:00', 'ENTRY_GRANTED'),
(509, 102, 401, '21:30:00', '22:00:00', 'ENTRY_GRANTED'),
(510, 103, 201, '23:00:00', '23:30:00', 'ENTRY_GRANTED');

-- ---------------------------------------------------------------------
-- 9. CAMERAS & CAMERA LOGS (6 Cameras)
-- ---------------------------------------------------------------------
INSERT INTO Camera (camera_id, room_id, camera_code, model, status) VALUES
(1, 302, 'CAM-01-LAB', 'Axis P1375 4K', 'ONLINE'),
(2, 301, 'CAM-02-OPT', 'Axis P1375 4K', 'ONLINE'),
(3, 201, 'CAM-03-SEC', 'Hikvision DS-2CD', 'ONLINE'),
(4, 105, 'CAM-04-STR', 'Bosch Flexidome IP', 'DEGRADED'), -- In Storage Room
(5, 101, 'CAM-05-LCK', 'Hikvision DS-2CD', 'ONLINE'),
(6, 205, 'CAM-06-LOG', 'Axis Q1785 PTZ', 'ONLINE');

INSERT INTO CameraLog (camera_log_id, camera_id, timestamp, event_type, description) VALUES
(601, 1, '23:41:10', 'MOTION_DETECTED', 'Priya Shah entered Lab 302 with tablet device'),
(602, 4, '23:41:30', 'MOTION_DETECTED', 'Person in dark hooded security uniform enters Storage STR-105'),
(603, 4, '23:43:00', 'CONNECTION_LOST', 'Camera feed interrupted. Hardware bypass loop triggered!'),
(604, 4, '23:46:00', 'CONNECTION_RESTORED', 'Camera feed restored. No movement detected in frame.'),
(605, 1, '23:46:20', 'MOTION_DETECTED', 'Priya Shah exits Lab 302 towards corridor'),
(606, 5, '23:35:10', 'MOTION_DETECTED', 'Guard Rohit Verma accessed Master Locker B-04');

-- ---------------------------------------------------------------------
-- 10. VEHICLES & VEHICLE LOGS
-- ---------------------------------------------------------------------
INSERT INTO Vehicle (vehicle_id, person_id, registration_number, make_model, color) VALUES
(1, 2, 'DL-09-8812', 'Honda Civic Sedan', 'Charcoal Grey'),   -- Arjun Mehra's car
(2, 3, 'HR-26-4431', 'Hyundai i20', 'Polar White'),          -- Priya Shah's car
(3, 9, 'UP-16-9011', 'Royal Enfield 350', 'Matte Black'),     -- Rohit Verma's bike
(4, 5, 'DL-03-1129', 'Toyota Corolla', 'Silver');

INSERT INTO VehicleLog (vehicle_log_id, vehicle_id, gate_id, timestamp, direction) VALUES
(701, 1, 'Gate_1_North', '20:15:00', 'ENTRY'),
(702, 2, 'Gate_1_North', '20:45:00', 'ENTRY'),
(703, 3, 'Gate_2_South', '19:50:00', 'ENTRY'),
(704, 1, 'Gate_1_North', '23:42:00', 'EXIT'),   -- KEY CONTRADICTION: Arjun left at 23:42!
(705, 2, 'Gate_1_North', '00:15:00', 'EXIT');

-- ---------------------------------------------------------------------
-- 11. INVENTORY & TRANSACTIONS
-- ---------------------------------------------------------------------
INSERT INTO InventoryItem (item_id, item_name, serial_no, category, room_id, status) VALUES
(901, 'Quantum Processing Core X-17', 'QX-17-9942', 'Prototype', 302, 'MISSING'),
(902, 'Cryogenic Coolant Assembly', 'CC-88-1029', 'Hardware', 105, 'SECURE'),
(903, 'Sub-Zero Laser Diode', 'LD-04-5512', 'Hardware', 105, 'SECURE'),
(904, 'Quantum Algorithm Hard Drive', 'QD-99-0014', 'Hardware', 302, 'SECURE'),
(905, 'Master Override Smart Key', 'SK-01-0001', 'Tool', 101, 'SECURE');

INSERT INTO InventoryTransaction (transaction_id, item_id, performed_by, timestamp, action, old_location, new_location, notes) VALUES
(801, 901, 1, '14:00:00', 'TRANSFER', 'Vault-A', 'LAB-302', 'Installed on Quantum Testbed Alpha'),
(802, 902, 4, '17:30:00', 'CHECK_IN', 'Loading Dock', 'STR-105', 'Routine replenishment'),
(803, 901, 9, '23:52:00', 'LOCATION_UPDATE', 'LAB-302', 'STR-105', 'Manual console entry by admin_02');

-- ---------------------------------------------------------------------
-- 12. AUDIT LOG (Demonstrating Tampering by admin_02)
-- ---------------------------------------------------------------------
INSERT INTO AuditLog (audit_id, user_name, timestamp, operation, table_name, record_id, old_value, new_value) VALUES
(1, 'system', '20:00:00', 'INSERT', 'AccessCard', 104, NULL, 'Status:ACTIVE'),
(2, 'admin_02', '23:52:00', 'UPDATE', 'InventoryItem', 901, 'Room:302 | Status:SECURE', 'Room:105 | Status:IN_TRANSIT'),
(3, 'admin_02', '23:53:00', 'UPDATE', 'Camera', 4, 'Status:OFFLINE', 'Status:ONLINE');

-- ---------------------------------------------------------------------
-- 13. MESSAGES (Telecommunication Clues)
-- ---------------------------------------------------------------------
INSERT INTO Message (message_id, sender_id, receiver_id, timestamp, message_text, is_encrypted) VALUES
(1001, 3, 2, '23:15:00', 'Hey Arjun, will you be in the lab late? The quantum calibration has 2% drift.', 0),
(1002, 2, 3, '23:20:00', 'No Priya, leaving now. Migraine. Left my access badge in locker B-04 because the reader was glitching.', 0),
(1003, 9, 13, '23:38:00', 'Locker opened. Diversion card #104 secured. Will trigger loop at 23:43.', 1),
(1004, 13, 9, '23:39:00', 'Understood. Buyer is waiting near East Loading Gate 3. Do not leave fingerprints.', 1),
(1005, 9, 13, '23:48:00', 'Core X-17 extracted. Stashed inside HVAC air duct B-2 until shift end. Resetting audit record now.', 1),
(1006, 5, 1, '22:00:00', 'Dr. Nath, server security patch 4.2 applied successfully.', 0);

-- ---------------------------------------------------------------------
-- 14. INCIDENT & EVIDENCE
-- ---------------------------------------------------------------------
INSERT INTO Incident (incident_id, incident_code, incident_type, location_id, reported_at, description, status) VALUES
(1, 'CASE-047', 'Grand Larceny & Prototype Espionage', 302, '23:55:00', 'Quantum Processing Core X-17 vanished from containment cradle in Lab 302 between 23:42 and 23:50.', 'INVESTIGATING');

INSERT INTO Evidence (evidence_id, incident_id, evidence_type, description, discovered_at, room_id) VALUES
(1, 1, 'PHYSICAL', 'Hair strand and smudge found on Locker B-04 handle', '00:05:00', 101),
(2, 1, 'SURVEILLANCE', 'CCTV feed dropped abruptly at 23:43 in STR-105 for exactly 180 seconds', '00:10:00', 105),
(3, 1, 'DATABASE_LOG', 'Unauthorized database UPDATE to table InventoryItem by admin_02 at 23:52', '00:15:00', 401),
(4, 1, 'DIGITAL', 'Encrypted SMS packets intercepted on Campus AP-07 between Guard Rohit and Marcus Vance', '00:20:00', 201),
(5, 1, 'PHYSICAL', 'Prototype X-17 hidden inside HVAC Duct B-2 above Storage Room ceiling', '00:30:00', 105);

-- ---------------------------------------------------------------------
-- 15. INITIAL CLUES FOR CLUE ENGINE
-- ---------------------------------------------------------------------
INSERT INTO UnlockedClue (clue_id, title, description, query_trigger) VALUES
('CLUE-00', 'Incident Briefing: Project Nightfall', 'At 23:47, Quantum Prototype X-17 disappeared from Lab 302. Only authorized staff were in the building. Security claims nobody left. Investigate access logs to build a timeline.', 'INIT');
