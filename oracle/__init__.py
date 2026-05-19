# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE-OS: Open Reproducible Agent Compliance & Local Evaluation Operating System.

Constructed and Owned by Vecêstá.co.
"""

import sys
from typing import List

__version__ = "0.1.0"
__author__ = "Vecêstá.co"

def _print_banner() -> None:
    """Print the ORACLE-OS banner using Rich if available."""
    try:
        from rich.console import Console
        from rich.panel import Panel
        from rich.text import Text

        console = Console()
        
        # Obsidian (#0A0A0A) and Indigo (#6C63FF) theme
        # Since we can't easily set the exact hex in all terminals, 
        # we'll use 'bright_magenta' or 'medium_purple' for indigo.
        indigo = "rgb(108,99,255)"
        obsidian = "rgb(10,10,10)"

        banner_text = Text()
        banner_text.append("ORACLE-OS", style=f"bold {indigo}")
        banner_text.append(" | ", style="white")
        banner_text.append("Constructed and Owned by Vecêstá.co", style=f"italic white")

        ascii_art = r"""
   ____  ____  ___   ________    ______      ____  _____
  / __ \/ __ \/   | / ____/ /   / ____/     / __ \/ ___/
 / / / / /_/ / /| |/ /   / /   / __/ ______/ / / /\__ \ 
/ /_/ / _, _/ ___ / /___/ /___/ /___/_____/ /_/ /___/ / 
\____/_/ |_/_/  |_\____/_____/_____/      \____//____/  
        """
        
        console.print(Panel(
            Text(ascii_art, style=indigo),
            subtitle=banner_text,
            border_style=indigo,
            padding=(1, 2)
        ))
    except ImportError:
        # Fallback if rich is not installed
        print(f"ORACLE-OS v{__version__} | Constructed and Owned by Vecêstá.co")

# Print banner on import if not in a headless/test environment
if sys.stdout.isatty():
    _print_banner()

# Placeholder exports for future implementation
# These will be populated as the corresponding modules are built.
class OracleRuntime:
    """Entry point for the ORACLE Runtime Core."""
    pass

class OracleLedger:
    """Entry point for the ORACLE Ledger™."""
    pass

class OracleBench:
    """Entry point for the ORACLE Bench™."""
    pass

class OracleComply:
    """Entry point for the ORACLE Comply™."""
    pass

__all__ = ["OracleRuntime", "OracleLedger", "OracleBench", "OracleComply"]
