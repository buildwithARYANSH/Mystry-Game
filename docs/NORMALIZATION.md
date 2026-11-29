# Database Normalization Report: 1NF to 3NF Analysis

## Academic Justification for DBMS Viva Examination

A central highlight of the **SQL Detective** project is that normalization is not merely an abstract classroom exercise—it directly drives the crime investigation mechanics.

If all access, employee, vehicle, and room information were kept in a single unnormalized spreadsheet, update and deletion anomalies would make forensic reconstruction impossible.

---

## 1. Unnormalized Form (UNF) Problem

Suppose we started with an unnormalized table:

`InvestigationFlatRecord`
```
(log_id, person_name, person_role, department_name, card_id, room_number, building_name, vehicle_plate, cctv_status, entry_time)
```

### Severe Anomalies in UNF:
1. **Redundancy**: Arjun Mehra's name, role, department, and car number would be duplicated on every single badge swipe.
2. **Insertion Anomaly**: We cannot record a newly hired employee until they swipe into a physical room.
3. **Deletion Anomaly**: If we delete the access log of an incident, we accidentally erase the employee's existence or the room's existence.
4. **Update Anomaly**: If a camera model or room name changes, thousands of log records must be updated; any missed update causes data corruption.

---

## 2. First Normal Form (1NF)

### Definition:
- All column values must be atomic (no multi-valued attributes or nested arrays).
- Each record must be uniquely identifiable by a Primary Key.

### Application:
- Multi-valued phone numbers and vehicles were separated.
- Composite values (like person with vehicle) were split into separate rows with distinct atomic domains.
- Primary keys established for each entity:
  - `person_id` in `Person`
  - `card_id` in `AccessCard`
  - `room_id` in `Room`

---

## 3. Second Normal Form (2NF)

### Definition:
- Must be in 1NF.
- No non-prime attribute may depend on a proper subset of any candidate key (removal of **Partial Dependencies**).

### Application:
In access logging, a composite key could conceivably be `(card_id, room_id, entry_time)`.
However:
- The person's name depends solely on `person_id` (via `card_id`), NOT on `room_id` or `entry_time`.
- The room name and building location depend solely on `room_id`, NOT on `card_id`.

**Decomposition:**
We split the relation into distinct tables with single-attribute primary keys:
- `Person(person_id, name, age, role, department_id)`
- `AccessCard(card_id, person_id, clearance_level, status)`
- `Room(room_id, building_id, room_number, security_level)`
- `AccessLog(log_id, card_id, room_id, entry_time, exit_time, action)`

---

## 4. Third Normal Form (3NF)

### Definition:
- Must be in 2NF.
- No non-prime attribute may be transitively dependent on the primary key (removal of **Transitive Dependencies**: $X \rightarrow Y$ and $Y \rightarrow Z$ where $Z$ is non-prime).

### Concrete Example From Our Project:

#### Transitive Dependency in Room:
$$ \text{room\_id} \rightarrow \text{building\_id} \rightarrow \text{building\_name, building\_location} $$

If `building_name` and `building_location` remained in the `Room` table, updating a building's location would cause an update anomaly.
**Resolution**: We separated `Building` into its own table:
- `Building(building_id PK, name, location, total_floors)`
- `Room(room_id PK, building_id FK, room_number, security_level)`

#### Transitive Dependency in Personnel & Badge:
$$ \text{log\_id} \rightarrow \text{card\_id} \rightarrow \text{person\_id} \rightarrow \text{department\_id} \rightarrow \text{department\_name} $$

If `department_name` or `person_name` were stored inside `AccessLog`:
- A person changing departments would invalidate historical door access integrity.
**Resolution**: Normalized into the strict relational hierarchy:
```
Department
   ↓ (1:N)
 Person
   ↓ (1:N)
AccessCard
   ↓ (1:N)
AccessLog
   ↓ (N:1)
  Room
   ↓ (N:1)
Building
```

---

## 5. Viva Answer Script: "Where did you use Normalization?"

> *"Sir/Ma'am, our entire investigation depends on 3NF normalization. Because `AccessCard` is separated from `Person`, and `Vehicle` is separated from `AccessLog`, we were able to catch the killer! When Card #104 was swiped in the Storage Room at 23:44, a 3NF join with `VehicleLog` revealed that Arjun Mehra had already driven off campus at 23:42. If the data had been denormalized into a flat log, we could never have isolated the stolen card from the physical person."*
