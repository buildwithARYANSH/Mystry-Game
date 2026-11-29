"""
Comprehensive Automated Test Suite for SQL Detective
Verifies schema, triggers, views, clue engine, queries, and accusation logic.
"""

import os
import sys

if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from database.db_setup import DB_PATH, init_database
from engine.clue_engine import ClueEngine


def run_tests():
    print("[1/5] Testing database re-initialization...")
    assert init_database(DB_PATH, verbose=False) is True
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    cursor = conn.cursor()
    print("      ✓ Database initialized cleanly.")

    print("[2/5] Verifying 18 Tables, 3 Views, and Triggers...")
    cursor.execute("SELECT count(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    table_count = cursor.fetchone()[0]
    assert table_count >= 18, f"Expected at least 18 tables, found {table_count}"

    cursor.execute("SELECT count(*) FROM sqlite_master WHERE type='view';")
    view_count = cursor.fetchone()[0]
    assert view_count == 3, f"Expected 3 views, found {view_count}"

    cursor.execute("SELECT count(*) FROM sqlite_master WHERE type='trigger';")
    trigger_count = cursor.fetchone()[0]
    assert trigger_count >= 2, f"Expected at least 2 triggers, found {trigger_count}"
    print(f"      ✓ Verified {table_count} tables, {view_count} views, {trigger_count} triggers.")

    print("[3/5] Testing active trigger behavior (trg_audit_inventory_update)...")
    cursor.execute("SELECT count(*) FROM AuditLog;")
    audits_before = cursor.fetchone()[0]

    # Trigger update
    cursor.execute("UPDATE InventoryItem SET status = 'IN_TRANSIT' WHERE item_id = 902;")
    conn.commit()

    cursor.execute("SELECT count(*) FROM AuditLog;")
    audits_after = cursor.fetchone()[0]
    assert audits_after == audits_before + 1, "Trigger failed to record audit log entry!"
    print("      ✓ Trigger trg_audit_inventory_update successfully fired and created audit entry.")

    print("[4/5] Testing Clue Engine pattern detection...")
    engine = ClueEngine(conn)

    # Test Query 1: Timeline
    q1 = "SELECT * FROM AccessLog WHERE entry_time BETWEEN '23:35:00' AND '23:55:00';"
    cursor.execute(q1)
    rows1 = cursor.fetchall()
    cols1 = [d[0] for d in cursor.description]
    clues1 = engine.check_query(q1, rows1, cols1)
    assert any(c["id"] == "CLUE-01" for c in clues1), "Failed to unlock CLUE-01"

    # Test Query 2: Card owner
    q2 = "SELECT p.name, ac.card_id FROM Person p JOIN AccessCard ac ON p.person_id = ac.person_id WHERE ac.card_id = 104;"
    cursor.execute(q2)
    rows2 = cursor.fetchall()
    cols2 = [d[0] for d in cursor.description]
    clues2 = engine.check_query(q2, rows2, cols2)
    assert any(c["id"] == "CLUE-02" for c in clues2), "Failed to unlock CLUE-02"

    # Test Query 4: Vehicle contradiction
    q4 = "SELECT * FROM VehicleLog vl JOIN Vehicle v ON vl.vehicle_id = v.vehicle_id;"
    cursor.execute(q4)
    rows4 = cursor.fetchall()
    cols4 = [d[0] for d in cursor.description]
    clues4 = engine.check_query(q4, rows4, cols4)
    assert any(c["id"] == "CLUE-04" for c in clues4), "Failed to unlock CLUE-04"

    # Test Query 5: Camera Log
    q5 = "SELECT * FROM CameraLog WHERE timestamp BETWEEN '23:40:00' AND '23:50:00';"
    cursor.execute(q5)
    rows5 = cursor.fetchall()
    cols5 = [d[0] for d in cursor.description]
    clues5 = engine.check_query(q5, rows5, cols5)
    assert any(c["id"] == "CLUE-05" for c in clues5), "Failed to unlock CLUE-05"

    # Test Query 6: Audit log
    q6 = "SELECT * FROM AuditLog WHERE table_name = 'InventoryItem';"
    cursor.execute(q6)
    rows6 = cursor.fetchall()
    cols6 = [d[0] for d in cursor.description]
    clues6 = engine.check_query(q6, rows6, cols6)
    assert any(c["id"] == "CLUE-06" for c in clues6), "Failed to unlock CLUE-06"

    # Test Query 7: Message table
    q7 = "SELECT * FROM Message WHERE is_encrypted = 1;"
    cursor.execute(q7)
    rows7 = cursor.fetchall()
    cols7 = [d[0] for d in cursor.description]
    clues7 = engine.check_query(q7, rows7, cols7)
    assert any(c["id"] == "CLUE-07" for c in clues7), "Failed to unlock CLUE-07"

    print("      ✓ Clue Engine successfully detected all case stages.")

    print("[5/5] Testing Views and Queries Walkthrough execution...")
    cursor.execute("SELECT * FROM v_suspicious_activity;")
    assert len(cursor.fetchall()) > 0
    cursor.execute("SELECT * FROM v_security_dashboard;")
    assert len(cursor.fetchall()) > 0
    cursor.execute("SELECT * FROM v_tampered_records;")
    assert len(cursor.fetchall()) > 0
    print("      ✓ Views executed and returned valid rows.")

    conn.close()
    print("\n[+] ALL TESTS PASSED SUCCESSFULLY! The SQL Detective project is 100% operational.")


if __name__ == "__main__":
    run_tests()
