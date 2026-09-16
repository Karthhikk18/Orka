# ORKA Platform Development Roadmap

This roadmap tracks the development progress of the ORKA platform. The roadmap is built around self-contained **Vertical Slices** to ensure we have a functional core system at each stage of development.

---

## Roadmap Overview

```text
  [Slice 1: Kernel] ──> [Slice 2: Multi-Agent] ──> [Slice 3: DSL Compiler]
          │
          ▼
  [Slice 4: Event Store] ──> [Slice 5: Triple Memory] ──> [Slice 6: Router]
          │
          ▼
  [Slice 7: Distributed] ──> [Slice 8: Studio UI] ──> [Slice 9: Evaluation]
```

---

## Slice Status Tracker

| Slice | Phase / Scope | Target Deliverable | Status |
| :--- | :--- | :--- | :---: |
| **0** | **Architecture & Design** | C4 Diagrams, ADRs, RFCs, Threat Model, Vision Thesis | 🟢 Complete |
| **1** | **The Kernel** | Goal -> Compiler -> Execute -> Result flow | 🟢 Complete |
| **2** | **Multi-Agent Core** | LangGraph team (Planner, Coder, QA) | 🟢 Complete |
| **3** | **DSL Integration** | YAML DSL parsing & Execution Simulator | 🟢 Complete |
| **4** | **Event Sourcing & Broker** | Redpanda events + Temporal + Event replay | 🟢 Complete |
| **5** | **Triple Memory Engine** | Postgres + Neo4j + Qdrant + Redis | 🟢 Complete |
| **6** | **Model Router** | Model Registry + Router agent | ⬜ Planned |
| **7** | **Distributed Inference**| vLLM + Ray model scaling environment | ⬜ Planned |
| **8** | **ORKA Studio** | React Flow Visual Canvas & WebSocket Tracer | ⬜ Planned |
| **9** | **ORKA Intelligence** | Evaluation Engine, optimizations, metrics | ⬜ Planned |

---

## Milestone Release Log

### `v0.5.0-memory` (Phase 5 Milestone)
- Implemented `orka-memory` coordinating 4 memory tiers:
  - **Tier 1 (Session)**: Redis-compatible in-memory context scratchpad with TTL & chat history.
  - **Tier 2 (Relational)**: PostgreSQL / SQLite ACID transactional run tracking, task execution records, and entity persistence.
  - **Tier 3 (Knowledge Graph)**: Neo4j-compatible topological execution lineage, BFS traversal, Cypher statement export, and ASCII rendering.
  - **Tier 4 (Semantic Vector)**: Qdrant wire-compatible 128-dimensional dense vector store with cosine similarity and payload metadata filtering.
- Implemented `TripleMemoryEngine` unified orchestration facade.
- Integrated multi-tier memory with `orka-agents` (`MultiAgentOrchestrator`) and `orka-core` REST endpoints (`/api/v1/memory/*`).
- Verified 100% operational success via `execute_all_slices.py` (Slices 0 through 5).

### `v0.0.0-design`
- Establish system architecture blueprints.
- Complete C4 diagram drafts.
- Issue initial ADR-0001 (Qdrant), ADR-0002 (Redpanda), ADR-0003 (Temporal).
- Finalize RFC-0001 (Workflow DSL Schema).
