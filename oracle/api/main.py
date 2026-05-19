# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE-OS API: FastAPI application factory."""

import time
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from oracle.config import config
from oracle.ledger.ledger import OracleLedger
from oracle.runtime.memory import OracleMemoryManager
from oracle.runtime.orchestrator import OracleOrchestrator
from oracle.ledger.signing import OracleSigner
import nacl.signing
import nacl.encoding

# Setup structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ]
)
logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan manager for the FastAPI application."""
    logger.info("api_startup", version="0.1.0")
    
    # Initialize core components
    app.state.ledger = OracleLedger()
    await app.state.ledger.initialize()
    
    app.state.memory = OracleMemoryManager()
    await app.state.memory.initialize()
    
    yield
    
    logger.info("api_shutdown")


def get_signer() -> OracleSigner:
    """Dependency to get the persistent node signer."""
    signer = OracleSigner()
    key_path = config.signing_key_path
    
    if key_path.exists():
        with open(key_path, "r") as f:
            priv_key_b64 = f.read().strip()
            signer.signing_key = nacl.signing.SigningKey(
                priv_key_b64, 
                encoder=nacl.encoding.Base64Encoder
            )
    else:
        # Fallback to generating one if it doesn't exist (first run)
        logger.warning("signing_key_not_found", path=str(key_path))
        _, priv = OracleSigner.generate_keypair()
        signer.signing_key = nacl.signing.SigningKey(priv, encoder=nacl.encoding.Base64Encoder)
        # Store it
        with open(key_path, "w") as f:
            f.write(priv)
            
    return signer


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="ORACLE-OS API",
        description="Constructed and Owned by Vecêstá.co",
        version="0.1.0",
        lifespan=lifespan
    )

    # Middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def add_process_time_header(request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        return response

    # Health check
    @app.get("/health")
    async def health_check():
        return {
            "status": "ok",
            "version": "0.1.0",
            "oracle": "Vecêstá.co",
            "timestamp": time.time()
        }

    # Routers
    from oracle.api.routes import agents, bench, ledger, comply, federation
    app.include_router(agents.router, prefix="/agents", tags=["agents"])
    app.include_router(bench.router, prefix="/bench", tags=["bench"])
    app.include_router(ledger.router, prefix="/ledger", tags=["ledger"])
    app.include_router(comply.router, prefix="/comply", tags=["comply"])
    app.include_router(federation.router, prefix="/federation", tags=["federation"])

    return app


app = create_app()
