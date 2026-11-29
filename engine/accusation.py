"""
Final Accusation Interrogation & Validation Module
Evaluates player conclusions against ground truth relational facts.
"""

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, IntPrompt
from rich.box import ROUNDED, DOUBLE

console = Console()


def conduct_accusation(stats: dict) -> bool:
    """Interactively prompts the player through the final accusation questionnaire."""
    console.print()
    console.print(
        Panel(
            "[bold bright_red]FINAL FORENSIC INTERROGATION & ACCUSATION SUBMISSION[/bold bright_red]\n"
            "[italic white]Submit your forensic findings to the District Attorney. Every claim must align with the database records.[/italic white]",
            box=DOUBLE,
            border_style="bright_red",
            title="[bold yellow]⚖️ COURT OF INQUIRY[/bold yellow]",
        )
    )

    # Question 1: Prime Culprit
    console.print("\n[bold cyan]Question 1: Who physically executed the theft and diversion?[/bold cyan]")
    console.print("  [1] Dr. Alok Nath (Director)")
    console.print("  [2] Arjun Mehra (Senior Engineer)")
    console.print("  [3] Priya Shah (Researcher)")
    console.print("  [4] Rohit Verma (Campus Security Guard)")
    console.print("  [5] Vikram Sethi (Database Admin)")
    ans1 = Prompt.ask("[bold yellow]Select suspect number[/bold yellow]", choices=["1", "2", "3", "4", "5"], default="4")

    # Question 2: Decoy Card & Alibi Contradiction
    console.print("\n[bold cyan]Question 2: Whose access card was used to badge into Storage at 23:44, and why was it a false lead?[/bold cyan]")
    console.print("  [1] Priya Shah's card (#105) was used while she was in the cafeteria")
    console.print("  [2] Arjun Mehra's card (#104) was taken from Locker B-04 while his car was recorded leaving at 23:42")
    console.print("  [3] Admin Vikram Sethi cloned card #100 from home")
    console.print("  [4] Marcus Vance used an expired visitor badge")
    ans2 = Prompt.ask("[bold yellow]Select option[/bold yellow]", choices=["1", "2", "3", "4"], default="2")

    # Question 3: Surveillance Evasion
    console.print("\n[bold cyan]Question 3: How was camera CAM-04 in Storage evaded during the critical window?[/bold cyan]")
    console.print("  [1] The lens was sprayed with paint")
    console.print("  [2] A 3-minute physical hardware bypass loop was activated (23:43 - 23:46)")
    console.print("  [3] The power grid to Building 1 was shut off completely")
    console.print("  [4] The footage was permanently erased from server hard drives")
    ans3 = Prompt.ask("[bold yellow]Select option[/bold yellow]", choices=["1", "2", "3", "4"], default="2")

    # Question 4: Database Tampering & Audit Trail
    console.print("\n[bold cyan]Question 4: What database tampering operation did the perpetrator perform at 23:52?[/bold cyan]")
    console.print("  [1] Deleted all rows from AccessLog table")
    console.print("  [2] Faked an UPDATE on InventoryItem to disguise the prototype's location using admin_02 credentials")
    console.print("  [3] Dropped the entire AuditLog table")
    console.print("  [4] Created a new fake user in the Person table")
    ans4 = Prompt.ask("[bold yellow]Select option[/bold yellow]", choices=["1", "2", "3", "4"], default="2")

    # Question 5: Smoking Gun Evidence & Recovery
    console.print("\n[bold cyan]Question 5: What decisive digital/physical evidence confirms the perpetrator's guilt?[/bold cyan]")
    console.print("  [1] Fingerprints on the coffee machine in the lobby")
    console.print("  [2] Intercepted message detailing diversion card and HVAC duct stash location, plus audit trail")
    console.print("  [3] GPS tracker planted on Arjun Mehra's vehicle")
    console.print("  [4] Anonymous tip submitted via external phone call")
    ans5 = Prompt.ask("[bold yellow]Select option[/bold yellow]", choices=["1", "2", "3", "4"], default="2")

    # Verification
    is_correct = (ans1 == "4" and ans2 == "2" and ans3 == "2" and ans4 == "2" and ans5 == "2")

    if is_correct:
        console.print("\n[bold bright_green]✓ ACCUSATION SUBMITTED & VERIFIED BY DATABASE CONSTRAINTS![/bold bright_green]")
        reveal_crime_reconstruction()
        return True
    else:
        console.print("\n[bold bright_red]✗ CASE DISMISSED: INSUFFICIENT EVIDENCE OR CONTRADICTORY CLAIM![/bold bright_red]")
        console.print("[dim red]The District Attorney rejected the submission. Review your access logs, vehicle gate logs, and audit trails.[/dim red]\n")
        return False


def reveal_crime_reconstruction():
    """Prints the dramatic, fully-verified crime sequence."""
    narrative = (
        "[bold underline bright_yellow]CRIME RECONSTRUCTION: THE NIGHTFALL CONSPIRACY[/bold underline bright_yellow]\n\n"
        "[bold cyan]23:20[/bold cyan] — Senior Engineer Arjun Mehra leaves early due to illness, depositing Card #104 into Security Locker B-04.\n"
        "[bold cyan]23:35[/bold cyan] — Security Officer Rohit Verma uses his master security pass to open Locker B-04 and steal Card #104.\n"
        "[bold cyan]23:42[/bold cyan] — Arjun Mehra exits campus via Gate 1 North in car DL-09-8812 (recorded in VehicleLog).\n"
        "[bold cyan]23:43[/bold cyan] — Rohit Verma triggers a hardware loop on Camera CAM-04 in Storage STR-105, dropping video feed for 3 minutes.\n"
        "[bold cyan]23:44[/bold cyan] — Rohit enters Storage using Arjun's Card #104, deliberately creating a false electronic trail framing Arjun.\n"
        "[bold cyan]23:47[/bold cyan] — Prototype X-17 is extracted from the quantum cradle and stashed in ceiling HVAC Air Duct B-2.\n"
        "[bold cyan]23:52[/bold cyan] — Rohit logs onto console as 'admin_02' to update InventoryItem table to claim the prototype was moved legitimately.\n"
        "[bold cyan]23:55[/bold cyan] — An automated DBMS trigger logs the tampering into AuditLog, sealing Rohit's conviction!\n\n"
        "[bold bright_green]STATUS: PROTOTYPE X-17 RECOVERED. ROHIT VERMA UNDER ARREST. CONSPIRATOR MARCUS VANCE DETAINED AT GATE 3.[/bold bright_green]"
    )
    console.print(
        Panel(
            narrative,
            box=ROUNDED,
            border_style="bright_green",
            title="[bold bright_white]🔍 FULL FORENSIC RECONSTRUCTION[/bold bright_white]",
            padding=(1, 2),
        )
    )
