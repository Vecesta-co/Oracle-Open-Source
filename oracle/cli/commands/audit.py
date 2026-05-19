# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE CLI: Audit command for ledger verification."""

import asyncio
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from oracle.cli.ui import INDIGO, print_step, print_success, print_error
from oracle.ledger.verification import OracleLedgerVerifier
from oracle.config import config

app = typer.Typer()
console = Console()


@app.command()
def verify(
    ledger_path: Optional[Path] = typer.Option(None, "--ledger", "-l", help="Path to the ledger file."),
    session_id: Optional[str] = typer.Option(None, "--session", "-s", help="Filter by session ID.")
):
    """Verify the integrity of the ORACLE Ledger."""
    path = ledger_path or config.ledger_db_path
    if not path or not path.exists():
        print_error(f"Ledger file not found at {path}")
        raise typer.Exit(1)

    print_step(f"Verifying ledger integrity: [cyan]{path}[/cyan]")
    
    verifier = OracleLedgerVerifier()
    report = verifier.verify_ledger_file(path)

    table = Table(title="Audit Verification Results", border_style=INDIGO)
    table.add_column("Seq", justify="right")
    table.add_column("Event ID", style="dim")
    table.add_column("Integrity", justify="center")
    table.add_column("Details")

    for detail in report.details:
        if session_id and detail.session_id != session_id:
            continue
            
        status = "[green]✅ VALID[/green]" if detail.is_valid else "[red]❌ TAMPERED[/red]"
        table.add_row(
            str(detail.sequence_number),
            detail.event_id,
            status,
            detail.error or "-"
        )

    console.print(table)
    
    console.print("\n[bold]Summary:[/bold]")
    console.print(f"  Total Events:      {report.total_events}")
    console.print(f"  Valid Events:      [green]{report.valid_events}[/green]")
    console.print(f"  Invalid Events:    [red]{report.invalid_events}[/red]")
    console.print(f"  Merkle Root:       [cyan]{report.merkle_root_hash}[/cyan]")
    
    if report.tamper_detected:
        console.print("\n[bold red]CRITICAL: TAMPERING DETECTED IN THE AUDIT TRAIL![/bold red]")
        raise typer.Exit(1)
    else:
        print_success("Ledger integrity verified. No tampering detected.")


@app.command()
def report(
    ledger_path: Optional[Path] = typer.Option(None, "--ledger", "-l"),
    output: Path = typer.Option(Path("audit_report.json"), "--output", "-o")
):
    """Generate a full audit report."""
    path = ledger_path or config.ledger_db_path
    verifier = OracleLedgerVerifier()
    json_report = verifier.generate_verification_report(path, output_format="json")
    
    output.write_text(json_report)
    print_success(f"Audit report saved to {output}")
