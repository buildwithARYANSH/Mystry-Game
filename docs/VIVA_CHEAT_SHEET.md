# DBMS Viva Examination Cheat Sheet: Questions & Model Answers

### Q1: Why did you choose 3NF instead of storing everything in one flat table?
**Answer:**
A single table suffers from insertion, update, and deletion anomalies. In our crime investigation, if `Person`, `AccessCard`, and `VehicleLog` were denormalized, we could never prove that an access card was used inside the building while the person was outside. Normalizing into 3NF decouples physical cards from human identities and location movements, allowing forensic contradiction detection.

---

### Q2: What is the purpose of Foreign Key constraints with `ON DELETE CASCADE` vs `ON DELETE SET NULL`?
**Answer:**
- `ON DELETE CASCADE`: Used when the child entity cannot exist without the parent. For example, if an `Employee` is deleted, their dependent specialization records should also be purged to prevent orphaned references.
- `ON DELETE SET NULL`: Used when the relationship is optional. For example, in `Person.department_id`, if a department is dissolved, the employee remains employed in the institution while their department pointer becomes `NULL`.

---

### Q3: What is the difference between `WHERE` and `HAVING` in your queries?
**Answer:**
- `WHERE` filters individual rows **before** aggregation occurs. For example, `WHERE entry_time BETWEEN '23:35:00' AND '23:55:00'`.
- `HAVING` filters aggregated groups **after** `GROUP BY` is applied. For example, `GROUP BY room_id HAVING COUNT(*) > 5` filters out rooms that had fewer than 5 badge swipes.

---

### Q4: How does your Trigger (`trg_audit_inventory_update`) work?
**Answer:**
The trigger is defined as `AFTER UPDATE ON InventoryItem`. Whenever any query executes an `UPDATE` on `InventoryItem`, the database engine automatically fires the trigger before committing the transaction. It uses SQLite's pseudo-records `OLD` and `NEW` to capture the previous state (`OLD.room_id`, `OLD.status`) and the updated state (`NEW.room_id`, `NEW.status`) and appends an immutable row to `AuditLog`.

---

### Q5: What is a Database View, and why did you use `v_suspicious_activity`?
**Answer:**
A view is a virtual table defined by a saved SQL query. It does not duplicate physical data on disk (unless materialized). We used views to provide abstraction and role-based views of sensitive tables—forensic officers query `v_suspicious_activity` to see human-readable room and person names without writing 4-way joins every time.

---

### Q6: What type of Indexing did you implement, and what is its trade-off?
**Answer:**
We created composite B-Tree indexes on timestamp and foreign key columns (e.g., `CREATE INDEX idx_accesslog_card_time ON AccessLog(card_id, entry_time)`).
- **Benefit**: Reduces query search time from $O(N)$ full table scan to $O(\log N)$ binary tree search, critical for high-frequency sensor badge logs.
- **Trade-off**: Requires additional disk storage and introduces slight overhead during `INSERT`, `UPDATE`, and `DELETE` operations because the B-Tree must be rebalanced.

---

### Q7: How are ACID properties maintained in this project?
**Answer:**
- **Atomicity**: Multi-step operations (such as transferring an inventory item and creating a transaction log) are wrapped in `BEGIN TRANSACTION` and `COMMIT`. If any step fails, `ROLLBACK` reverts all partial writes.
- **Consistency**: Enforced through schema constraints (`CHECK`, `NOT NULL`, `FOREIGN KEY`, `UNIQUE`).
- **Isolation**: Serialized concurrent transactions ensure that unfinished updates by one user are not visible to another until committed.
- **Durability**: Committed transactions are written to write-ahead logs (WAL) on non-volatile disk storage.
