# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE CLI: Keys command for identity management."""

import typer
from rich.console import Console
from oracle.cli.ui import print_step, print_success, print_error
from oracle.ledger.signing import OracleSigner

app = typer.Typer()
console = Console()


@app.command()
def generate(
    password: str = typer.Option(..., prompt=True, hide_input=True, help="Password to encrypt the private key.")
):
    """Generate a new ORACLE identity (Ed25519 keypair)."""
    print_step("Generating new cryptographic identity...")
    pub, priv = OracleSigner.generate_keypair()
    
    signer = OracleSigner(private_key_b64=priv)
    signer.save_key(password)
    
    print_success("New identity generated and saved to ~/.oracle/keyring/oracle.key")
    console.print(f"[bold]Public Key (Fingerprint):[/bold] [cyan]{pub}[/cyan]")


@app.command()
def show():
    """Show the current public key fingerprint."""
    from oracle.config import config
    if not config.signing_key_path.exists():
        print_error("No identity found. Run [bold]oracle keys generate[/bold] first.")
        return

    # In a real tool, we'd need the password to decrypt and show the pub key
    # or store the pub key unencrypted separately.
    console.print(f"[bold]Identity Path:[/bold] {config.signing_key_path}")
