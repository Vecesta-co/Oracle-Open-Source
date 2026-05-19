# ORACLE-OS

```text
   ____  ____  ___   ________    ______      ____  _____
  / __ \/ __ \/   | / ____/ /   / ____/     / __ \/ ___/
 / / / / /_/ / /| |/ /   / /   / __/ ______/ / / /\__ \ 
/ /_/ / _, _/ ___ / /___/ /___/ /___/_____/ /_/ /___/ / 
\____/_/ |_/_/  |_\____/_____/_____/      \____//____/  
                                                        
      Constructed and Owned by Vecêstá.co
```

**Constructed and Owned by Vecêstá.co**

> "Your agents. Your hardware. Your proof. No permission required."

---

## The Manifesto

Every major AI lab will tell you their system is trustworthy. None of them will give you the cryptographic proof. 

In an era of vendor lock-in and opaque "safety" layers, **ORACLE-OS** emerges as the sovereign infrastructure for the agentic age. We believe that true intelligence requires transparency, and true governance requires a cryptographic audit trail that no corporation can tamper with — not even us.

ORACLE-OS is not just a runtime; it is a declaration of independence for AI developers and researchers. It is built for the individuals and organizations who refuse to outsource their ethics to a corporate committee.

**Built by Vansh Dhawan. Owned by no committee. Accountable to no shareholder. Constructed and Owned by Vecêstá.co.**

---

## ▌Overview

ORACLE-OS is a local-first, model-agnostic, multi-agent operating system designed for industrial-grade deployment and regulatory compliance.

- **ORACLE RUNTIME CORE**: Async multi-agent orchestration engine using directed acyclic graphs (DAG).
- **ORACLE LEDGER™**: Cryptographic, append-only audit log powered by Merkle trees and Ed25519 signatures.
- **ORACLE BENCH™**: Contamination-proof evaluation registry for reproducible model testing.
- **ORACLE COMPLY™**: Regulatory compliance scaffolding for the EU AI Act, NIST RMF, and Colorado AI Act.
- **ORACLE FEDERATION**: Decentralized sharing of evaluation results via IPFS.

---

## ▌Quick Install

```bash
# Install via pip
pip install oracle-os

# Or run via Docker
docker compose up -d
```

---

## ▌5-Minute Quickstart

### 1. Run an Agent
```bash
oracle run --goal "Research the implications of the EU AI Act on medical agents" --model llama3
```

### 2. Evaluate a Model
```bash
oracle eval --pack mmlu_pro --model ollama/mistral --sign
```

### 3. Audit the Ledger
```bash
oracle audit verify --session <session_id>
```

---

## ▌Architecture

```mermaid
graph TD
    User((User)) --> CLI[ORACLE CLI]
    User --> Dash[ORACLE Dashboard]
    CLI --> API[FastAPI REST/gRPC]
    Dash --> API
    
    subgraph Core[ORACLE RUNTIME CORE]
        Orch[Orchestrator] --> Planner[Planner]
        Orch --> Sandbox[Sandbox]
        Orch --> Memory[Memory Manager]
    end
    
    API --> Orch
    Orch --> Ledger[ORACLE LEDGER™]
    Ledger --> SQLite[(Audit SQLite)]
    
    subgraph Eval[ORACLE BENCH™]
        Bench[Runner] --> Registry[Registry]
    end
    
    subgraph Compliance[ORACLE COMPLY™]
        EU[EU AI Act]
        NIST[NIST RMF]
    end
```

---

## ▌Community Covenant

We pledge the following to the ORACLE-OS community:
1. **Zero Gatekeeping**: No benchmark in the ORACLE registry will ever be paywalled.
2. **Total Transparency**: No evaluation result will ever be withheld for competitive reasons.
3. **True Sovereignty**: No corporate entity will ever hold admin access to the community registry.

---

## ▌Contributing

We welcome contributions from everyone who shares our vision of sovereign, auditable AI. Please see [CONTRIBUTING.md](CONTRIBUTING.md) for details.

---

**Constructed and Owned by Vecêstá.co** | vecesta.co | Apache 2.0
