from typing import Dict, Any, List, Optional
from orka_memory.schemas import (
    UnifiedMemorySnapshot,
    VectorDocument,
    GraphLineage,
    SessionState,
    RelationalRecord
)
from orka_memory.session import SessionMemoryStore
from orka_memory.relational import RelationalMemoryStore
from orka_memory.graph import GraphMemoryStore
from orka_memory.vector import SemanticMemoryStore

class TripleMemoryEngine:
    """
    Unified Orchestration Facade for ORKA Multi-Tier Memory (Pillar 5).
    Coordinates:
      1. Session Memory (Redis-compatible context scratchpad)
      2. Relational Memory (PostgreSQL ACID execution data)
      3. Knowledge Graph (Neo4j execution topology & agent call trees)
      4. Semantic Memory (Qdrant vector embeddings & similarity search)
    """
    def __init__(
        self,
        db_url: str = "sqlite:///:memory:",
        redis_url: Optional[str] = None,
        neo4j_uri: Optional[str] = None,
        qdrant_url: Optional[str] = None
    ):
        self.session = SessionMemoryStore(redis_url=redis_url)
        self.relational = RelationalMemoryStore(db_url=db_url)
        self.graph = GraphMemoryStore(neo4j_uri=neo4j_uri)
        self.semantic = SemanticMemoryStore(qdrant_url=qdrant_url)

    def remember_workflow_execution(
        self,
        run_id: str,
        goal: str,
        tasks: List[Dict[str, Any]],
        results: Optional[List[Dict[str, Any]]] = None,
        status: str = "completed",
        cost_usd: float = 0.0,
        duration_sec: float = 0.0
    ) -> Dict[str, Any]:
        """
        Atomic multi-tier memory commitment:
        - Relational: saves run and individual task executions
        - Graph: constructs topology (Workflow -> Tasks -> Dependencies)
        - Semantic: indexes task results and output code
        - Session: updates run context
        """
        # 1. Relational Tier
        self.relational.record_run(run_id=run_id, goal=goal, status=status)
        self.relational.update_run(run_id=run_id, status=status, cost_usd=cost_usd, duration_sec=duration_sec)

        # 2. Graph Tier: Add Workflow Root Node
        self.graph.add_node(node_id=run_id, node_type="workflow", properties={"goal": goal, "status": status})

        # 3. Tasks & Graph Dependencies
        results_map = {r.get("task_id"): r for r in (results or [])}

        for task in tasks:
            tid = task.get("id") or task.get("task_id")
            tname = task.get("name") or tid
            tcap = task.get("capability") or "unknown"
            tres = results_map.get(tid, {})

            # Record in relational
            self.relational.record_task_execution(
                task_id=tid,
                run_id=run_id,
                name=tname,
                capability=str(tcap),
                status_code=tres.get("status_code", 0),
                duration_sec=tres.get("duration_sec", 0.0),
                stdout=tres.get("stdout", ""),
                metadata=tres.get("metadata", {})
            )

            # Record in graph
            self.graph.add_node(
                node_id=f"{run_id}:{tid}",
                node_type="task",
                properties={"name": tname, "capability": str(tcap), "status": tres.get("status_code", 0)}
            )
            self.graph.add_edge(source_id=run_id, target_id=f"{run_id}:{tid}", relation_type="CONTAINS_TASK")

            # Graph dependencies
            for dep_id in task.get("depends_on", []):
                self.graph.add_edge(source_id=f"{run_id}:{dep_id}", target_id=f"{run_id}:{tid}", relation_type="DEPENDS_ON")

            # 4. Semantic Tier: Index task outputs for future similarity queries
            if tres.get("stdout"):
                self.semantic.index_document(
                    doc_id=f"{run_id}:{tid}",
                    content=f"Task: {tname} [{tcap}]. Output: {tres.get('stdout')}",
                    metadata={"run_id": run_id, "task_id": tid, "capability": str(tcap)}
                )

        # 5. Session Tier: Cache summary
        self.session.set(
            session_id=run_id,
            key="summary",
            value={"run_id": run_id, "goal": goal, "tasks_count": len(tasks), "status": status}
        )

        return {
            "run_id": run_id,
            "status": status,
            "tasks_indexed": len(tasks),
            "graph_nodes": len(self.graph._nodes),
            "vectors_stored": self.semantic.count()
        }

    def recall_similar_solutions(self, query_text: str, limit: int = 3) -> List[VectorDocument]:
        """Query semantic memory for relevant past executions or solutions."""
        return self.semantic.search(query_text=query_text, limit=limit)

    def recall_workflow_lineage(self, run_id: str) -> GraphLineage:
        """Fetch topological execution DAG and agent handoffs."""
        return self.graph.get_lineage(root_id=run_id)

    def get_unified_snapshot(self, run_id: str) -> UnifiedMemorySnapshot:
        """Consolidate current memory state across all 4 tiers for a given run."""
        session_state = self.session.get_session(session_id=run_id)
        relational_tasks = self.relational.get_task_executions(run_id=run_id)
        lineage = self.graph.get_lineage(root_id=run_id)
        similar_docs = self.semantic.search(query_text=run_id, limit=5)

        relational_records = [
            RelationalRecord(
                record_id=f"{run_id}:{t['task_id']}",
                run_id=run_id,
                entity_type="task_execution",
                attributes=t
            )
            for t in relational_tasks
        ]
        entities = self.relational.query_entities(run_id=run_id)
        for ent in entities:
            relational_records.append(
                RelationalRecord(
                    record_id=ent["entity_id"],
                    run_id=run_id,
                    entity_type=ent["entity_type"],
                    attributes=ent["attributes"]
                )
            )

        return UnifiedMemorySnapshot(
            session=session_state,
            relational_records=relational_records,
            graph_lineage=lineage,
            semantic_results=similar_docs
        )
