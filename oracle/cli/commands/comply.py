# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE CLI: Comply command for regulatory compliance."""

import asyncio
from pathlib import Path
from typing import List

import typer
from rich.console import Console
from rich.panel import Panel

from oracle.cli.ui import INDIGO, print_step, print_success, print_error
from oracle.comply.eu_ai_act import EUAIActClassifier, AgentSystemDescription

app = typer.Typer()
console = Console()


@app.command()
def classify(
    use_case: str = typer.Option(..., "--use-case", "-u"),
    sector: str = typer.Option(..., "--sector", "-s"),
    autonomy: int = typer.Option(1, "--autonomy", "-a"),
):
    """Classify risk level under the EU AI Act."""
    classifier = EUAIActClassifier()
    desc = AgentSystemDescription(
        use_case=use_case,
        sector=sector,
        autonomy_level=autonomy,
        data_types=["biometric"] if "face" in use_case else [],
        human_oversight_level="high",
        decision_reversibility=True
    )
    
    result = classifier.classify(desc)
    
    color = "red" if result["risk_level"].value == "high_risk" else "green"
    console.print(Panel(
        f"[bold {color}]{result['risk_level'].value.upper()}[/bold {color}]\n\n{result['reason']}",
        title="EU AI Act Risk Classification",
        border_style=color
    ))


@app.command()
def export(
    session_ids: List[str] = typer.Argument(..., help="Session IDs to include in the evidence package."),
    output: Path = typer.Option(Path("compliance_dossier.pdf"), "--output", "-o")
):
    """Generate a compliance evidence package PDF."""
    async def _run():
        from oracle.comply.evidence_exporter import OracleEvidenceExporter
        exporter = OracleEvidenceExporter()
        
        # Mock classification
        result = {"risk_level": "high_risk", "reason": "CLI Export", "citations": ["Article 12", "Annex III"]}
        
        print_step(f"Generating evidence package for {len(session_ids)} sessions...")
        path = await exporter.export_eu_ai_act(result, session_ids, output_name=output.stem)
        print_success(f"Dossier generated at: [cyan]{path}[/cyan]")

    asyncio.run(_run())
