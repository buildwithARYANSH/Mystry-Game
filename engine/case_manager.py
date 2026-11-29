"""
Case Manager & Difficulty Tier Selector for SQL Detective
Handles Case 001 (Easy), Case 002 (Medium), and Case 003 (Expert).
"""

from typing import Dict, Any


class CaseManager:
    """Manages active investigation case profiles and difficulty tiers."""

    CASES = {
        "1": {
            "code": "CASE-001",
            "tier": "🟢 EASY",
            "title": "The Missing Laptop",
            "tables_scope": ["Person", "Employee", "Department", "Room", "AccessCard", "AccessLog"],
            "concepts": ["SELECT", "WHERE", "ORDER BY", "INNER JOIN"],
            "summary": "A development laptop disappeared from Lab 301. Track the last 3 people who scanned into the room before midnight.",
        },
        "2": {
            "code": "CASE-002",
            "tier": "🟡 MEDIUM",
            "title": "The Stolen Prototype (Standard Case #047)",
            "tables_scope": [
                "Person", "Employee", "SecurityGuard", "Building", "Room",
                "AccessCard", "AccessLog", "Camera", "CameraLog", "Vehicle",
                "VehicleLog", "InventoryItem", "AuditLog"
            ],
            "concepts": ["Multi-table JOINs", "GROUP BY", "HAVING", "Subqueries", "Aggregates", "Audit Triggers"],
            "summary": "Quantum Prototype X-17 vanished at 23:47. Solve the alibi paradox between Vehicle gate logs and storage badge swipes.",
        },
        "3": {
            "code": "CASE-003",
            "tier": "🔴 EXPERT",
            "title": "The Midnight Breach & State-Level Conspiracy",
            "tables_scope": "ALL 18 TABLES + VIEWS + TRIGGERS",
            "concepts": ["Complex JOINs", "Correlated Subqueries", "CTEs", "Views", "Trigger Audits", "Transactions", "Encrypted Decryption"],
            "summary": "A coordinated breach involving stolen credentials, camera feed sabotage, forged audit logs, and encrypted communications.",
        },
    }

    def __init__(self, current_tier: str = "2"):
        self.current_tier = current_tier

    def get_current_case(self) -> Dict[str, Any]:
        return self.CASES.get(self.current_tier, self.CASES["2"])

    def set_tier(self, tier: str) -> bool:
        if tier in self.CASES:
            self.current_tier = tier
            return True
        return False
