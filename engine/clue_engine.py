"""
Dynamic Clue Engine for SQL Detective
Analyzes executed queries and result sets in real time to unlock forensic clues.
"""

import re
import sqlite3
from typing import List, Dict, Optional, Tuple


class ClueEngine:
    """Monitors SQL queries and unlocks forensic case clues."""

    CLUE_DEFINITIONS = [
        {
            "id": "CLUE-01",
            "stage": 1,
            "title": "THE CRITICAL TIMELINE ESTABLISHED",
            "desc": (
                "Access records confirm 4 card swipes during the incident window (23:35 - 23:55).\n"
                "Card #104 was swiped into Storage Room STR-105 at exactly 23:44:00."
            ),
            "match_patterns": [
                r"accesslog.*(?:23:35|23:40|between)",
                r"access.*between.*23:35",
                r"accesslog.*order\s+by\s+entry_time",
            ],
            "required_tables": ["accesslog"],
            "required_terms": ["23:35", "23:55"],
        },
        {
            "id": "CLUE-02",
            "stage": 2,
            "title": "IDENTITY OF CARD #104 REVEALED",
            "desc": (
                "Card #104 is registered to Senior Engineer ARJUN MEHRA.\n"
                "He holds Clearance Level 4 for Quantum Research."
            ),
            "match_patterns": [
                r"accesscard.*104",
                r"card_id\s*=\s*104",
                r"person.*accesscard.*104",
                r"104.*arjun",
            ],
            "required_tables": ["accesscard", "person"],
            "required_terms": ["104"],
        },
        {
            "id": "CLUE-03",
            "stage": 2,
            "title": "THE PRIME SUSPECT POOL",
            "desc": (
                "Cross-referencing room badges in the research wing reveals 3 individuals present:\n"
                "1. Arjun Mehra (Engineer)\n"
                "2. Priya Shah (Researcher)\n"
                "3. Rohit Verma (Campus Security Guard)"
            ),
            "match_patterns": [
                r"distinct.*name.*role.*from\s+person",
                r"person.*accesslog.*room",
                r"room_id\s*=\s*302",
                r"where.*302",
            ],
            "required_tables": ["person", "accesslog"],
            "required_terms": ["302"],
        },
        {
            "id": "CLUE-04",
            "stage": 3,
            "title": "THE GHOST ENTRY — IMPOSSIBLE ALIBI CONTRADICTION!",
            "desc": (
                "CRITICAL CONTRADICTION FOUND!\n"
                "VehicleLog proves Arjun Mehra's Honda Civic (DL-09-8812) EXITED Gate 1 at 23:42:00.\n"
                "How could Arjun's Card #104 swipe into Storage STR-105 at 23:44:00 if he had already left campus?\n"
                "Somebody else is using Arjun's card as a decoy!"
            ),
            "match_patterns": [
                r"vehiclelog.*23:42",
                r"vehicle.*direction.*exit",
                r"vehicle.*dl-09-8812",
                r"vehicle.*arjun",
                r"from\s+vehiclelog",
                r"from\s+vehicle",
            ],
            "required_tables": ["vehiclelog"],
            "required_terms": ["vehicle"],
        },
        {
            "id": "CLUE-05",
            "stage": 5,
            "title": "THE THREE-MINUTE SURVEILLANCE BLACKOUT",
            "desc": (
                "CameraLog shows Storage Camera #04 abruptly dropped offline between 23:43:00 and 23:46:00!\n"
                "Event: 'CONNECTION_LOST: Hardware bypass loop triggered'.\n"
                "Card #104 was used at 23:44 during this exact blackout. The thief knew the camera blind spots!"
            ),
            "match_patterns": [
                r"cameralog.*23:4",
                r"cameralog.*offline",
                r"from\s+cameralog",
                r"camera.*status.*offline",
            ],
            "required_tables": ["cameralog"],
            "required_terms": ["camera"],
        },
        {
            "id": "CLUE-06",
            "stage": 6,
            "title": "DATABASE TAMPERING & AUDIT TRAIL FORGERY",
            "desc": (
                "AuditLog reveals an unauthorized UPDATE operation on table 'InventoryItem' at 23:52:00!\n"
                "User 'admin_02' altered the location of Prototype X-17 from 'LAB-302' to 'STR-105'.\n"
                "The culprit attempted to forge the database to fake where the prototype went!"
            ),
            "match_patterns": [
                r"auditlog.*inventory",
                r"from\s+auditlog",
                r"v_tampered_records",
                r"admin_02",
            ],
            "required_tables": ["auditlog"],
            "required_terms": ["audit"],
        },
        {
            "id": "CLUE-07",
            "stage": 7,
            "title": "THE SMOKING GUN: INTERCEPTED CONSPIRACY TRANSMISSION",
            "desc": (
                "COMMUNICATION LOGS CRACKED!\n"
                "Intercepted message from Guard Rohit Verma (Person 9) to Visitor Marcus Vance (Person 13):\n"
                "'Locker opened. Diversion card #104 secured... Core X-17 extracted. Stashed inside HVAC air duct B-2.'\n"
                "Rohit Verma stole Arjun's badge from Locker B-04 and executed the theft!"
            ),
            "match_patterns": [
                r"from\s+message",
                r"message.*sender.*receiver",
                r"message.*rohit",
                r"is_encrypted",
                r"message.*text",
            ],
            "required_tables": ["message"],
            "required_terms": ["message"],
        },
    ]

    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn
        self._sync_unlocked_clues()

    def _sync_unlocked_clues(self):
        """Loads already unlocked clues from the database."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT clue_id FROM UnlockedClue;")
        self.unlocked_ids = {row[0] for row in cursor.fetchall()}

    def check_query(self, query: str, rows: List[Tuple], columns: List[str]) -> List[Dict]:
        """
        Analyzes the query text and resulting dataset.
        Returns a list of newly unlocked clue dictionaries.
        """
        query_clean = query.lower().strip()
        new_clues = []

        # Convert rows and columns to searchable string
        results_str = " ".join([str(col) for col in columns] + [str(cell) for row in rows for cell in row]).lower()

        for clue in self.CLUE_DEFINITIONS:
            clue_id = clue["id"]
            if clue_id in self.unlocked_ids:
                continue

            matched = False

            # Check regex patterns against query text
            for pattern in clue["match_patterns"]:
                if re.search(pattern, query_clean):
                    matched = True
                    break

            # Check table and result string containment
            if not matched and all(term in query_clean for term in clue.get("required_terms", [])):
                matched = True

            # Check if specific result values confirm the clue
            if clue_id == "CLUE-01" and "23:44:00" in results_str:
                matched = True
            elif clue_id == "CLUE-02" and ("arjun" in results_str or "104" in results_str and "mehra" in results_str):
                matched = True
            elif clue_id == "CLUE-03" and "priya" in results_str and "rohit" in results_str:
                matched = True
            elif clue_id == "CLUE-04" and ("dl-09-8812" in results_str or "23:42:00" in results_str):
                matched = True
            elif clue_id == "CLUE-05" and ("connection_lost" in results_str or "23:43:00" in results_str):
                matched = True
            elif clue_id == "CLUE-06" and ("admin_02" in results_str or "inventoryitem" in results_str):
                matched = True
            elif clue_id == "CLUE-07" and ("hvac" in results_str or "diversion card" in results_str or "marcus" in results_str):
                matched = True

            if matched:
                self._record_clue(clue, query)
                new_clues.append(clue)

        return new_clues

    def _record_clue(self, clue: Dict, query: str):
        """Persists the newly discovered clue into the database."""
        cursor = self.conn.cursor()
        cursor.execute(
            """
            INSERT OR REPLACE INTO UnlockedClue (clue_id, title, description, query_trigger)
            VALUES (?, ?, ?, ?);
            """,
            (clue["id"], clue["title"], clue["desc"], query[:120]),
        )
        self.conn.commit()
        self.unlocked_ids.add(clue["id"])

    def get_all_unlocked(self) -> List[Dict]:
        """Returns all currently unlocked clues."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT clue_id, title, description, discovered_at FROM UnlockedClue ORDER BY clue_id;")
        return [
            {"id": row[0], "title": row[1], "desc": row[2], "discovered_at": row[3]}
            for row in cursor.fetchall()
        ]

    def get_score_summary(self) -> Dict:
        """Returns discovery percentage and clue statistics."""
        total_mystery_clues = len(self.CLUE_DEFINITIONS)
        unlocked_mystery_clues = len([cid for cid in self.unlocked_ids if cid != "CLUE-00"])
        percent = int((unlocked_mystery_clues / total_mystery_clues) * 100) if total_mystery_clues > 0 else 0
        return {
            "total": total_mystery_clues,
            "unlocked": unlocked_mystery_clues,
            "percent": percent,
        }
