# ORKA Engineering Standards & Guidelines

This document outlines the coding standards, naming conventions, architectural design guidelines, and patterns to maintain consistency and quality across the ORKA platform.

---

## 1. Branching and Commits

### Branch Naming Conventions
- **Feature Branches:** `feat/slice-<number>-<feature-description>` (e.g., `feat/slice-1-auth-setup`)
- **Bug Fixes:** `fix/<description>` (e.g., `fix/jwt-expiration`)
- **Documentation:** `docs/<description>` (e.g., `docs/c4-diagrams`)

### Commit Messages
We follow the **Conventional Commits** specification:
```text
<type>(<scope>): <short summary>

[optional body]

[optional footer(s)]
```
**Types:**
- `feat`: A new feature (e.g., `feat(auth): add JWT generation endpoint`)
- `fix`: A bug fix (e.g., `fix(compiler): repair graph cycle detection`)
- `docs`: Documentation changes (e.g., `docs(rfc): draft DSL specification`)
- `refactor`: Code change that neither fixes a bug nor adds a feature
- `test`: Adding missing tests or correcting existing tests
- `chore`: Build steps, dependencies, tooling updates

---

## 2. Naming Conventions

### Python (`orka-core`, `orka-workflow`, `orka-agents`, etc.)
- **Variables/Functions/Methods:** `snake_case` (e.g., `get_current_user`)
- **Classes:** `PascalCase` (e.g., `WorkflowCompiler`)
- **Constants:** `UPPER_SNAKE_CASE` (e.g., `JWT_ALGORITHM`)
- **Modules/Packages:** `snake_case` (e.g., `auth_utils.py`)

### TypeScript/JavaScript (`orka-dashboard`, `orka-studio`)
- **Variables/Functions/Methods:** `camelCase` (e.g., `fetchActiveRuns`)
- **Components/Classes:** `PascalCase` (e.g., `WorkflowCanvas`)
- **Constants:** `UPPER_SNAKE_CASE` (e.g., `API_BASE_URL`)
- **Files/Folders:** `kebab-case` (e.g., `workflow-card.tsx`)

---

## 3. API Conventions

- All REST API endpoints must be versioned with the `/api/v1/` prefix.
- Use plural nouns for resource endpoints:
  - `/api/v1/users`
  - `/api/v1/workflows`
  - `/api/v1/agents`
- Use correct HTTP Verbs:
  - `GET`: Retrieve a resource or list of resources.
  - `POST`: Create a resource or trigger an action (e.g., `/api/v1/workflows/simulate`).
  - `PUT`: Replace a resource entirely.
  - `PATCH`: Partially update a resource.
  - `DELETE`: Delete a resource.
- **Payload Schema:** All API requests and responses must use Pydantic/TypeScript types to enforce structure.

---

## 4. Error Handling

- Never return generic `500 Internal Server Error` without capturing the root cause.
- Standardized Error payload returned by all API services:
  ```json
  {
    "error": {
      "code": "RESOURCE_NOT_FOUND",
      "message": "Workflow with ID wf_123 could not be found.",
      "details": {
        "id": "wf_123"
      }
    }
  }
  ```
- Define typed custom exceptions extending FastAPI HTTPExceptions:
  - `OrkaException` -> `AuthException`, `ValidationException`, `OrchestrationException`.

---

## 5. Logging Standards

- Use structured logging (JSON formatted logs in production, pretty console logs in local development).
- Do not log sensitive credentials, API keys, or raw JWT payload secrets.
- Always include context variables (`workflow_id`, `agent_name`, `task_id`) in structural logs to simplify trace mapping.
- Log levels:
  - `DEBUG`: Verbose details for diagnosing development loops.
  - `INFO`: Standard lifecycle events (e.g., `Workflow compilation successful`).
  - `WARNING`: Handled failures, recovery behaviors (e.g., `Temporal activity retry triggered`).
  - `ERROR`: System-level issues requiring manual attention or automated alerts.

---

## 6. Testing Philosophy

We follow the **Testing Pyramid**:
1. **Unit Tests:** Focus on single functions, utility modules, and class behaviors. (No DB connections or LLM API calls—always mock dependencies).
2. **Integration Tests:** Test multiple cooperating modules (e.g., endpoint hit -> DB transaction -> response structure). Use an in-memory/isolated SQLite or PostgreSQL test container.
3. **End-to-End Tests:** Verify end-to-end user paths (e.g., Frontend triggers execution simulator -> results displayed).
4. **Replay Tests:** Load execution logs into the Temporal Replay engine to assert deterministic outcomes.
