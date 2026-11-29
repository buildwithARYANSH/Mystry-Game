import sys
import os

# Ensure UTF-8 output on Windows consoles
if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import time
import sqlite3
import argparse
from datetime import datetime

# Setup paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from database.db_setup import DB_PATH, init_database
from engine.clue_engine import ClueEngine
from engine.terminal_ui import (
    console,
    print_opening_screen,
    print_briefing,
    print_investigation_map,
    print_clue_unlock,
    render_query_results,
    print_case_solved_certificate,
    print_help,
    print_stages,
)
from engine.accusation import conduct_accusation, reveal_crime_reconstruction
from engine.case_manager import CaseManager
from rich.panel import Panel
from rich.prompt import Prompt
from rich.box import ROUNDED, DOUBLE
from rich.table import Table


class SQLDetectiveApp:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        if not os.path.exists(self.db_path):
            init_database(self.db_path, verbose=False)

        self.conn = sqlite3.connect(self.db_path)
        self.conn.execute("PRAGMA foreign_keys = ON;")
        self.clue_engine = ClueEngine(self.conn)
        self.case_manager = CaseManager("2")
        self.start_time = time.time()
        self.query_count = 0

    def run(self):
        """Main loop for the interactive terminal application."""
        console.clear()
        print_opening_screen()
        time.sleep(0.5)
        print_briefing()

        console.print(
            "\n[dim]Type [bold yellow]help[/bold yellow] for forensic commands, [bold yellow]stages[/bold yellow] for objectives, or type any [bold green]SQL Query;[/bold green] to investigate.[/dim]\n"
        )

        buffer = []
        while True:
            try:
                prompt_label = "SQL > " if not buffer else " ... > "
                user_input = Prompt.ask(f"[bold cyan]{prompt_label}[/bold cyan]").strip()

                if not user_input:
                    continue

                # Handle built-in non-SQL commands
                cmd_lower = user_input.lower().rstrip(";")
                if not buffer:
                    if cmd_lower in ("exit", "quit", ".exit", ".quit", "q"):
                        console.print("[yellow]Exiting SQL Detective. Good hunting, detective![/yellow]")
                        break
                    elif cmd_lower in ("help", ".help", "?"):
                        print_help()
                        continue
                    elif cmd_lower in ("stages", ".stages"):
                        print_stages()
                        continue
                    elif cmd_lower in ("clues", ".clues"):
                        self.show_clues()
                        continue
                    elif cmd_lower in ("tables", ".tables"):
                        self.show_tables()
                        continue
                    elif cmd_lower.startswith("schema") or cmd_lower.startswith(".schema"):
                        parts = user_input.split()
                        table_name = parts[1] if len(parts) > 1 else None
                        self.show_schema(table_name)
                        continue
                    elif cmd_lower in ("map", ".map", "board"):
                        print_investigation_map()
                        continue
                    elif cmd_lower in ("suspects", ".suspects"):
                        self.show_suspects()
                        continue
                    elif cmd_lower in ("hint", ".hint"):
                        self.give_hint()
                        continue
                    elif cmd_lower in ("accuse", ".accuse"):
                        solved = conduct_accusation(self.get_stats())
                        if solved:
                            print_case_solved_certificate(self.get_stats())
                        continue
                    elif cmd_lower in ("syllabus", ".syllabus"):
                        self.show_syllabus_demonstration()
                        continue
                    elif cmd_lower in ("demo", ".demo"):
                        self.run_automated_demo()
                        continue
                    elif cmd_lower == "clear":
                        console.clear()
                        continue

                # Accumulate multi-line SQL buffer until semicolon ';'
                buffer.append(user_input)
                full_query = " ".join(buffer)

                if ";" in user_input:
                    # Execute complete SQL statement
                    self.execute_sql(full_query)
                    buffer = []

            except (KeyboardInterrupt, EOFError):
                console.print("\n[yellow]Investigation suspended.[/yellow]")
                break
            except Exception as e:
                console.print(f"[bold red]System Error:[/bold red] {e}")
                buffer = []

    def execute_sql(self, sql: str):
        """Executes SQL statement against database and passes results to clue engine."""
        self.query_count += 1
        t0 = time.time()
        cursor = self.conn.cursor()

        try:
            cursor.execute(sql)
            exec_time_ms = (time.time() - t0) * 1000

            if cursor.description:
                columns = [desc[0] for desc in cursor.description]
                rows = cursor.fetchall()
                render_query_results(columns, rows, exec_time_ms)

                # Check for clue triggers
                new_clues = self.clue_engine.check_query(sql, rows, columns)
                for clue in new_clues:
                    print_clue_unlock(clue)
            else:
                self.conn.commit()
                console.print(
                    f"[green]Query executed successfully ({cursor.rowcount} rows affected) in {exec_time_ms:.2f} ms.[/green]\n"
                )

        except sqlite3.Error as e:
            console.print(f"[bold red]SQL Error:[/bold red] {e}\n")

    def show_tables(self):
        """Lists all database tables and views."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name;")
        tables = [r[0] for r in cursor.fetchall()]

        cursor.execute("SELECT name FROM sqlite_master WHERE type='view' ORDER BY name;")
        views = [r[0] for r in cursor.fetchall()]

        t = Table(title="[bold cyan]DATABASE RELATIONAL STRUCTURE[/bold cyan]", box=ROUNDED)
        t.add_column("Category", style="yellow bold")
        t.add_column("Entities / Relations", style="white")

        t.add_row("Base Tables (3NF)", ", ".join(tables))
        t.add_row("Views (Dashboards)", ", ".join(views))
        console.print(t)
        console.print()

    def show_schema(self, table_name=None):
        """Shows schema definition of a specific table or all tables."""
        cursor = self.conn.cursor()
        if table_name:
            clean_name = table_name.strip(" ;`\"'")
            cursor.execute("SELECT sql FROM sqlite_master WHERE name = ? COLLATE NOCASE;", (clean_name,))
            res = cursor.fetchone()
            if res and res[0]:
                console.print(Panel(res[0], title=f"[bold yellow]Table Schema: {clean_name}[/bold yellow]", box=ROUNDED))
            else:
                console.print(f"[red]Table or view '{clean_name}' not found.[/red]")
        else:
            cursor.execute("SELECT name, sql FROM sqlite_master WHERE type IN ('table', 'view') AND name NOT LIKE 'sqlite_%' ORDER BY type, name;")
            for name, sql in cursor.fetchall():
                if sql:
                    console.print(f"[bold cyan]-- Table: {name}[/bold cyan]")
                    console.print(f"[dim]{sql};[/dim]\n")

    def show_clues(self):
        """Displays all forensic clues unlocked so far."""
        clues = self.clue_engine.get_all_unlocked()
        score = self.clue_engine.get_score_summary()

        table = Table(
            title=f"[bold bright_green]UNLOCKED FORENSIC DOSSIER ({score['unlocked']} / {score['total']} Clues Discovered - {score['percent']}% Complete)[/bold bright_green]",
            box=ROUNDED,
            show_lines=True,
        )
        table.add_column("Clue ID", style="bold yellow", width=12)
        table.add_column("Forensic Breakthrough", style="bold white", width=35)
        table.add_column("Relational Proof & Details", style="cyan")

        for c in clues:
            table.add_row(c["id"], c["title"], c["desc"])

        console.print(table)
        console.print()

    def show_suspects(self):
        """Displays key suspects in the case."""
        query = """
        SELECT p.person_id, p.name, p.role, d.department_name, ac.card_id, ac.clearance_level
        FROM Person p
        LEFT JOIN Department d ON p.department_id = d.department_id
        LEFT JOIN AccessCard ac ON p.person_id = ac.person_id
        WHERE p.role IN ('Director', 'Engineer', 'Researcher', 'Security', 'Admin')
        ORDER BY p.role, p.name;
        """
        cursor = self.conn.cursor()
        cursor.execute(query)
        rows = cursor.fetchall()
        columns = ["ID", "Name", "Role", "Department", "Card ID", "Clearance"]
        console.print("[bold yellow]INVESTIGATION DOSSIER: ACTIVE PERSONNEL ON CAMPUS[/bold yellow]")
        render_query_results(columns, rows, 0.0)

    def give_hint(self):
        """Gives dynamic, context-aware advice based on current clues."""
        unlocked = self.clue_engine.unlocked_ids
        if "CLUE-01" not in unlocked:
            console.print("[bold yellow]💡 CHIEF DETECTIVE TIP:[/bold yellow] Start by querying the [bold cyan]AccessLog[/bold cyan] table to observe movements around the incident time (23:35 to 23:55).")
            console.print("[dim]Hint: SELECT * FROM AccessLog WHERE entry_time BETWEEN '23:35:00' AND '23:55:00';[/dim]")
        elif "CLUE-02" not in unlocked and "CLUE-03" not in unlocked:
            console.print("[bold yellow]💡 CHIEF DETECTIVE TIP:[/bold yellow] Connect Card #104 to the [bold cyan]Person[/bold cyan] table to see who entered Storage Room STR-105 at 23:44.")
            console.print("[dim]Hint: SELECT p.name, ac.card_id FROM Person p JOIN AccessCard ac ON p.person_id = ac.person_id WHERE ac.card_id = 104;[/dim]")
        elif "CLUE-04" not in unlocked:
            console.print("[bold yellow]💡 CHIEF DETECTIVE TIP:[/bold yellow] Check whether the card owner was actually on campus! Inspect the [bold cyan]VehicleLog[/bold cyan] table for Gate exits around 23:42.")
            console.print("[dim]Hint: SELECT * FROM VehicleLog vl JOIN Vehicle v ON vl.vehicle_id = v.vehicle_id;[/dim]")
        elif "CLUE-05" not in unlocked:
            console.print("[bold yellow]💡 CHIEF DETECTIVE TIP:[/bold yellow] Look into the surveillance system in [bold cyan]CameraLog[/bold cyan]. Did any camera lose its feed during the incident window?")
            console.print("[dim]Hint: SELECT * FROM CameraLog WHERE timestamp BETWEEN '23:40:00' AND '23:50:00';[/dim]")
        elif "CLUE-06" not in unlocked:
            console.print("[bold yellow]💡 CHIEF DETECTIVE TIP:[/bold yellow] Investigate the database itself! Did someone tamper with the inventory using admin privileges? Query the [bold cyan]AuditLog[/bold cyan] table.")
            console.print("[dim]Hint: SELECT * FROM AuditLog WHERE table_name = 'InventoryItem';[/dim]")
        elif "CLUE-07" not in unlocked:
            console.print("[bold yellow]💡 CHIEF DETECTIVE TIP:[/bold yellow] Intercept internal telecommunications in the [bold cyan]Message[/bold cyan] table to discover the conspiracy details.")
            console.print("[dim]Hint: SELECT * FROM Message WHERE is_encrypted = 1;[/dim]")
        else:
            console.print("[bold bright_green]💡 CHIEF DETECTIVE TIP:[/bold bright_green] You have discovered all decisive clues! Type [bold yellow]accuse[/bold yellow] to submit the final verdict!")

    def show_syllabus_demonstration(self):
        """Displays interactive DBMS syllabus examples."""
        console.print(
            Panel(
                "[bold bright_cyan]DBMS LAB SYLLABUS DEMONSTRATION & ARCHITECTURAL HIGHLIGHTS[/bold bright_cyan]\n"
                "[dim white]This system covers 100% of standard DBMS practical topics with live relational code.[/dim white]",
                box=DOUBLE,
                border_style="cyan",
            )
        )

        demos = [
            ("1. 3NF Normalization", "Separated supertype Person, subtypes Employee/Guard, Room, Card, and Logs to eliminate deletion & update anomalies."),
            ("2. Multi-Table INNER JOIN", "SELECT p.name, r.room_name, al.entry_time FROM AccessLog al JOIN AccessCard ac ON al.card_id = ac.card_id JOIN Person p ON ac.person_id = p.person_id JOIN Room r ON al.room_id = r.room_id;"),
            ("3. Aggregation & HAVING", "SELECT assigned_zone, count(*) as guard_count FROM SecurityGuard GROUP BY assigned_zone HAVING count(*) >= 1;"),
            ("4. Subquery in WHERE", "SELECT name FROM Person WHERE person_id IN (SELECT person_id FROM Vehicle WHERE make_model LIKE '%Honda%');"),
            ("5. Database View", "SELECT * FROM v_suspicious_activity LIMIT 5;"),
            ("6. Active Trigger (Audit Log)", "trg_audit_inventory_update automatically writes old and new values to AuditLog on UPDATE."),
            ("7. Index Optimization", "B-Tree index idx_accesslog_card_time optimizes high-volume badge swipe lookups."),
            ("8. ACID Transactions", "Supports atomic rollback on investigation state alterations."),
        ]

        for title, detail in demos:
            console.print(f"[bold yellow]▶ {title}[/bold yellow]")
            console.print(f"  [dim white]{detail}[/dim white]\n")

    def run_automated_demo(self):
        """Executes the timed 5-minute teacher presentation script from Page 23-24 of the PDF."""
        console.clear()
        console.print(
            Panel(
                "[bold bright_yellow]⚡ SQL DETECTIVE — 5-MINUTE EXAMINER DEMO SEQUENCE ⚡[/bold bright_yellow]\n"
                "[italic cyan]\"Sir, we have designed a database where you don't just retrieve information. You use SQL to solve a crime.\"[/italic cyan]",
                box=DOUBLE,
                border_style="bright_yellow",
            )
        )
        time.sleep(1.5)

        demo_steps = [
            (
                "00:30 — STAGE 1: ESTABLISHING THE INCIDENT TIMELINE",
                "SELECT * FROM AccessLog WHERE entry_time BETWEEN '23:35:00' AND '23:55:00' ORDER BY entry_time;",
                "Observe Card #104 entering Storage STR-105 at 23:44:00 right when the prototype disappeared.",
            ),
            (
                "01:30 — STAGE 2: IDENTIFYING THE CARD OWNER",
                "SELECT p.name, p.role, ac.card_id FROM Person p JOIN AccessCard ac ON p.person_id = ac.person_id WHERE ac.card_id = 104;",
                "Card #104 is owned by Senior Engineer Arjun Mehra.",
            ),
            (
                "02:30 — STAGE 3: THE FATAL CONTRADICTION (ALIBI PARADOX)",
                "SELECT p.name, v.registration_number, vl.gate_id, vl.timestamp, vl.direction FROM VehicleLog vl JOIN Vehicle v ON vl.vehicle_id = v.vehicle_id JOIN Person p ON v.person_id = p.person_id WHERE p.person_id = 2;",
                "Contradiction: Arjun exited Gate 1 at 23:42:00. He was NOT in the building at 23:44:00! Someone used his card.",
            ),
            (
                "03:15 — STAGE 5: THE SURVEILLANCE BLACKOUT",
                "SELECT * FROM CameraLog WHERE timestamp BETWEEN '23:40:00' AND '23:50:00' ORDER BY timestamp;",
                "Camera CAM-04 in Storage dropped offline at 23:43:00 for 180 seconds due to a deliberate loop.",
            ),
            (
                "04:00 — STAGE 6: DATABASE TAMPERING & AUDIT TRAIL",
                "SELECT * FROM AuditLog WHERE table_name = 'InventoryItem' ORDER BY timestamp;",
                "Trigger captured user 'admin_02' updating Prototype X-17 location at 23:52:00.",
            ),
            (
                "04:30 — STAGE 7: THE SMOKING GUN MESSAGE INTERCEPTION",
                "SELECT m.message_id, s.name AS sender, r.name AS receiver, m.timestamp, m.message_text FROM Message m JOIN Person s ON m.sender_id = s.person_id JOIN Person r ON m.receiver_id = r.person_id WHERE m.is_encrypted = 1;",
                "Decrypted message reveals Guard Rohit Verma stole Arjun's badge from locker B-04 and stashed the prototype in HVAC Duct B-2!",
            ),
        ]

        for step_title, query, explanation in demo_steps:
            console.print(f"\n[bold bright_magenta]━━━ {step_title} ━━━[/bold bright_magenta]")
            console.print(f"[bold yellow]SQL > [/bold yellow][bright_white]{query}[/bright_white]")
            time.sleep(1.0)
            self.execute_sql(query)
            console.print(f"[italic green]Forensic Analysis:[/italic green] {explanation}")
            time.sleep(1.5)

        console.print("\n[bold bright_green]05:00 — SUBMITTING FINAL ACCUSATION & REVEALING RECONSTRUCTION[/bold bright_green]")
        reveal_crime_reconstruction()
        print_case_solved_certificate(self.get_stats())

        console.print(
            Panel(
                "[bold bright_cyan]EXAMINER SUMMARY: RELATIONAL DATABASE RIGOR[/bold bright_cyan]\n"
                "• 18 Tables in 3NF Normalization (No multi-valued attributes, no partial/transitive dependencies)\n"
                "• Active AFTER UPDATE Triggers capturing real-time unauthorized audit modifications\n"
                "• Composite B-Tree Indexes on timestamp columns for sub-millisecond query execution\n"
                "• Strict Foreign Key constraints maintaining ACID relational integrity",
                box=ROUNDED,
                border_style="bright_cyan",
            )
        )

    def get_stats(self):
        duration_sec = int(time.time() - self.start_time)
        mins = duration_sec // 60
        secs = duration_sec % 60
        score = self.clue_engine.get_score_summary()
        return {
            "duration": f"{mins:02d}:{secs:02d}",
            "queries_count": self.query_count,
            "clues_count": score["unlocked"],
        }


def main():
    parser = argparse.ArgumentParser(description="SQL Detective: DBMS Mystery Game")
    parser.add_argument("--demo", action="store_true", help="Run the automated 5-minute teacher presentation mode")
    parser.add_argument("--reset", action="store_true", help="Reset and reseed the database")
    args = parser.parse_args()

    if args.reset:
        init_database(DB_PATH)
        print("[+] Database successfully reset.")
        return

    app = SQLDetectiveApp()

    if args.demo:
        app.run_automated_demo()
    else:
        app.run()


if __name__ == "__main__":
    main()
