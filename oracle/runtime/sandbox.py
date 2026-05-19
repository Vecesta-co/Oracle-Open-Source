# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE Sandbox: Secure, isolated tool execution environment."""

import asyncio
import os
import shlex
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import structlog

from oracle.ledger.ledger import OracleLedger
from oracle.ledger.signing import OracleSigner

logger = structlog.get_logger(__name__)


@dataclass
class SandboxResult:
    """Result of a sandboxed execution."""
    stdout: str
    stderr: str
    exit_code: int
    duration_ms: float
    resource_usage: Dict[str, Any]
    ledger_event_id: Optional[str] = None


class OracleToolSandbox:
    """Provides isolated execution for agent tools."""

    def __init__(self, 
                 base_dir: Optional[Path] = None, 
                 ledger: Optional[OracleLedger] = None, 
                 signer: Optional[OracleSigner] = None):
        """Initialize the sandbox.
        
        Args:
            base_dir: Root directory for scoped filesystem operations.
            ledger: OracleLedger for auditing.
            signer: OracleSigner for signing events.
        """
        self.base_dir = base_dir or Path.cwd() / "sandbox"
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.ledger = ledger
        self.signer = signer
        
        # Security settings
        self.allowed_commands: Set[str] = {"ls", "cat", "grep", "echo", "python", "python3"}
        self.enable_network: bool = False
        self.max_memory_mb: int = 256
        self.timeout_seconds: int = 30

    def _validate_path(self, path: Union[str, Path]) -> Path:
        """Ensure the path is within the base_dir."""
        abs_path = Path(path).resolve()
        if not str(abs_path).startswith(str(self.base_dir.resolve())):
            raise PermissionError(f"Access to path {path} is restricted to {self.base_dir}")
        return abs_path

    async def _emit_event(self, event_type: str, payload: Dict[str, Any], session_id: str) -> str:
        """Emit a sandbox event to the ledger."""
        if self.ledger and self.signer:
            entry = await self.ledger.append(
                event_type=event_type,
                payload=payload,
                signer=self.signer,
                session_id=session_id
            )
            return entry.event_id
        return ""

    async def execute_command(self, 
                              command: str, 
                              session_id: str, 
                              env: Optional[Dict[str, str]] = None) -> SandboxResult:
        """Execute a shell command in the sandbox.
        
        Args:
            command: The command string to execute.
            session_id: Session identifier.
            env: Environment variables.
            
        Returns:
            SandboxResult: Execution details.
        """
        start_time = time.time()
        args = shlex.split(command)
        
        if args[0] not in self.allowed_commands:
            raise PermissionError(f"Command '{args[0]}' is not allowed in the sandbox.")

        logger.info("sandbox_executing", command=command, session_id=session_id)
        
        process = await asyncio.create_subprocess_shell(
            command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=str(self.base_dir),
            env=env
        )

        try:
            stdout_bytes, stderr_bytes = await asyncio.wait_for(
                process.communicate(), 
                timeout=self.timeout_seconds
            )
            stdout = stdout_bytes.decode()
            stderr = stderr_bytes.decode()
            exit_code = process.returncode
        except asyncio.TimeoutError:
            process.kill()
            stdout = ""
            stderr = "Execution timed out."
            exit_code = -1
        
        duration_ms = (time.time() - start_time) * 1000
        
        # Resource usage (simplified)
        resource_usage = {
            "duration_ms": duration_ms,
            "max_rss_kb": 0  # Would use resource module on Linux
        }

        event_payload = {
            "command": command,
            "exit_code": exit_code,
            "duration_ms": duration_ms,
            "stdout_len": len(stdout),
            "stderr_len": len(stderr)
        }
        
        event_id = await self._emit_event("sandbox_execution", event_payload, session_id)
        
        return SandboxResult(
            stdout=stdout,
            stderr=stderr,
            exit_code=exit_code,
            duration_ms=duration_ms,
            resource_usage=resource_usage,
            ledger_event_id=event_id
        )

    async def execute_python(self, code: str, session_id: str) -> SandboxResult:
        """Execute Python code in the sandbox."""
        # Wrap code to prevent simple escapes or just run in subprocess
        # In a real system, this would use a more robust containerization
        temp_file = self.base_dir / f"script_{uuid.uuid4().hex}.py"
        temp_file.write_text(code)
        
        try:
            result = await self.execute_command(f"python3 {temp_file.name}", session_id)
            return result
        finally:
            if temp_file.exists():
                temp_file.unlink()

    def read_file(self, file_path: Union[str, Path]) -> str:
        """Read a file within the sandbox scope."""
        validated_path = self._validate_path(file_path)
        return validated_path.read_text()

    def write_file(self, file_path: Union[str, Path], content: str) -> None:
        """Write a file within the sandbox scope."""
        validated_path = self._validate_path(file_path)
        validated_path.write_text(content)
