"""
SQL Detective — Web Game Backend Server
Provides REST APIs connecting the 2D Web Game to the SQLite Relational Database Engine.
"""

import os
import sys
import time
import sqlite3
from typing import Dict, Any, List

# Ensure UTF-8 output on Windows consoles
if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from database.db_setup import DB_PATH, init_database
from engine.clue_engine import ClueEngine

app = Flask(__name__, static_folder=os.path.join(BASE_DIR, "web"), static_url_path="")
CORS(app)

# Ensure database exists
if not os.path.exists(DB_PATH):
    init_database(DB_PATH, verbose=False)


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def index():
    """Serves the main 2D game interface."""
    return send_from_directory(app.static_folder, "index.html")


@app.route("/api/status", methods=["GET"])
def api_status():
    """Health check and initial case metadata."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT count(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    table_count = cursor.fetchone()[0]
    cursor.execute("SELECT count(*) FROM sqlite_master WHERE type='view';")
    view_count = cursor.fetchone()[0]
    cursor.execute("SELECT count(*) FROM sqlite_master WHERE type='trigger';")
    trigger_count = cursor.fetchone()[0]

    engine = ClueEngine(conn)
    score = engine.get_score_summary()
    conn.close()

    return jsonify({
        "status": "online",
        "case_code": "CASE-047",
        "case_title": "Project Nightfall: The Missing Prototype",
        "incident_time": "23:47:00",
        "incident_location": "LAB-302 (Quantum Research Lab)",
        "database": {
            "tables": table_count,
            "views": view_count,
            "triggers": trigger_count,
        },
        "score": score
    })


@app.route("/api/query", methods=["POST"])
def api_query():
    """Executes SQL query against database and analyzes results for clue unlocking."""
    data = request.get_json(force=True, silent=True) or {}
    query = data.get("query", "").strip()

    if not query:
        return jsonify({"success": False, "error": "Query cannot be empty."}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    engine = ClueEngine(conn)

    t0 = time.time()
    try:
        # Check if query is read-only SELECT or DML
        cursor.execute(query)
        exec_ms = round((time.time() - t0) * 1000, 2)

        if cursor.description:
            columns = [desc[0] for desc in cursor.description]
            raw_rows = cursor.fetchall()
            # Convert rows to list of lists with JSON-friendly types
            rows = []
            for row in raw_rows:
                formatted_row = []
                for val in row:
                    if val is None:
                        formatted_row.append(None)
                    else:
                        formatted_row.append(val)
                rows.append(formatted_row)

            # Check for newly unlocked clues
            new_clues = engine.check_query(query, rows, columns)
            score = engine.get_score_summary()

            conn.close()
            return jsonify({
                "success": True,
                "is_select": True,
                "columns": columns,
                "rows": rows,
                "row_count": len(rows),
                "exec_time_ms": exec_ms,
                "new_clues": new_clues,
                "score": score
            })
        else:
            conn.commit()
            affected = cursor.rowcount
            score = engine.get_score_summary()
            conn.close()
            return jsonify({
                "success": True,
                "is_select": False,
                "affected_rows": affected,
                "exec_time_ms": exec_ms,
                "new_clues": [],
                "score": score
            })

    except sqlite3.Error as e:
        conn.close()
        return jsonify({
            "success": False,
            "error": str(e)
        }), 200  # Return 200 with success=False so frontend can display SQL error cleanly


@app.route("/api/clues", methods=["GET"])
def api_clues():
    """Returns all unlocked clues and current score."""
    conn = get_db_connection()
    engine = ClueEngine(conn)
    clues = engine.get_all_unlocked()
    score = engine.get_score_summary()
    conn.close()
    return jsonify({
        "clues": clues,
        "score": score
    })


@app.route("/api/tables", methods=["GET"])
def api_tables():
    """Lists all tables and views with row counts."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name;")
    table_names = [r[0] for r in cursor.fetchall()]

    tables_info = []
    for t in table_names:
        cursor.execute(f"SELECT count(*) FROM {t};")
        cnt = cursor.fetchone()[0]
        tables_info.append({"name": t, "type": "table", "rows": cnt})

    cursor.execute("SELECT name FROM sqlite_master WHERE type='view' ORDER BY name;")
    views_info = [{"name": r[0], "type": "view"} for r in cursor.fetchall()]

    conn.close()
    return jsonify({
        "tables": tables_info,
        "views": views_info
    })


