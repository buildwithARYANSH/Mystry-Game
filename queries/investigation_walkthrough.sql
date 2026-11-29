-- =====================================================================
-- SQL DETECTIVE — INVESTIGATION WALKTHROUGH QUERIES (25+ Queries)
-- CASE #047: PROJECT NIGHTFALL (THE STOLEN PROTOTYPE)
-- =====================================================================

-- =====================================================================
-- STAGE 1: ESTABLISH THE INCIDENT TIMELINE
-- Objective: Filter access badge activity around the theft window (23:35 - 23:55).
-- =====================================================================

-- Query 1.1: View all badge swipes during the incident window
SELECT 
    log_id,
    card_id,
    room_id,
    entry_time,
    exit_time,
    action
FROM AccessLog
WHERE entry_time BETWEEN '23:35:00' AND '23:55:00'
ORDER BY entry_time ASC;

-- Query 1.2: Check total swipes per room in that critical window
SELECT 
    room_id,
    COUNT(*) AS swipe_count
FROM AccessLog
WHERE entry_time BETWEEN '23:35:00' AND '23:55:00'
GROUP BY room_id;

-- =====================================================================
-- STAGE 2: IDENTIFY PERSONNEL & SUSPECT POOL
-- Objective: Map card numbers to human identities and check who had access.
-- =====================================================================

-- Query 2.1: Who owns Card #104 (the card seen swiping into Storage)?
SELECT 
    p.person_id,
    p.name,
    p.age,
    p.role,
    d.department_name,
    ac.card_id,
    ac.clearance_level,
    ac.status
FROM Person p
JOIN AccessCard ac ON p.person_id = ac.person_id
LEFT JOIN Department d ON p.department_id = d.department_id
WHERE ac.card_id = 104;

-- Query 2.2: Find distinct individuals who accessed Research Lab 302 or Storage 105
SELECT DISTINCT 
    p.name,
    p.role,
    r.room_number,
    r.room_name,
    al.entry_time
FROM AccessLog al
JOIN AccessCard ac ON al.card_id = ac.card_id
JOIN Person p ON ac.person_id = p.person_id
JOIN Room r ON al.room_id = r.room_id
WHERE al.room_id IN (302, 105)
  AND al.entry_time BETWEEN '23:30:00' AND '23:55:00'
ORDER BY al.entry_time;

-- Query 2.3: List active security guards on duty during the night shift
SELECT 
    p.name,
    sg.badge_number,
    sg.assigned_zone,
    sg.shift_start,
    sg.shift_end
FROM SecurityGuard sg
JOIN Person p ON sg.person_id = p.person_id
WHERE '23:45:00' BETWEEN sg.shift_start AND '23:59:59'
   OR '23:45:00' BETWEEN '00:00:00' AND sg.shift_end;

-- =====================================================================
-- STAGE 3: SPOT THE CONTRADICTION (THE ALIBI PARADOX)
-- Objective: Cross-reference physical door logs with campus vehicle gates.
-- =====================================================================

-- Query 3.1: Check vehicle movements through perimeter gates near incident time
SELECT 
    vl.vehicle_log_id,
    p.name AS owner_name,
    v.registration_number,
    v.make_model,
    vl.gate_id,
    vl.timestamp,
    vl.direction
FROM VehicleLog vl
JOIN Vehicle v ON vl.vehicle_id = v.vehicle_id
JOIN Person p ON v.person_id = p.person_id
WHERE vl.timestamp BETWEEN '23:00:00' AND '23:59:00'
ORDER BY vl.timestamp ASC;

-- Query 3.2: Verify Arjun Mehra's vehicle status at the exact moment his card was used
-- Note: Card #104 swiped at 23:44:00. But Arjun's car exited at 23:42:00!
SELECT 
    p.name,
    v.registration_number,
    vl.direction,
    vl.timestamp AS gate_exit_time
FROM Person p
JOIN Vehicle v ON p.person_id = v.person_id
JOIN VehicleLog vl ON v.vehicle_id = vl.vehicle_id
WHERE p.person_id = 2;

-- Query 3.3: Direct relational comparison showing impossible physical presence
SELECT 
    p.name,
    al.entry_time AS card_swiped_inside_storage,
    vl.timestamp AS driver_exited_campus_gate
FROM AccessLog al
JOIN AccessCard ac ON al.card_id = ac.card_id
JOIN Person p ON ac.person_id = p.person_id
JOIN Vehicle v ON p.person_id = v.person_id
JOIN VehicleLog vl ON v.vehicle_id = vl.vehicle_id
WHERE al.card_id = 104 
  AND al.room_id = 105 
  AND al.entry_time = '23:44:00'
  AND vl.direction = 'EXIT';

-- =====================================================================
-- STAGE 4: INVESTIGATE CARD PHYSICAL POSSESSION & KEY VAULT
-- Objective: Determine where Card #104 was kept before the theft.
-- =====================================================================

-- Query 4.1: Examine swipe history for Locker Room (LCK-101) where badges are deposited
SELECT 
    al.log_id,
    p.name,
    p.role,
    al.card_id,
    al.entry_time,
    al.exit_time
FROM AccessLog al
JOIN AccessCard ac ON al.card_id = ac.card_id
JOIN Person p ON ac.person_id = p.person_id
WHERE al.room_id = 101 -- Security Locker Room
ORDER BY al.entry_time DESC;

