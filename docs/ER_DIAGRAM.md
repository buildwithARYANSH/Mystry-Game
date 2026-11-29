# Entity-Relationship (ER) Model & Architecture

## System Overview
The **SQL Detective** relational schema models an advanced institutional research campus and physical forensic surveillance environment. The schema consists of 18 entities normalized to **Third Normal Form (3NF)**.

---

## Mermaid Entity-Relationship Diagram

```mermaid
erDiagram
    DEPARTMENT ||--o{ PERSON : "employs"
    DEPARTMENT ||--o{ BUILDING : "located_in"
    PERSON ||--o| EMPLOYEE : "is_a"
    PERSON ||--o| SECURITY_GUARD : "is_a"
    PERSON ||--o| VISITOR : "is_a"
    PERSON ||--o{ ACCESS_CARD : "holds"
    PERSON ||--o{ VEHICLE : "registers"
    PERSON ||--o{ MESSAGE : "sends_or_receives"
    PERSON ||--o{ INVENTORY_TRANSACTION : "executes"
    BUILDING ||--o{ ROOM : "contains"
    ROOM ||--o{ CAMERA : "monitored_by"
    ROOM ||--o{ INVENTORY_ITEM : "stores"
    ROOM ||--o{ ACCESS_LOG : "records_entry"
    ACCESS_CARD ||--o{ ACCESS_LOG : "swiped_at"
    CAMERA ||--o{ CAMERA_LOG : "records_feed"
    VEHICLE ||--o{ VEHICLE_LOG : "crosses_gate"
    INVENTORY_ITEM ||--o{ INVENTORY_TRANSACTION : "tracked_by"
    INCIDENT ||--o{ EVIDENCE : "produces"
    ROOM ||--o{ INCIDENT : "site_of"

    PERSON {
        int person_id PK
        string name
        int age
        string role
        int department_id FK
        string phone_number
        string email
    }

    EMPLOYEE {
        int employee_id PK
        int person_id FK
        int clearance_level
        date joining_date
        float salary
    }

    SECURITY_GUARD {
        int guard_id PK
        int person_id FK
        string badge_number
        time shift_start
        time shift_end
        string assigned_zone
    }

    VISITOR {
        int visitor_id PK
        int person_id FK
        int host_id FK
        string visit_purpose
        datetime pass_issued_at
        datetime pass_expires_at
    }

    ACCESS_CARD {
        int card_id PK
        int person_id FK
        int clearance_level
        date issued_date
        string status
    }

    ACCESS_LOG {
        int log_id PK
        int card_id FK
        int room_id FK
        time entry_time
        time exit_time
        string action
    }

    CAMERA {
        int camera_id PK
        int room_id FK
        string camera_code
        string model
        string status
    }

    CAMERA_LOG {
        int camera_log_id PK
        int camera_id FK
        time timestamp
        string event_type
        string description
    }

    VEHICLE {
        int vehicle_id PK
        int person_id FK
        string registration_number
        string make_model
        string color
    }

    VEHICLE_LOG {
        int vehicle_log_id PK
        int vehicle_id FK
        string gate_id
        time timestamp
        string direction
    }

    INVENTORY_ITEM {
        int item_id PK
        string item_name
        string serial_no
        string category
        int room_id FK
        string status
    }

    AUDIT_LOG {
        int audit_id PK
        string user_name
        time timestamp
        string operation
        string table_name
        int record_id
        string old_value
        string new_value
    }
```

---

## Entity Relationships & Cardinalities

| Entity 1 | Relationship | Entity 2 | Cardinality | Business Rule |
| :--- | :--- | :--- | :--- | :--- |
| **Department** | Employs | **Person** | 1 : N | Each department has multiple personnel; a person belongs to one department. |
| **Person** | Supertype / Subtype | **Employee** | 1 : 1 | Disjoint specialization; an employee is a person with employment terms. |
| **Person** | Supertype / Subtype | **SecurityGuard** | 1 : 1 | Disjoint specialization; a security guard has badge and shift schedules. |
| **Person** | Issues | **AccessCard** | 1 : N | A person may be assigned an access card for physical access. |
| **Building** | Houses | **Room** | 1 : N | Buildings contain designated rooms, labs, and vaults. |
| **AccessCard** | Generates | **AccessLog** | 1 : N | Every electronic badge swipe records card, room, timestamp, and status. |
| **Room** | Monitored by | **Camera** | 1 : N | Rooms have installed CCTV sensors logging motion and interruptions. |
| **Vehicle** | Recorded by | **VehicleLog** | 1 : N | Automated license plate recognition gates log all entries and exits. |
| **InventoryItem**| Modified by | **AuditLog** | 1 : N | Automated DBMS triggers record any update to critical assets. |
