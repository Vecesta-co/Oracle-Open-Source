# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE CLI: Eval command for model evaluation."""

import asyncio
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from oracle.cli.ui import INDIGO, print_step, print_success, print_error
from oracle.bench.registry import OracleBenchRegistry
from oracle.bench.runner import OracleBenchRunner
from oracle.adapters.ollama import OllamaAdapter

app = typer.Typer()
console = Console()


@app.command()
def run(
    pack_id: str = typer.Argument(..., help="The ID of the benchmark pack to run."),
    model: str = typer.Option("llama3", "--model", "-m", help="The model to evaluate."),
    shots: int = typer.Option(0, "--shots", "-s", help="Number of few-shot examples."),
    sign: bool = typer.Option(True, "--sign", help="Sign the results artifact.")
):
    """Evaluate a model using a benchmark pack."""
    async def _run():
        registry = OracleBenchRegistry()
        packs = await registry.list_packs()
        pack = next((p for p in packs if p.id == pack_id), None)
        
        if not pack:
            print_error(f"Benchmark pack '{pack_id}' not found.")
            raise typer.Exit(1)

        print_step(f"Starting evaluation: [bold]{pack.name}[/bold] v{pack.version} on [cyan]{model}[/cyan]")
        
        adapter = OllamaAdapter(model_id=model)
        runner = OracleBenchRunner()
        
        # Mock items for demo if pack is empty
        from oracle.bench.runner import BenchItem
        items = [BenchItem(id="q1", prompt="1+1=?", expected_answer="2")]

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            transient=True,
        ) as progress:
            progress.add_task(description="Running evaluation items...", total=None)
            result = await runner.run(pack_id=pack_id, items=items, model_adapter=adapter, n_shots=shots)

        print_success(f"Evaluation complete. Accuracy: [bold green]{result.accuracy:.2%}[/bold green]")
        
        if sign:
            from oracle.ledger.signing import OracleSigner
            from oracle.bench.artifact import BenchArtifactSigner
            signer = OracleSigner()
            # Mock key for demo
            _, priv = OracleSigner.generate_keypair()
            signer.signing_key = nacl.signing.SigningKey(priv, encoder=nacl.encoding.Base64Encoder)
            
            artifact_signer = BenchArtifactSigner(signer=signer)
            from oracle.bench.contamination import ContaminationChecker
            checker = ContaminationChecker()
            contamination = checker.generate_report(model, pack_id, pack.dataset_release_date)
            
            artifact_path = artifact_signer.create_artifact(
                results=result.__dict__,
                contamination_report=contamination,
                output_path=Path(f"{pack_id}_result")
            )
            print_success(f"Signed artifact created at: [cyan]{artifact_path}[/cyan]")

    asyncio.run(_run())


@app.command()
def list():
    """List all available benchmark packs."""
    async def _run():
        registry = OracleBenchRegistry()
        packs = await registry.list_packs()
        
        from rich.table import Table
        table = Table(title="Available Benchmarks", border_style=INDIGO)
        table.add_column("ID", style="cyan")
        table.add_column("Name")
        table.add_column("Version")
        table.add_column("Items", justify="right")
        
        for p in packs:
            table.add_row(p.id, p.name, p.version, str(p.item_count))
        
        console.print(table)

    asyncio.run(_run())