@app.route("/api/schema/<table_name>", methods=["GET"])
def api_schema(table_name):
    """Returns the DDL schema for a specified table or view."""
    clean_name = table_name.strip(" ;`\"'")
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT sql FROM sqlite_master WHERE name = ? COLLATE NOCASE;", (clean_name,))
    row = cursor.fetchone()

    columns_info = []
    if row:
        cursor.execute(f"PRAGMA table_info({clean_name});")
        for col in cursor.fetchall():
            columns_info.append({
                "cid": col[0],
                "name": col[1],
                "type": col[2],
                "notnull": bool(col[3]),
                "default": col[4],
                "pk": bool(col[5])
            })

    conn.close()
    if row and row[0]:
        return jsonify({
            "success": True,
            "table_name": clean_name,
            "ddl": row[0],
            "columns": columns_info
        })
    else:
        return jsonify({"success": False, "error": f"Table or view '{clean_name}' not found."}), 404


@app.route("/api/suspects", methods=["GET"])
def api_suspects():
    """Returns personnel dossier on campus during incident."""
    conn = get_db_connection()
    cursor = conn.cursor()
    query = """
    SELECT 
        p.person_id, 
        p.name, 
        p.role, 
        d.department_name, 
        ac.card_id, 
        ac.clearance_level,
        p.phone_number,
        p.email,
        sg.badge_number,
        sg.assigned_zone
    FROM Person p
    LEFT JOIN Department d ON p.department_id = d.department_id
    LEFT JOIN AccessCard ac ON p.person_id = ac.person_id
    LEFT JOIN SecurityGuard sg ON p.person_id = sg.person_id
    ORDER BY p.role, p.name;
    """
    cursor.execute(query)
    suspects = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return jsonify({"suspects": suspects})


@app.route("/api/rooms", methods=["GET"])
def api_rooms():
    """Returns all campus rooms, surveillance cameras, and incident statuses."""
    conn = get_db_connection()
    cursor = conn.cursor()
    query = """
    SELECT 
        r.room_id, 
        r.room_number, 
        r.room_name, 
        r.security_level,
        b.building_id,
        b.name AS building_name,
        c.camera_id,
        c.camera_code,
        c.status AS camera_status,
        c.model AS camera_model
    FROM Room r
    JOIN Building b ON r.building_id = b.building_id
    LEFT JOIN Camera c ON r.room_id = c.room_id
    ORDER BY r.room_id;
    """
    cursor.execute(query)
    rooms = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return jsonify({"rooms": rooms})


@app.route("/api/evidence", methods=["GET"])
def api_evidence():
    """Returns all physical and digital evidence artifacts recorded."""
    conn = get_db_connection()
    cursor = conn.cursor()
    query = """
    SELECT 
        e.evidence_id,
        e.evidence_type,
        e.description,
        e.discovered_at,
        e.room_id,
        r.room_number,
        r.room_name
    FROM Evidence e
    LEFT JOIN Room r ON e.room_id = r.room_id
    ORDER BY e.discovered_at ASC;
    """
    cursor.execute(query)
    evidence_list = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return jsonify({"evidence": evidence_list})


