# 🕵️ SQL DETECTIVE — Database Mystery Game

> **DBMS Lab Project**: A terminal-based interactive forensic database investigation game where SQL is your primary investigation tool.

---

## ⚡ Quick Start

### 1. Requirements
- Python 3.10+ (Tested on Python 3.14)
- Libraries: `flask`, `flask_cors`, `rich` (Pre-installed)

### 2. 🎮 Launch 2D Cyber-Forensic Web Game (Recommended!)
```bash
python server.py
```
Open **[http://127.0.0.1:5000](http://127.0.0.1:5000)** in your browser to play the full 2D interactive campus game with real-time SQL execution!

### 3. Launch Interactive Terminal Console
```bash
python detective.py
```

### 4. Launch 5-Minute Automated Teacher Demo Mode (Terminal or Web)
- Terminal: `python detective.py --demo`
- Web: Click the **⚡ TEACHER DEMO** button in the top navigation bar!

### 5. Reset / Reseed Database
```bash
python detective.py --reset
```

---

## 🎮 Interactive Commands Inside the Console

When inside the `SQL >` terminal, you can type any standard SQL query ending with `;`, or use any of the forensic commands:

| Command | Action |
| :--- | :--- |
| `<SQL Query>;` | Executes real SQL query against the 18-table database |
| `stages` | Displays the 7 investigation stages and forensic objectives |
| `clues` | View all currently unlocked forensic evidence clues |
| `tables` | List all 18 normalized tables and active views |
| `schema [table]` | Inspect table definitions, foreign keys, and constraints |
| `map` | View facility layout, rooms, and surveillance cameras |
| `suspects` | View dossier of personnel and security guards present on campus |
| `hint` | Tactical guidance from the Chief Forensic Investigator |
| `accuse` | Open the final interrogation dialog to solve the case |
| `syllabus` | Live demonstration of DBMS syllabus concepts (Joins, CTEs, Views, Triggers) |
| `demo` | Run the timed 5-minute teacher presentation sequence |
| `clear` | Clear the terminal screen |
| `quit` / `exit` | Exit the investigation console |

---

## 📂 Project Architecture

```
sqlproject/
├── detective.py                 # Main interactive forensic CLI runner & REPL
├── database/
│   ├── schema.sql               # 18-Table 3NF normalized schema + triggers + views
│   ├── seed_data.sql            # Narrative dataset for Case #047 (Project Nightfall)
│   ├── db_setup.py              # Automated database builder & verification
│   ├── sql_detective.db         # Generated SQLite3 relational database
│   └── postgres_schema.sql      # PostgreSQL / MySQL compatible export script
├── engine/
│   ├── clue_engine.py           # Real-time SQL query analyzer & clue unlocker
│   ├── case_manager.py          # Difficulty tier manager (Easy, Medium, Expert)
│   ├── accusation.py            # Final accusation interrogation & validator
│   └── terminal_ui.py           # Rich dark-forensic terminal layouts and formatters
├── queries/
│   ├── investigation_walkthrough.sql  # 25+ SQL queries solving the mystery
│   └── syllabus_demonstration.sql     # Live demonstrations of all DBMS syllabus topics
├── docs/
│   ├── ER_DIAGRAM.md            # Mermaid ER Diagram + Entity Dictionary
│   ├── NORMALIZATION.md         # Academic report explaining 1NF -> 2NF -> 3NF
│   ├── PRESENTATION_SCRIPT.md   # 5-minute spoken script for the lab examiner
│   └── VIVA_CHEAT_SHEET.md      # Viva Q&A covering Triggers, Indexes, Views, Joins
└── README.md                    # Project documentation
```

---

## 🎯 Case #047: Project Nightfall Summary
- **Incident**: At 23:47, Quantum Prototype X-17 vanished from secured Research Lab 302.
- **The Mystery**: Access logs report Card #104 (owned by Engineer Arjun Mehra) was swiped in the Storage Room at 23:44.
- **The Relational Contradiction**: Vehicle logs prove Arjun drove his car out of the campus gate at 23:42.
- **The Cover-Up**: Camera #04 suffered a 3-minute blackout, and an unauthorized update was attempted at 23:52 by `admin_02`.
- **The Culprit**: Security Guard Rohit Verma stole Arjun's card from Locker B-04, triggered the camera blackout, stashed the prototype in HVAC Air Duct B-2, and attempted to forge the inventory records.
