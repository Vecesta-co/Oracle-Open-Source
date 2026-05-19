# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE Orchestrator: Async graph-based multi-agent execution engine."""

import asyncio
import enum
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Set, Union

import networkx as nx
import structlog

from oracle.ledger.ledger import OracleLedger
from oracle.ledger.signing import OracleSigner
from oracle.runtime.planner import OraclePlanner
from oracle.adapters.ollama import OllamaAdapter
from oracle.adapters.openai import OpenAIAdapter
from oracle.adapters.anthropic import AnthropicAdapter
from oracle.adapters.gemini import GeminiAdapter

logger = structlog.get_logger(__name__)


class AgentStatus(enum.Enum):
    """Execution status of an agent."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"
    ABORTED = "aborted"


@dataclass
class OracleRunResult:
    """Result of an orchestrator run."""
    session_id: str
    status: AgentStatus
    results: Dict[str, Any]
    start_time: datetime
    end_time: Optional[datetime] = None
    error: Optional[str] = None


@dataclass
class AgentNode:
    """Represents an agent in the execution graph."""
    agent_id: str
    config: Dict[str, Any]
    status: AgentStatus = AgentStatus.PENDING
    result: Any = None
    error: Optional[str] = None
    start_time: Optional[float] = None
    end_time: Optional[float] = None


class OracleOrchestrator:
    """Async multi-agent orchestration engine using a directed acyclic graph (DAG)."""

    def __init__(self, ledger: Optional[OracleLedger] = None, signer: Optional[OracleSigner] = None):
        """Initialize the orchestrator.
        
        Args:
            ledger: OracleLedger instance for audit logging.
            signer: OracleSigner for signing events.
        """
        self.graph = nx.DiGraph()
        self.ledger = ledger
        self.signer = signer
        self.session_id = str(uuid.uuid4())
        self._pause_event = asyncio.Event()
        self._pause_event.set()  # Not paused by default
        self._abort_requested = False
        self._running_tasks: Set[asyncio.Task] = set()

    async def __aenter__(self):
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.abort()

    def add_agent(self, agent_id: str, agent_config: Dict[str, Any], dependencies: List[str] = []) -> None:
        """Add an agent to the execution graph.
        
        Args:
            agent_id: Unique identifier for the agent.
            agent_config: Configuration for the agent.
            dependencies: List of agent_ids that must complete before this agent starts.
        """
        node = AgentNode(agent_id=agent_id, config=agent_config)
        self.graph.add_node(agent_id, data=node)
        for dep in dependencies:
            if not self.graph.has_node(dep):
                raise ValueError(f"Dependency '{dep}' not found in graph.")
            self.graph.add_edge(dep, agent_id)
        
        logger.debug("agent_added", agent_id=agent_id, dependencies=dependencies)

    async def _emit_event(self, event_type: str, payload: Dict[str, Any], agent_id: Optional[str] = None) -> None:
        """Emit an event to the ledger if available."""
        if self.ledger and self.signer:
            await self.ledger.append(
                event_type=event_type,
                payload=payload,
                signer=self.signer,
                session_id=self.session_id,
                agent_id=agent_id
            )

    async def _execute_agent(self, agent_id: str, context: Dict[str, Any]) -> Any:
        """Internal method to execute a single agent."""
        node = self.graph.nodes[agent_id]["data"]
        node.status = AgentStatus.RUNNING
        node.start_time = time.time()

        await self._emit_event("agent_started", {"agent_id": agent_id, "config": node.config}, agent_id)

        try:
            # Check for pause
            await self._pause_event.wait()
            if self._abort_requested:
                node.status = AgentStatus.ABORTED
                return None

            # Real Agent Execution Logic
            model_provider = node.config.get("model_provider", "ollama")
            model_id = node.config.get("model_id", "llama3")
            
            # Select adapter
            if model_provider == "openai":
                adapter = OpenAIAdapter(model_id=model_id)
            elif model_provider == "anthropic":
                adapter = AnthropicAdapter(model_id=model_id)
            elif model_provider == "gemini":
                adapter = GeminiAdapter(model_id=model_id)
            else:
                adapter = OllamaAdapter(model_id=model_id)

            planner = OraclePlanner()
            logger.info("executing_agent", agent_id=agent_id, session_id=self.session_id, provider=model_provider)
            
            # Run planning loop
            plan_result = await planner.plan(
                goal=context.get("goal", ""),
                tools=node.config.get("tools", []),
                model_adapter=adapter,
                session_id=self.session_id
            )
            
            node.status = AgentStatus.COMPLETED
            node.result = plan_result.__dict__
            
            await self._emit_event("agent_completed", {"agent_id": agent_id, "result": node.result}, agent_id)
            return node.result

        except Exception as e:
            node.status = AgentStatus.FAILED
            node.error = str(e)
            logger.error("agent_failed", agent_id=agent_id, error=str(e))
            await self._emit_event("agent_failed", {"agent_id": agent_id, "error": str(e)}, agent_id)
            raise
        finally:
            node.end_time = time.time()

    async def run(self, initial_context: Dict[str, Any]) -> OracleRunResult:
        """Run the multi-agent execution graph.
        
        Args:
            initial_context: Starting context data shared among agents.
            
        Returns:
            OracleRunResult: Final execution status and results.
        """
        start_time = datetime.now(timezone.utc)
        await self._emit_event("orchestration_started", {"initial_context": initial_context})

        try:
            if not nx.is_directed_acyclic_graph(self.graph):
                raise ValueError("Execution graph is not a DAG (contains cycles).")

            # Topological sort gives a valid linear execution order, 
            # but we want parallel execution where possible.
            completed_agents: Dict[str, Any] = {}
            pending_agents = set(self.graph.nodes())

            while pending_agents and not self._abort_requested:
                # Find agents whose dependencies are met
                ready_to_run = []
                for agent_id in pending_agents:
                    deps = list(self.graph.predecessors(agent_id))
                    if all(dep in completed_agents for dep in deps):
                        ready_to_run.append(agent_id)

                if not ready_to_run:
                    # This should not happen in a DAG unless something is wrong
                    break

                # Run ready agents in parallel
                tasks = []
                for agent_id in ready_to_run:
                    pending_agents.remove(agent_id)
                    tasks.append(asyncio.create_task(self._execute_agent(agent_id, initial_context)))

                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                for agent_id, result in zip(ready_to_run, results):
                    if isinstance(result, Exception):
                        # If one agent fails, we stop the orchestration (configurable fallback later)
                        raise result
                    completed_agents[agent_id] = result

            status = AgentStatus.ABORTED if self._abort_requested else AgentStatus.COMPLETED
            result = OracleRunResult(
                session_id=self.session_id,
                status=status,
                results=completed_agents,
                start_time=start_time,
                end_time=datetime.now(timezone.utc)
            )
            
            await self._emit_event("orchestration_completed", {"status": status.value, "results_count": len(completed_agents)})
            return result

        except Exception as e:
            result = OracleRunResult(
                session_id=self.session_id,
                status=AgentStatus.FAILED,
                results={},
                start_time=start_time,
                end_time=datetime.now(timezone.utc),
                error=str(e)
            )
            await self._emit_event("orchestration_failed", {"error": str(e)})
            return result

    async def pause(self) -> None:
        """Pause the orchestration."""
        self._pause_event.clear()
        logger.info("orchestration_paused", session_id=self.session_id)
        await self._emit_event("orchestration_paused", {})

    async def resume(self) -> None:
        """Resume the orchestration."""
        self._pause_event.set()
        logger.info("orchestration_resumed", session_id=self.session_id)
        await self._emit_event("orchestration_resumed", {})

    async def abort(self) -> None:
        """Abort the orchestration."""
        self._abort_requested = True
        self._pause_event.set()  # Ensure tasks can see the abort request
        for task in self._running_tasks:
            task.cancel()
        logger.info("orchestration_aborted", session_id=self.session_id)
        await self._emit_event("orchestration_aborted", {})

    def get_execution_graph(self) -> nx.DiGraph:
        """Return the current execution graph."""
        return self.graph