@app.route("/api/hint", methods=["GET"])
def api_hint():
    """Provides dynamic contextual hint based on unlocked clues."""
    conn = get_db_connection()
    engine = ClueEngine(conn)
    unlocked = engine.unlocked_ids
    conn.close()

    if "CLUE-01" not in unlocked:
        return jsonify({
            "stage": 1,
            "title": "Establish the Incident Timeline",
            "hint": "Start by querying the AccessLog table around the time the prototype vanished (23:35 to 23:55).",
            "suggested_query": "SELECT * FROM AccessLog WHERE entry_time BETWEEN '23:35:00' AND '23:55:00' ORDER BY entry_time;",
            "target_room": "STR-105"
        })
    elif "CLUE-02" not in unlocked and "CLUE-03" not in unlocked:
        return jsonify({
            "stage": 2,
            "title": "Unmask Card #104 Owner",
            "hint": "Card #104 swiped into Storage at 23:44:00. Join AccessCard with Person to identify the owner.",
            "suggested_query": "SELECT p.name, p.role, ac.card_id FROM Person p JOIN AccessCard ac ON p.person_id = ac.person_id WHERE ac.card_id = 104;",
            "target_room": "LAB-301"
        })
    elif "CLUE-04" not in unlocked:
        return jsonify({
            "stage": 3,
            "title": "Verify Arjun's Alibi Contradiction",
            "hint": "Was Arjun Mehra really in the building? Check VehicleLog for gate exits around 23:42.",
            "suggested_query": "SELECT p.name, v.registration_number, vl.gate_id, vl.timestamp, vl.direction FROM VehicleLog vl JOIN Vehicle v ON vl.vehicle_id = v.vehicle_id JOIN Person p ON v.person_id = p.person_id WHERE p.person_id = 2;",
            "target_room": "Gate_1_North"
        })
    elif "CLUE-05" not in unlocked:
        return jsonify({
            "stage": 5,
            "title": "Investigate the Surveillance Blackout",
            "hint": "Check CameraLog between 23:40 and 23:50. Did Storage Camera #04 suffer an anomaly?",
            "suggested_query": "SELECT * FROM CameraLog WHERE timestamp BETWEEN '23:40:00' AND '23:50:00' ORDER BY timestamp;",
            "target_room": "STR-105"
        })
    elif "CLUE-06" not in unlocked:
        return jsonify({
            "stage": 6,
            "title": "Detect Database Tampering",
            "hint": "The thief tried to falsify database records! Query the trigger-fed AuditLog table.",
            "suggested_query": "SELECT * FROM AuditLog WHERE table_name = 'InventoryItem' ORDER BY timestamp;",
            "target_room": "SRV-401"
        })
    elif "CLUE-07" not in unlocked:
        return jsonify({
            "stage": 7,
            "title": "Intercept Encrypted Transmissions",
            "hint": "Decode internal encrypted communications in the Message table to find the smoking gun.",
            "suggested_query": "SELECT m.message_id, s.name AS sender, r.name AS receiver, m.timestamp, m.message_text FROM Message m JOIN Person s ON m.sender_id = s.person_id JOIN Person r ON m.receiver_id = r.person_id WHERE m.is_encrypted = 1;",
            "target_room": "SEC-201"
        })
    else:
        return jsonify({
            "stage": 8,
            "title": "All Clues Unlocked!",
            "hint": "You have uncovered all decisive forensic facts. Click ACCUSE or type accuse to submit your final charges!",
            "suggested_query": "-- All clues discovered! Open the Accusation Dossier to win.",
            "target_room": "COURT"
        })


@app.route("/api/accuse", methods=["POST"])
def api_accuse():
    """Validates player accusation against relational facts."""
    data = request.get_json(force=True, silent=True) or {}
    ans1 = str(data.get("ans1", "")).strip()
    ans2 = str(data.get("ans2", "")).strip()
    ans3 = str(data.get("ans3", "")).strip()
    ans4 = str(data.get("ans4", "")).strip()
    ans5 = str(data.get("ans5", "")).strip()

    is_correct = (ans1 == "4" and ans2 == "2" and ans3 == "2" and ans4 == "2" and ans5 == "2")

    if is_correct:
        reconstruction = [
            {"time": "23:20:00", "event": "Senior Engineer Arjun Mehra leaves early due to illness, depositing Card #104 into Security Locker B-04."},
            {"time": "23:35:00", "event": "Security Officer Rohit Verma uses his master security pass to open Locker B-04 and steal Card #104."},
            {"time": "23:42:00", "event": "Arjun Mehra exits campus via Gate 1 North in car DL-09-8812 (logged in VehicleLog)."},
            {"time": "23:43:00", "event": "Rohit Verma triggers a hardware loop on Camera CAM-04 in Storage STR-105, dropping video feed for 180 seconds."},
            {"time": "23:44:00", "event": "Rohit enters Storage using Arjun's Card #104, deliberately creating a false electronic trail framing Arjun."},
            {"time": "23:47:00", "event": "Quantum Prototype X-17 is extracted from the cradle and stashed inside ceiling HVAC Air Duct B-2."},
            {"time": "23:52:00", "event": "Rohit logs onto console as 'admin_02' to update InventoryItem table to disguise the prototype location."},
            {"time": "23:55:00", "event": "Active DBMS trigger trg_audit_inventory_update records the unauthorized UPDATE in AuditLog, sealing his conviction!"}
        ]
        return jsonify({
            "solved": True,
            "message": "ACCUSATION VERIFIED! Case #047 Closed Successfully.",
            "culprit": "Rohit Verma (Campus Security Guard)",
            "stash_location": "HVAC Air Duct B-2 (Storage Room STR-105)",
            "reconstruction": reconstruction
        })
    else:
        return jsonify({
            "solved": False,
            "message": "CASE DISMISSED: Evidence mismatch! Review access logs, vehicle gate logs, and audit trails."
        })


