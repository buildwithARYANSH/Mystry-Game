"""
Terminal UI & Forensic Forensic HUD Module for SQL Detective
Provides rich ASCII layouts, cyber-forensic color styling, banners, and table formatters.
"""

import sys
import os

# Ensure UTF-8 output on Windows consoles to prevent cp1252 charmap encoding errors
if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from typing import List, Tuple, Dict, Any
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.align import Align
from rich.box import DOUBLE, ROUNDED, HEAVY, ASCII

console = Console(force_terminal=True)



def print_opening_screen():
    """Renders the retro forensic case intro screen (Page 2 of design)."""
    banner_text = (
        "[bold cyan]S  Q  L     D  E  T  E  C  T  I  V  E[/bold cyan]\n\n"
        "[bold yellow]CASE #047[/bold yellow]\n\n"
        "[bold white]PROJECT NIGHTFALL: THE MISSING PROTOTYPE[/bold white]\n\n"
        "[bold green]INCIDENT TIME:[/bold green] 23:47:00\n"
        "[bold green]LOCATION:     [/bold green] RESEARCH LAB (LAB-302)\n"
        "[bold red]STATUS:       🔴 UNSOLVED[/bold red]\n\n"
        "[bold cyan][ BEGIN INVESTIGATION ][/bold cyan]"
    )
    panel = Panel(
        Align.center(banner_text),
        box=DOUBLE,
        border_style="bright_cyan",
        title="[bold bright_white]SYSTEM ACCESS: FORENSIC INVESTIGATION TERMINAL v2.5[/bold bright_white]",
        subtitle="[dim]DBMS LAB INVESTIGATION ENVIRONMENT • SQL CORE QUERY ENGINE[/dim]",
        padding=(1, 4),
    )
    console.print(panel)


def print_briefing():
    """Prints the narrative case briefing and initial anomaly."""
    story = (
        "[bold underline bright_white]CASE DOSSIER: INCIDENT BRIEFING[/bold underline bright_white]\n\n"
        "At [bold yellow]23:47[/bold yellow], Quantum Processing Core [bold red]X-17[/bold red] vanished from the secure laboratory cradle.\n"
        "The building had only authorized personnel on campus after 10:00 PM.\n"
        "Security guard logs assert nobody entered or left during the incident.\n"
        "However, inventory records report the prototype was moved at [bold yellow]23:52[/bold yellow].\n\n"
        "[bold red blink]ANOMALY DETECTED:[/bold red blink] [italic]Someone is lying. The physical badge logs, vehicle gates, and database logs do not align.[/italic]\n"
        "You are the Lead Forensic Database Investigator. Use SQL queries to uncover the truth."
    )
    console.print(
        Panel(
            story,
            box=ROUNDED,
            border_style="bright_blue",
            title="[bold yellow]📖 THE CASE FILE[/bold yellow]",
            padding=(1, 2),
        )
    )


def print_investigation_map():
    """Renders the forensic facility and evidence relationship map (Page 23)."""
    facility_map = (
        "[bold cyan]CRIME SCENE & SENSOR TOPOLOGY[/bold cyan]\n"
        " ┌── [bold yellow]BUILDING 1: ADVANCED RESEARCH FACILITY[/bold yellow]\n"
        " │    ├── [bold green]LAB-302[/bold green] : Incident Location [Quantum Core Cradle] • CAM-01\n"
        " │    ├── [bold green]LAB-301[/bold green] : Laser Optics Lab • CAM-02\n"
        " │    ├── [bold green]STR-105[/bold green] : High-Security Component Storage • CAM-04 [DEGRADED]\n"
        " │    └── [bold green]SRV-401[/bold green] : Mainframe & Database Server Room\n"
        " │\n"
        " ├── [bold yellow]BUILDING 2: SECURITY & ADMINISTRATION[/bold yellow]\n"
        " │    ├── [bold green]SEC-201[/bold green] : Central Security Control Room • CAM-03\n"
        " │    └── [bold green]LCK-101[/bold green] : Key Vault & Security Lockers [Locker B-04] • CAM-05\n"
        " │\n"
        " └── [bold yellow]PERIMETER GATES[/bold yellow]\n"
        "      ├── [bold green]Gate_1_North[/bold green]   : Automated ANPR Vehicle Scanner\n"
        "      ├── [bold green]Gate_2_South[/bold green]   : Staff Turnstile Gate\n"
        "      └── [bold green]Gate_3_Loading[/bold green] : East Logistics Dock"
    )
    console.print(Panel(facility_map, box=HEAVY, border_style="cyan", title="[bold]📍 INVESTIGATION MAP[/bold]"))


def print_clue_unlock(clue: Dict[str, Any]):
    """Displays glowing clue notification box (Page 16 of design)."""
    content = (
        f"[bold bright_yellow]{clue['title']}[/bold bright_yellow]\n\n"
        f"[bright_white]{clue['desc']}[/bright_white]"
    )
    panel = Panel(
        content,
        box=DOUBLE,
        border_style="bright_green",
        title="[bold bright_green]🔓 CLUE UNLOCKED[/bold bright_green]",
        subtitle="[dim green]Forensic Database Evidence Verified[/dim green]",
        padding=(1, 3),
    )
    console.print()
    console.print(panel)
    console.print()


