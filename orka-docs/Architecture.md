# ORKA System Architecture (C4 Model)

This document details the system design of ORKA using C4 diagrams.

---

## 1. System Context Diagram

```mermaid
graph TD
    User([Developer / Operator]) -->|Configures & Monitors| Orka[ORKA Platform]
    Orka -->|Reads Code & Runs PRs| GitHub[GitHub API]
    Orka -->|Queries Docs / Vectors| OpenLLM[External LLM Providers]
    Orka -->|Deploys Services| Infra[Target Cloud Infrastructure]
    Orka -->|Sends Notifications| Slack[Slack / Communication Channels]
```

---

## 2. Container Diagram (ORKA Platform)

```mermaid
graph TB
    subgraph Frontend [User Interface]
        Dashboard[Next.js Dashboard - port 3000]
        Studio[ORKA Studio React Flow - port 3000]
    end

    subgraph Backend [Application Services]
        Gateway[FastAPI API Gateway - port 8000]
        Workflow[ORKA Workflow Compiler & Simulator - port 8001]
        Scheduler[Workflow Scheduler & Policy Engine]
    end

    subgraph Messaging [Message Broker & State Engine]
        Redpanda[(Redpanda / Kafka Broker)]
        Temporal[Temporal Orchestrator Engine]
    end

    subgraph Memory [Triple Memory Engine]
        Postgres[(PostgreSQL Relational DB)]
        Neo4j[(Neo4j Graph Database)]
        Qdrant[(Qdrant Vector Database)]
    end

    subgraph Agents [Agent System]
        Orchestrator[Multi-Agent Orchestrator]
        Planner[Planner Agent Plugin]
        Coder[Engineer Agent Plugin]
        QA[QA Agent Plugin]
    end

    subgraph Security [Secrets Layer]
        Vault[(HashiCorp Vault)]
    end

    %% Routing Flows
    Dashboard & Studio -->|REST / WebSockets| Gateway
    Gateway -->|Verify Credentials| Vault
    Gateway -->|Submit Tasks / Query Runs| Postgres
    Gateway -->|Compile Goals| Workflow
    Workflow -->|Trigger Jobs| Scheduler
    Scheduler -->|Coordinate Actions| Temporal
    Temporal -->|State Events| Redpanda
    Redpanda -->|Subscribes Tasks| Orchestrator
    Orchestrator -->|Dynamic Selection| Planner & Coder & QA
    Planner & Coder & QA -->|Queries Memory| Qdrant & Neo4j
    Planner & Coder & QA -->|State logs| Redpanda
```

---

## 3. Component Diagram (ORKA Workflow Engine & Agent Registry)

```mermaid
graph TB
    subgraph orka-workflow [Workflow Package]
        DSLCompiler[DSL Compiler]
        Simulator[Execution Simulator]
        PolicyEvaluator[Policy Engine]
    end

    subgraph orka-agents [Agent Package]
        AgentRegistry[Agent Registry]
        PluginLoader[Dynamic Plugin Loader]
        BaseAgent[Base Agent Interface]
    end

    subgraph Databases [Memory & Event Store]
        EventStore[(Event Store - Postgres)]
        ExecGraph[(Execution Graph - Neo4j)]
    end

    %% Connections
    DSLCompiler -->|Produces DSL YAML| Simulator
    Simulator -->|Queries History| EventStore
    Simulator -->|Verifies Policies| PolicyEvaluator
    PolicyEvaluator -->|Fires Approval Check| Temporal[Temporal Activity]
    Temporal -->|Invokes| DynamicScheduler[Dynamic Agent Scheduler]
    DynamicScheduler -->|Queries Capabilities| AgentRegistry
    AgentRegistry -->|Matches Plugins| PluginLoader
    PluginLoader -->|Loads| BaseAgent
    BaseAgent -->|Emits State Changes| EventStore
    BaseAgent -->|Updates Nodes| ExecGraph
```

---

## 4. Architectural Decoupling Overview

- **REST Interface:** Used primarily by the frontend client (Next.js) to query histories, launch compiler goals, and submit human approvals to the gateway.
- **Message Broker (Redpanda):** Asynchronous communication channel between independent agents. When a task becomes ready, the scheduler publishes to Redpanda, and the designated agent processes the payload asynchronously.
- **State Machine (Temporal):** Manages the lifecycle of long-running execution graphs, retry schedules, and approval pauses.
- **Triple Storage:** Relational database manages structured schemas, Neo4j tracks caller/execution hierarchies, and Qdrant performs fast semantic search over memory.
