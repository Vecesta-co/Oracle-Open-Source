# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE CLI: Run command for agent execution."""

import asyncio
import typer
from rich.console import Console
from rich.live import Live
from rich.table import Table

from oracle.cli.ui import INDIGO, print_step, print_success, print_error
from oracle.runtime.orchestrator import OracleOrchestrator, AgentStatus
from oracle.ledger.ledger import OracleLedger
from oracle.ledger.signing import OracleSigner
from oracle.adapters.ollama import OllamaAdapter

app = typer.Typer()
console = Console()


def generate_status_table(orchestrator: OracleOrchestrator) -> Table:
    """Generate a table showing the status of all agents in the graph."""
    table = Table(title="Agent Execution Graph", border_style=INDIGO)
    table.add_column("Agent ID", style="cyan")
    table.add_column("Status", style="bold")
    table.add_column("Duration", justify="right")
    
    for agent_id in orchestrator.graph.nodes():
        node = orchestrator.graph.nodes[agent_id]["data"]
        status_style = {
            AgentStatus.PENDING: "dim white",
            AgentStatus.RUNNING: "yellow",
            AgentStatus.COMPLETED: "green",
            AgentStatus.FAILED: "red",
            AgentStatus.ABORTED: "magenta"
        }.get(node.status, "white")
        
        duration = "-"
        if node.start_time:
            end = node.end_time or asyncio.get_event_loop().time()
            duration = f"{end - node.start_time:.2f}s"
            
        table.add_row(agent_id, f"[{status_style}]{node.status.value}[/{status_style}]", duration)
    
    return table


@app.command()
def run(
    goal: str = typer.Option(..., "--goal", "-g", help="The goal for the agent to achieve."),
    model: str = typer.Option("llama3", "--model", "-m", help="The model to use."),
    tools: List[str] = typer.Option([], "--tool", "-t", help="Tools to enable for the agent."),
    hitl: bool = typer.Option(True, "--hitl", help="Enable Human-In-The-Loop gating.")
):
    """Execute an agent session to achieve a specific goal."""
    async def _run():
        print_step(f"Initializing ORACLE Session for goal: [italic]{goal}[/italic]")
        
        # Initialize ledger and signer
        ledger = OracleLedger()
        await ledger.initialize()
        
        # Note: In a real CLI, we would prompt for password or use a keyring
        signer = OracleSigner()
        # For demo purposes, we generate a transient key if none exists
        pub, priv = OracleSigner.generate_keypair()
        signer.signing_key = nacl.signing.SigningKey(priv, encoder=nacl.encoding.Base64Encoder)

        async with OracleOrchestrator(ledger=ledger, signer=signer) as orchestrator:
            # Setup agent graph (simplified for CLI demo)
            orchestrator.add_agent("primary_agent", {"model": model, "tools": tools})
            
            with Live(generate_status_table(orchestrator), refresh_per_second=4) as live:
                result = await orchestrator.run({"goal": goal})
                live.update(generate_status_table(orchestrator))

            if result.status == AgentStatus.COMPLETED:
                print_success("Orchestration completed successfully.")
                root_hash = await ledger.get_root_hash()
                console.print(f"\n[bold]Session ID:[/bold] {result.session_id}")
                console.print(f"[bold]Ledger Integrity Hash:[/bold] [cyan]{root_hash}[/cyan]")
            else:
                print_error(f"Orchestration failed: {result.error}")

    asyncio.run(_run())
