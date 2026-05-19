# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""CLI UI utilities for ORACLE-OS."""

from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from oracle import __version__

console = Console()

INDIGO = "rgb(108,99,255)"
OBSIDIAN = "rgb(10,10,10)"


def print_banner():
    """Print the ORACLE-OS branding banner."""
    ascii_art = r"""
   ____  ____  ___   ________    ______      ____  _____
  / __ \/ __ \/   | / ____/ /   / ____/     / __ \/ ___/
 / / / / /_/ / /| |/ /   / /   / __/ ______/ / / /\__ \ 
/ /_/ / _, _/ ___ / /___/ /___/ /___/_____/ /_/ /___/ / 
\____/_/ |_/_/  |_\____/_____/_____/      \____//____/  
    """
    
    subtitle = Text()
    subtitle.append(f"v{__version__}", style="bold white")
    subtitle.append(" | ", style="dim white")
    subtitle.append("Constructed and Owned by ", style="white")
    subtitle.append("Vecêstá.co", style=f"bold {INDIGO}")
    
    console.print(Panel(
        Text(ascii_art, style=INDIGO),
        subtitle=subtitle,
        border_style=INDIGO,
        padding=(1, 2)
    ))


def print_step(message: str):
    """Print a progress step."""
    console.print(f"[bold {INDIGO}]»[/bold {INDIGO}] {message}")


def print_success(message: str):
    """Print a success message."""
    console.print(f"[bold green]✔[/bold green] {message}")


def print_error(message: str):
    """Print an error message."""
    console.print(f"[bold red]✘[/bold red] {message}")
