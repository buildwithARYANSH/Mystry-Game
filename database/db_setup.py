"""
Database Setup and Verification Script
Initializes SQLite database with 18 tables, triggers, views, and seed data.
"""

import os
import sqlite3
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "sql_detective.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "database", "schema.sql")
SEED_PATH = os.path.join(BASE_DIR, "database", "seed_data.sql")


def init_database(db_path=DB_PATH, verbose=True):
    """Initializes and seeds the database."""
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
            if verbose:
                print(f"[*] Removed existing database: {db_path}")
        except PermissionError:
            if verbose:
                print(f"[!] Warning: Database file locked. Overwriting contents.")

    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    cursor = conn.cursor()

    if verbose:
        print("[*] Creating 18-table 3NF schema, indexes, views, and triggers...")
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        schema_sql = f.read()
    cursor.executescript(schema_sql)

    if verbose:
        print("[*] Seeding forensic mystery data for Case #047...")
    with open(SEED_PATH, "r", encoding="utf-8") as f:
        seed_sql = f.read()
    cursor.executescript(seed_sql)

    conn.commit()

    # Sanity checks
    cursor.execute("SELECT count(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    table_count = cursor.fetchone()[0]

    cursor.execute("SELECT count(*) FROM sqlite_master WHERE type='view';")
    view_count = cursor.fetchone()[0]

    cursor.execute("SELECT count(*) FROM sqlite_master WHERE type='trigger';")
    trigger_count = cursor.fetchone()[0]

    cursor.execute("SELECT count(*) FROM Person;")
    person_count = cursor.fetchone()[0]

    cursor.execute("SELECT count(*) FROM AccessLog;")
    log_count = cursor.fetchone()[0]

    if verbose:
        print(f"[+] Database initialization successful!")
        print(f"    - Tables created: {table_count}")
        print(f"    - Views created:   {view_count}")
        print(f"    - Triggers active: {trigger_count}")
        print(f"    - Persons seeded:  {person_count}")
        print(f"    - Access logs:     {log_count}")
        print(f"    - Database file:   {db_path}")

    conn.close()
    return True


if __name__ == "__main__":
    init_database()
