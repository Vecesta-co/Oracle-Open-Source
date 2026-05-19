# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE-OS CLI: Main entry point."""

import typer
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from oracle import __version__
from oracle.cli.ui import print_banner

app = typer.Typer(
    name="oracle",
    help="ORACLE-OS: Sovereign AI Governance & Evaluation. Constructed and Owned by Vecêstá.co",
    add_completion=False,
)

console = Console()


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    """Callback to print banner on main command."""
    if ctx.invoked_subcommand is None:
        print_banner()
        console.print("\nUse [bold cyan]oracle --help[/bold cyan] to see available commands.\n")


@app.command()
def version():
    """Display the version of ORACLE-OS."""
    console.print(f"ORACLE-OS [bold]{__version__}[/bold]")
    console.print("Constructed and Owned by [bold]Vecêstá.co[/bold]")


@app.command()
def serve(
    host: str = "0.0.0.0", 
    port: int = 8000, 
    reload: bool = False
):
    """Start the ORACLE-OS API server."""
    import uvicorn
    console.print(f"Starting ORACLE-OS API on [cyan]{host}:{port}[/cyan]...")
    uvicorn.run("oracle.api.main:app", host=host, port=port, reload=reload)


    # Commands
    from oracle.cli.commands import run, eval, audit, comply, keys
    app.add_typer(run.app, name="run", help="Execute an agent session.")
    app.add_typer(eval.app, name="eval", help="Evaluate models on benchmarks.")
    app.add_typer(audit.app, name="audit", help="Verify ledger integrity.")
    app.add_typer(comply.app, name="comply", help="Check regulatory compliance.")
    app.add_typer(keys.app, name="keys", help="Manage cryptographic identity.")

    if __name__ == "__main__":
        app()
