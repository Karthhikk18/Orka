# ORKA — Autonomous AI Execution Platform

ORKA is an experimental platform for defining, compiling, executing, and inspecting AI-assisted workflows. The repository contains Python packages for workflow compilation and execution, agent orchestration, memory integrations, a FastAPI service, and a React-based studio.

> **Project status:** Active development. This repository contains working components and tests, but the full platform described in the vision is not yet complete. Treat roadmap items as planned until implemented and verified.

## What is in this repository

| Component | Location | Responsibility |
|---|---|---|
| Core API | `orka-core/` | FastAPI application, authentication, organizations, projects, workflow runs, and memory routes |
| Workflow engine | `orka-workflow/` | Workflow DSL, compilation, simulation, execution, event handling, and replay |
| Agent runtime | `orka-agents/` | Agent abstractions, registry, orchestration, and worker implementation |
| Memory package | `orka-memory/` | Relational, graph, vector, and session-oriented memory interfaces |
| Studio | `orka-studio/` | React/Vite frontend for interacting with ORKA |
| Architecture docs | `orka-docs/` | Architecture, ADRs, RFCs, and threat model |

## Architecture

```mermaid
flowchart TD
    UI[ORKA Studio] --> API[ORKA Core API]
    API --> WF[Workflow Compiler and Executor]
    API --> AG[Agent Orchestrator]
    API --> MEM[Memory Interfaces]
    WF --> EVENTS[Workflow Events and Replay]
    AG --> EVENTS
    MEM --> DB[(Configured Storage Services)]
```

The diagram shows the intended relationships between repository components; it does not imply that every external service or distributed deployment path is fully integrated.

## Technology

- **Backend:** Python, FastAPI, SQLModel
- **Workflow:** Python, Pydantic, custom workflow DSL and execution components
- **Agents:** Python agent abstractions and orchestration
- **Memory:** PostgreSQL/SQLite-oriented relational support, Neo4j graph support, Qdrant vector support, and Redis integration
- **Frontend:** React and Vite
- **Local infrastructure:** Docker Compose services for PostgreSQL, Redis, Redpanda, Qdrant, Neo4j, and Temporal

## Repository documentation

- [Product vision](VISION.md)
- [Development roadmap](ROADMAP.md)
- [Engineering guidelines](ENGINEERING.md)
- [Architecture](orka-docs/Architecture.md)
- [Threat model](orka-docs/ThreatModel.md)
- [Phase 0–1 summary](PHASE_0_1_SUMMARY.md)
- [Architecture decision records](orka-docs/ADR/)
- [Request for comments](orka-docs/RFC/)

## Local infrastructure

Install Docker Desktop or Docker Engine with the Compose plugin, then start the supporting services:

```bash
docker compose up -d
docker compose ps
```

The Compose file exposes service ports for local development. Its credentials are development defaults only; do not reuse them in a shared or production environment. Stop the services with:

```bash
docker compose down
```

To remove local persisted data as well, use `docker compose down -v`. This deletes the named development volumes.

## Python packages and tests

The Python components are maintained as separate Poetry projects. For a component:

```bash
cd orka-workflow
poetry install
poetry run pytest
```

The same pattern applies to `orka-core`, `orka-agents`, and `orka-memory`. Install each package's dependencies in its own directory before running its tests.

To start the core API after installing its dependencies:

```bash
cd orka-core
poetry run uvicorn app.main:app --reload
```

The API's OpenAPI document is available at `/api/v1/openapi.json` while the service is running.

## Configuration and security

Configure secrets and service URLs through environment variables. Never commit real API keys, database passwords, or signing secrets. The current codebase includes development defaults in some configuration paths; replace these before exposing a deployment to the internet.

## Development priorities

1. Consolidate package installation and root-level developer commands.
2. Validate the end-to-end workflow execution path with integration tests.
3. Make external service integrations configurable and fail clearly when unavailable.
4. Add reproducible API and frontend setup instructions.
5. Track completed capabilities separately from planned architecture.

## License

No license file is currently present in this repository. Unless a license is added, standard copyright restrictions apply.