@app.route("/api/demo_steps", methods=["GET"])
def api_demo_steps():
    """Returns the 6 timed presentation demo steps for automated walkthrough."""
    steps = [
        {
            "step": 1,
            "time_marker": "00:30",
            "title": "Stage 1: Establish the Incident Timeline",
            "query": "SELECT * FROM AccessLog WHERE entry_time BETWEEN '23:35:00' AND '23:55:00' ORDER BY entry_time;",
            "explanation": "Observe Card #104 badging into Storage Room STR-105 at 23:44:00 right when the prototype disappeared.",
            "target_room": "STR-105"
        },
        {
            "step": 2,
            "time_marker": "01:30",
            "title": "Stage 2: Identifying the Card Owner",
            "query": "SELECT p.name, p.role, ac.card_id FROM Person p JOIN AccessCard ac ON p.person_id = ac.person_id WHERE ac.card_id = 104;",
            "explanation": "Card #104 is owned by Senior Engineer Arjun Mehra (Clearance Level 4).",
            "target_room": "LAB-301"
        },
        {
            "step": 3,
            "time_marker": "02:30",
            "title": "Stage 3: The Fatal Contradiction (Alibi Paradox)",
            "query": "SELECT p.name, v.registration_number, vl.gate_id, vl.timestamp, vl.direction FROM VehicleLog vl JOIN Vehicle v ON vl.vehicle_id = v.vehicle_id JOIN Person p ON v.person_id = p.person_id WHERE p.person_id = 2;",
            "explanation": "Contradiction: Arjun exited Gate 1 at 23:42:00. He was NOT in the building at 23:44:00! Someone stole and used his card.",
            "target_room": "Gate_1_North"
        },
        {
            "step": 4,
            "time_marker": "03:15",
            "title": "Stage 5: The Surveillance Blackout",
            "query": "SELECT * FROM CameraLog WHERE timestamp BETWEEN '23:40:00' AND '23:50:00' ORDER BY timestamp;",
            "explanation": "Storage Camera CAM-04 dropped offline at 23:43:00 for 180 seconds due to a deliberate hardware loop.",
            "target_room": "STR-105"
        },
        {
            "step": 5,
            "time_marker": "04:00",
            "title": "Stage 6: Database Tampering & Audit Trail",
            "query": "SELECT * FROM AuditLog WHERE table_name = 'InventoryItem' ORDER BY timestamp;",
            "explanation": "DBMS Trigger captured user 'admin_02' updating Prototype X-17 location at 23:52:00.",
            "target_room": "SRV-401"
        },
        {
            "step": 6,
            "time_marker": "04:30",
            "title": "Stage 7: The Smoking Gun Interception",
            "query": "SELECT m.message_id, s.name AS sender, r.name AS receiver, m.timestamp, m.message_text FROM Message m JOIN Person s ON m.sender_id = s.person_id JOIN Person r ON m.receiver_id = r.person_id WHERE m.is_encrypted = 1;",
            "explanation": "Decrypted message reveals Guard Rohit Verma stole Arjun's badge from locker B-04 and stashed the prototype in HVAC Duct B-2!",
            "target_room": "SEC-201"
        }
    ]
    return jsonify({"steps": steps})


@app.route("/api/reset", methods=["POST"])
def api_reset():
    """Resets and reseeds the entire database to original state."""
    init_database(DB_PATH, verbose=False)
    return jsonify({"success": True, "message": "Database successfully reset and re-seeded."})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"\n=================================================================")
    print(f"🕵️ SQL DETECTIVE — 2D WEB INVESTIGATION GAME SERVER")
    print(f"Serving at: http://127.0.0.1:{port}")
    print(f"Database:   {DB_PATH}")
    print(f"=================================================================\n")
    app.run(host="0.0.0.0", port=port, debug=True)
