-- =====================================================================
-- SQL DETECTIVE — DBMS LAB SYLLABUS DEMONSTRATION SCRIPT
-- Demonstrating Practical Curriculum Topics with Live Relational Code
-- =====================================================================

-- ---------------------------------------------------------------------
-- 1. DATA DEFINITION LANGUAGE (DDL) & CONSTRAINTS
-- Primary Keys, Foreign Keys, CHECK constraints, AUTOINCREMENT, DEFAULT
-- ---------------------------------------------------------------------

-- View table constraints in SQLite:
PRAGMA table_info(AccessLog);
PRAGMA foreign_key_list(AccessLog);

-- ---------------------------------------------------------------------
-- 2. BASIC DQL (Data Query Language)
-- SELECT, WHERE, ORDER BY, LIMIT, DISTINCT
-- ---------------------------------------------------------------------

-- Retrieve all active security personnel ordered by badge number
SELECT DISTINCT name, role, phone_number
FROM Person
WHERE role = 'Security'
ORDER BY name ASC
LIMIT 5;

-- ---------------------------------------------------------------------
-- 3. RELATIONAL JOINS (INNER, LEFT OUTER, MULTI-TABLE)
-- ---------------------------------------------------------------------

-- INNER JOIN: Match every employee with their department
SELECT 
    p.name,
    e.clearance_level,
    d.department_name,
    d.budget
FROM Employee e
INNER JOIN Person p ON e.person_id = p.person_id
INNER JOIN Department d ON p.department_id = d.department_id;

-- LEFT OUTER JOIN: List all persons and any registered vehicles (including those with 0 cars)
SELECT 
    p.name,
    p.role,
    v.registration_number,
    v.make_model
FROM Person p
LEFT OUTER JOIN Vehicle v ON p.person_id = v.person_id;

-- ---------------------------------------------------------------------
-- 4. AGGREGATE FUNCTIONS & GROUP BY / HAVING
-- COUNT, SUM, AVG, MIN, MAX
-- ---------------------------------------------------------------------

-- Group swipe activity by Room and filter high-traffic rooms using HAVING
SELECT 
    r.room_number,
    r.room_name,
    COUNT(al.log_id) AS total_swipes,
    MIN(al.entry_time) AS first_entry,
    MAX(al.entry_time) AS last_entry
FROM Room r
JOIN AccessLog al ON r.room_id = al.room_id
GROUP BY r.room_number, r.room_name
HAVING COUNT(al.log_id) >= 2
ORDER BY total_swipes DESC;

-- Departmental budget analytics
SELECT 
    d.department_name,
    COUNT(p.person_id) AS staff_count,
    ROUND(AVG(e.salary), 2) AS average_salary,
    MAX(e.salary) AS peak_salary
FROM Department d
JOIN Person p ON d.department_id = p.department_id
JOIN Employee e ON p.person_id = e.person_id
GROUP BY d.department_name;

-- ---------------------------------------------------------------------
-- 5. SUBQUERIES (NESTED & CORRELATED)
-- ---------------------------------------------------------------------

-- Non-correlated Subquery: Find employees whose salary exceeds the company average
SELECT p.name, e.salary
FROM Employee e
JOIN Person p ON e.person_id = p.person_id
WHERE e.salary > (SELECT AVG(salary) FROM Employee);

-- Correlated Subquery: Find personnel who have never swiped an access card
SELECT p.name, p.role
FROM Person p
WHERE NOT EXISTS (
    SELECT 1 
    FROM AccessCard ac 
    JOIN AccessLog al ON ac.card_id = al.card_id 
    WHERE ac.person_id = p.person_id
);

-- Subquery with IN: Identify persons driving charcoal or black vehicles
SELECT name, role 
FROM Person 
WHERE person_id IN (
    SELECT person_id 
    FROM Vehicle 
    WHERE color IN ('Charcoal Grey', 'Matte Black')
);

-- ---------------------------------------------------------------------
-- 6. COMMON TABLE EXPRESSIONS (CTEs - WITH Clause)
-- ---------------------------------------------------------------------

WITH SuspiciousCardUsage AS (
    SELECT 
        card_id,
        COUNT(*) AS badge_swipes
    FROM AccessLog
    WHERE entry_time BETWEEN '23:30:00' AND '23:59:00'
    GROUP BY card_id
),
CardOwners AS (
    SELECT 
        ac.card_id,
        p.name,
        p.role
    FROM AccessCard ac
    JOIN Person p ON ac.person_id = p.person_id
)
SELECT 
    co.name,
    co.role,
    scu.card_id,
    scu.badge_swipes
FROM SuspiciousCardUsage scu
JOIN CardOwners co ON scu.card_id = co.card_id
ORDER BY scu.badge_swipes DESC;

-- ---------------------------------------------------------------------
-- 7. DATABASE VIEWS
-- Creating virtual tables for abstraction and reporting
-- ---------------------------------------------------------------------

-- Inspect pre-created forensic dashboard view:
SELECT * FROM v_suspicious_activity;
SELECT * FROM v_security_dashboard;
SELECT * FROM v_tampered_records;

-- ---------------------------------------------------------------------
-- 8. DATABASE INDEXING & QUERY OPTIMIZATION
-- Demonstrating B-Tree indexes and EXPLAIN QUERY PLAN
-- ---------------------------------------------------------------------

-- Show index execution path for indexed lookup:
EXPLAIN QUERY PLAN
SELECT * FROM AccessLog 
WHERE card_id = 104 AND entry_time = '23:44:00';

-- ---------------------------------------------------------------------
-- 9. ACTIVE TRIGGERS (Automated Audit Trails)
-- ---------------------------------------------------------------------

-- Demonstrating trg_audit_inventory_update:
-- Updating an inventory item will automatically trigger an audit insertion!
-- SELECT * FROM AuditLog WHERE table_name = 'InventoryItem';

-- ---------------------------------------------------------------------
-- 10. TRANSACTION MANAGEMENT & ACID PROPERTIES
-- BEGIN, SAVEPOINT, ROLLBACK, COMMIT
-- ---------------------------------------------------------------------

-- Example transaction demonstration:
BEGIN TRANSACTION;

-- Simulate investigation note addition
SAVEPOINT SP1;
INSERT INTO UnlockedClue (clue_id, title, description, query_trigger)
VALUES ('TEMP-99', 'Temporary Investigator Note', 'Testing transaction rollback', 'TEST');

-- Check insertion
SELECT * FROM UnlockedClue WHERE clue_id = 'TEMP-99';

-- Rollback to savepoint (demonstrating atomicity)
ROLLBACK TO SP1;

-- Verify rollback removed the temporary note
SELECT * FROM UnlockedClue WHERE clue_id = 'TEMP-99';

COMMIT;
