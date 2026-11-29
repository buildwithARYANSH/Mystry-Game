# The Ultimate 5-Minute Lab Presentation Script

*Designed for maximum impact in DBMS Lab viva and evaluations.*

---

## Presentation Strategy: The Forensic Hook

Do NOT start by reciting table names or login forms.
Open your terminal:
```bash
python detective.py
```
(or `python detective.py --demo` for an automated sequence)

---

## Timed Step-by-Step Spoken Script

### [00:00 - 00:30] — The Hook
> **Student:** *"Good morning Sir/Ma'am. In conventional database projects, databases are treated as passive storage containers with simple CRUD forms. In our project, **SQL Detective**, we designed a relational database where you don't just retrieve information—**you use SQL as a forensic investigation tool to solve a grand larceny crime**."*

---

### [00:30 - 01:00] — The Incident Briefing
*(Point to the Terminal opening screen)*
> **Student:** *"Here is Case #047: Project Nightfall. At 23:47, Quantum Prototype X-17 vanished from secured Research Lab 302. Only authorized staff were in the facility, and security claims nobody left. To uncover the truth, we must establish a timeline of movements."*

---

### [01:00 - 02:00] — Stage 1 & 2: Establishing the Timeline
*(Type into terminal)*
```sql
SELECT * FROM AccessLog 
WHERE entry_time BETWEEN '23:35:00' AND '23:55:00' 
ORDER BY entry_time;
```
> **Student:** *"Notice this anomaly: at 23:44:00, right around the time of the theft, Card #104 badged into Storage Room STR-105. Who owns Card #104? We execute an INNER JOIN:"*

```sql
SELECT p.name, p.role, ac.card_id 
FROM Person p 
JOIN AccessCard ac ON p.person_id = ac.person_id 
WHERE ac.card_id = 104;
```
> **Student:** *"Card #104 belongs to Senior Engineer Arjun Mehra. He appears to be our prime suspect."*

---

### [02:00 - 03:00] — Stage 3: The Fatal Contradiction (The Relational Paradox)
> **Student:** *"Now we cross-reference this with our automated perimeter gate logs in `VehicleLog`:"*

```sql
SELECT p.name, v.registration_number, vl.gate_id, vl.timestamp, vl.direction 
FROM VehicleLog vl 
JOIN Vehicle v ON vl.vehicle_id = v.vehicle_id 
JOIN Person p ON v.person_id = p.person_id 
WHERE p.person_id = 2;
```
*(Point out the output timestamp)*
> **Student:** *"Look closely at the timestamps: Arjun Mehra's Honda Civic EXITED Campus Gate 1 at **23:42:00**. But his card swiped into the storage room at **23:44:00**. How can an access card be inside the building if the driver has already left the campus? Arjun was framed—someone stole his card!"*

---

### [03:00 - 04:00] — Stage 5 & 6: The CCTV Blackout & Database Tampering
```sql
SELECT * FROM CameraLog 
WHERE timestamp BETWEEN '23:40:00' AND '23:50:00' 
ORDER BY timestamp;
```
> **Student:** *"Surveillance camera CAM-04 in the storage room suffered a connection blackout between 23:43 and 23:46—the exact window when Card #104 was used! And whoever did this had internal access, because they even tried to falsify the database:"*

```sql
SELECT * FROM AuditLog 
WHERE table_name = 'InventoryItem';
```
> **Student:** *"Here is our active DBMS Trigger in action! At 23:52, user `admin_02` tried to modify the inventory location from Lab 302 to Storage Room. The trigger caught the old and new values in real time."*

---

### [04:00 - 04:45] — Stage 7: The Smoking Gun
```sql
SELECT m.message_id, s.name AS sender, r.name AS receiver, m.timestamp, m.message_text 
FROM Message m 
JOIN Person s ON m.sender_id = s.person_id 
JOIN Person r ON m.receiver_id = r.person_id 
WHERE m.is_encrypted = 1;
```
> **Student:** *"We intercept the encrypted traffic: Security Guard Rohit Verma messaged visitor Marcus Vance: 'Locker opened. Diversion card #104 secured... Core X-17 extracted. Stashed inside HVAC duct B-2.' Rohit had the master locker keys, stole Arjun's card, bypassed the camera, and attempted to forge the inventory!"*

---

### [04:45 - 05:30] — Accusation & Relational Rigor
*(Type `accuse` or showcase the certificate)*
> **Student:** *"We submit our accusation into the terminal. All 5 points are verified by foreign key integrity: Rohit Verma is arrested, and the prototype is recovered from HVAC Duct B-2.*
>
> *Every single 'wow' moment you just witnessed was driven directly by DBMS fundamentals: 18 tables in 3NF Normalization, Referential Integrity, Subqueries, Multi-table Joins, B-Tree Indexes, and Automated Audit Triggers."*

---

## Interactive Teacher Option ("The Challenge")
If the teacher wants to test the database:
> *"Sir, here is the console. You have five minutes. We won't reveal the culprit—type any SQL query you wish to investigate the case yourself."*