def render_query_results(columns: List[str], rows: List[Tuple], exec_time_ms: float):
    """Formats and prints query results in a clean table with metadata."""
    if not rows:
        console.print(f"[dim cyan]Query returned 0 rows ({exec_time_ms:.2f} ms).[/dim cyan]\n")
        return

    table = Table(box=ROUNDED, show_lines=False, header_style="bold bright_cyan")
    for col in columns:
        table.add_column(str(col), overflow="fold")

    for row in rows:
        formatted_row = []
        for item in row:
            if item is None:
                formatted_row.append("[dim italic]NULL[/dim italic]")
            elif isinstance(item, (int, float)):
                formatted_row.append(f"[bright_green]{item}[/bright_green]")
            elif "23:44" in str(item) or "admin_02" in str(item) or "MISSING" in str(item):
                formatted_row.append(f"[bold bright_red]{item}[/bold bright_red]")
            else:
                formatted_row.append(str(item))
        table.add_row(*formatted_row)

    console.print(table)
    console.print(
        f"[dim green]✓ {len(rows)} row(s) returned in {exec_time_ms:.2f} ms.[/dim green]\n"
    )


def print_case_solved_certificate(stats: Dict[str, Any]):
    """Renders the case solved certificate (Page 17-18 of design)."""
    banner = (
        "[bold bright_green]C A S E    S O L V E D[/bold bright_green]\n\n"
        "🕵️  [bold yellow]MASTER FORENSIC DETECTIVE CONFIRMED[/bold yellow]  🕵️\n\n"
        "[bold white]ALL FORENSIC EVIDENCE VERIFIED AGAINST RELATIONAL CONSTRAINTS[/bold white]\n\n"
        f"[cyan]INVESTIGATION DURATION:[/cyan]  [white]{stats.get('duration', '04:12')}[/white]\n"
        f"[cyan]QUERIES EXECUTED:      [/cyan]  [green]{stats.get('queries_count', 14)}[/green]\n"
        f"[cyan]CLUES DISCOVERED:      [/cyan]  [yellow]{stats.get('clues_count', 7)} / 7[/yellow]\n"
        f"[cyan]SOLVER ACCURACY:       [/cyan]  [bold bright_green]100% (CASE CLOSED)[/bold bright_green]\n\n"
        "[dim]The perpetrator Rohit Verma has been apprehended. Prototype X-17 recovered from HVAC B-2.[/dim]"
    )
    panel = Panel(
        Align.center(banner),
        box=DOUBLE,
        border_style="bright_green",
        title="[bold bright_yellow]🏆 FINAL INVESTIGATION VERDICT[/bold bright_yellow]",
        padding=(1, 4),
    )
    console.print()
    console.print(panel)
    console.print()


def print_help():
    """Prints detective interactive console help."""
    help_text = (
        "[bold cyan]SQL DETECTIVE INVESTIGATION CONSOLE COMMANDS[/bold cyan]\n\n"
        "  [yellow]<SQL Query>[/yellow]    : Execute any standard SQL query (must end with ';')\n"
        "  [yellow]stages[/yellow]         : Display the 7 stages of the investigation\n"
        "  [yellow]clues[/yellow]          : View all currently unlocked forensic clues\n"
        "  [yellow]tables[/yellow]         : List all 18 database tables and active views\n"
        "  [yellow]schema [name][/yellow]  : View table structure, foreign keys, or indexes\n"
        "  [yellow]map[/yellow]            : Display facility layout, rooms, and surveillance cameras\n"
        "  [yellow]suspects[/yellow]       : Display the prime suspects dossier\n"
        "  [yellow]hint[/yellow]           : Get a tactical clue from the chief forensic investigator\n"
        "  [yellow]accuse[/yellow]         : Submit final accusation to close the case\n"
        "  [yellow]syllabus[/yellow]       : Live demonstrations of DBMS lab syllabus concepts\n"
        "  [yellow]demo[/yellow]           : Run the 5-minute automated teacher presentation mode\n"
        "  [yellow]clear[/yellow]          : Clear console screen\n"
        "  [yellow]quit / exit[/yellow]    : Exit investigation terminal"
    )
    console.print(Panel(help_text, box=ROUNDED, border_style="cyan", title="[bold]ℹ️ HELP MENU[/bold]"))


def print_stages():
    """Prints the 7 investigation stages from the PDF."""
    stages_text = (
        "[bold white]THE 7 INVESTIGATION STAGES[/bold white]\n\n"
        "[cyan]Stage 1 — Establish the Timeline:[/cyan] Access records between 23:35 and 23:55.\n"
        "[cyan]Stage 2 — Find Everyone Present:[/cyan] Who badged into Room 302 or adjacent wings?\n"
        "[cyan]Stage 3 — Spot the Contradiction:[/cyan] Compare physical badge swipes with Vehicle Gate logs.\n"
        "[cyan]Stage 4 — Investigate Access Card:[/cyan] Where was Card #104 physically kept before 23:44?\n"
        "[cyan]Stage 5 — Surveillance Blackout:[/cyan] Examine CameraLog for abnormal drops or offline loops.\n"
        "[cyan]Stage 6 — Database Tampering:[/cyan] Query the trigger-fed AuditLog to catch record forgery.\n"
        "[cyan]Stage 7 — The Big Multi-Table JOIN:[/cyan] Connect Person + Card + Guard + Message + Audit."
    )
    console.print(Panel(stages_text, box=ROUNDED, border_style="yellow", title="[bold]🧠 STAGE GUIDE[/bold]"))