-- Query 4.2: Check all cards associated with Security Personnel
SELECT 
    p.name,
    sg.badge_number,
    ac.card_id,
    ac.clearance_level
FROM SecurityGuard sg
JOIN Person p ON sg.person_id = p.person_id
JOIN AccessCard ac ON p.person_id = ac.person_id;

-- =====================================================================
-- STAGE 5: SURVEILLANCE FEED & CCTV ANOMALIES
-- Objective: Detect hardware sabotage or deliberate blind spots.
-- =====================================================================

-- Query 5.1: List all CCTV cameras and their operational statuses
SELECT 
    c.camera_id,
    c.camera_code,
    r.room_number,
    r.room_name,
    c.model,
    c.status
FROM Camera c
JOIN Room r ON c.room_id = r.room_id;

-- Query 5.2: Query CameraLog around incident window (23:40 - 23:50)
SELECT 
    cl.camera_log_id,
    c.camera_code,
    cl.timestamp,
    cl.event_type,
    cl.description
FROM CameraLog cl
JOIN Camera c ON cl.camera_id = c.camera_id
WHERE cl.timestamp BETWEEN '23:40:00' AND '23:50:00'
ORDER BY cl.timestamp ASC;

-- Query 5.3: Identify exact duration of the Camera 04 blackout in Storage
SELECT 
    c.camera_code,
    MIN(CASE WHEN cl.event_type = 'CONNECTION_LOST' THEN cl.timestamp END) AS drop_time,
    MAX(CASE WHEN cl.event_type = 'CONNECTION_RESTORED' THEN cl.timestamp END) AS restored_time
FROM CameraLog cl
JOIN Camera c ON cl.camera_id = c.camera_id
WHERE c.camera_id = 4;

-- =====================================================================
-- STAGE 6: DATABASE TAMPERING & AUDIT TRAIL
-- Objective: Discover forged records and unauthorized modifications.
-- =====================================================================

-- Query 6.1: Query the trigger-fed AuditLog for recent updates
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
WHERE table_name = 'InventoryItem'
ORDER BY timestamp ASC;

-- Query 6.2: View official inventory status of the missing prototype
SELECT 
    item_id,
    item_name,
    serial_no,
    category,
    room_id,
    status
FROM InventoryItem
WHERE item_name LIKE '%Prototype%' OR serial_no LIKE '%QX-17%';

-- Query 6.3: Check inventory transactions recorded for the prototype
SELECT 
    it.transaction_id,
    ii.item_name,
    p.name AS recorded_by,
    it.timestamp,
    it.action,
    it.old_location,
    it.new_location,
    it.notes
FROM InventoryTransaction it
JOIN InventoryItem ii ON it.item_id = ii.item_id
JOIN Person p ON it.performed_by = p.person_id
WHERE ii.item_id = 901;

-- =====================================================================
-- STAGE 7: TELECOMMUNICATIONS & THE BIG MULTI-TABLE JOIN
-- Objective: Unmask the conspiracy and verify all proof points.
-- =====================================================================

-- Query 7.1: Inspect encrypted messages sent on campus
SELECT 
    m.message_id,
    s.name AS sender,
    s.role AS sender_role,
    r.name AS receiver,
    r.role AS receiver_role,
    m.timestamp,
    m.message_text
FROM Message m
JOIN Person s ON m.sender_id = s.person_id
JOIN Person r ON m.receiver_id = r.person_id
WHERE m.is_encrypted = 1
ORDER BY m.timestamp ASC;

-- Query 7.2: Intercept unencrypted messages between researchers (Arjun & Priya)
SELECT 
    m.message_id,
    s.name AS sender,
    r.name AS receiver,
    m.timestamp,
    m.message_text
FROM Message m
JOIN Person s ON m.sender_id = s.person_id
JOIN Person r ON m.receiver_id = r.person_id
WHERE s.name IN ('Arjun Mehra', 'Priya Shah')
ORDER BY m.timestamp ASC;

-- Query 7.3: THE BIG MULTI-TABLE FORENSIC JOIN
-- Unites Person, SecurityGuard, AccessLog, Message, AuditLog, and Evidence
SELECT DISTINCT
    p.name AS prime_suspect,
    sg.badge_number,
    sg.assigned_zone,
    al_locker.entry_time AS locker_access_time,
    cl_blackout.timestamp AS cctv_blackout_time,
    audit.timestamp AS db_tamper_time,
    ev.description AS hidden_stash_location
FROM Person p
JOIN SecurityGuard sg ON p.person_id = sg.person_id
JOIN AccessCard ac ON p.person_id = ac.person_id
JOIN AccessLog al_locker ON al_locker.room_id = 101 AND al_locker.card_id = ac.card_id
JOIN CameraLog cl_blackout ON cl_blackout.event_type = 'CONNECTION_LOST'
JOIN AuditLog audit ON audit.operation = 'UPDATE' AND audit.table_name = 'InventoryItem'
JOIN Evidence ev ON ev.evidence_type = 'PHYSICAL' AND ev.description LIKE '%HVAC%'
WHERE p.name = 'Rohit Verma';

-- Query 7.4: Recover physical evidence from the incident scene
SELECT 
    evidence_id,
    evidence_type,
    description,
    discovered_at,
    room_id
FROM Evidence
ORDER BY discovered_at ASC;
