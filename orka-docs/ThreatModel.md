# ORKA Security Threat Model & Boundaries

This document analyzes security vectors, vulnerability profiles, and mitigation strategies for the ORKA platform.

---

## 1. Trust Boundaries

```text
       [ External Web / User UI ]
                  │
 ─────────────────┼───────────────── (Boundary 1: API Authentication)
                  ▼
         [ FastAPI API Gateway ]
                  │
 ─────────────────┼───────────────── (Boundary 2: Storage & Secrets)
                  ▼
   [ DBs / Vault Secrets Manager ]
                  │
 ─────────────────┼───────────────── (Boundary 3: Tool Execution / Sandbox)
                  ▼
       [ Docker / Shell Worker ]
```

---

## 2. Threat Analysis & Mitigations

### Threat A: Malicious Code Generation & Execution
- **Context:** An agent is tasked with writing and running scripts (e.g., executing test files, evaluating shell inputs). The LLM might generate destructive commands (e.g., `rm -rf /` or credentials scraping commands) due to jailbreaks or prompt injections.
- **Vulnerability:** Dynamic terminal tools executed directly on developer host machines.
- **Mitigation Strategy:**
  1. **Strict Sandboxing:** All code execution must run within ephemeral Docker containers isolated from the host namespace with limited execution times and memory caps.
  2. **Human Gates:** Any command modifying systems or deploying manifests requires human approval.

### Threat B: Credentials Leakage / Secrets Theft
- **Context:** Agents interact with external APIs (GitHub, Jira, AWS, Slack). Storing these API keys in application config files or relational databases exposes them to prompt injection extraction or database compromises.
- **Mitigation Strategy:**
  1. **Vault Integration:** Store API credentials inside **HashiCorp Vault**.
  2. **Scoped Policies:** Agents query keys via dynamic temporary access policies, and prompt-injection detection monitors outputs to ensure keys are not emitted in LLM strings.

### Threat C: Prompt Injection & Tool Hijacking
- **Context:** An agent reads external untrusted content (e.g., analyzing a public webpage or checking pull request files) containing indirect prompt instructions.
- **Mitigation Strategy:**
  1. **Separation of Instructions & Data:** Format agent system prompts to treat external file contents explicitly as untrusted data inputs.
  2. **Action Validation:** The Scheduler validates agent tool requests against the approved Orka DSL workflow. An agent cannot call a tool not explicitly listed in its task definition.

---

## 3. RBAC (Role-Based Access Control) Matrix

Access permissions for organization-level actions:

| Role | Manage API Keys | Approve Workflows | Run Simulations | Edit Policies | View Traces |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Owner** | Yes | Yes | Yes | Yes | Yes |
| **Admin** | Yes | Yes | Yes | No | Yes |
| **Member**| No | No | Yes | No | Yes |
| **Viewer**| No | No | No | No | Yes |
