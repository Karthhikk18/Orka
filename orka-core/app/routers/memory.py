from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.memory import get_memory_engine
from app.models import User
from app.auth.dependencies import get_current_active_user

router = APIRouter(prefix="/memory", tags=["Memory Engine"])

class IndexDocumentRequest(BaseModel):
    doc_id: str
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)

class SemanticSearchRequest(BaseModel):
    query_text: str
    limit: int = 5
    filters: Optional[Dict[str, Any]] = None
    min_score: float = 0.0

class RememberWorkflowRequest(BaseModel):
    run_id: str
    goal: str
    tasks: List[Dict[str, Any]]
    results: Optional[List[Dict[str, Any]]] = None
    status: str = "completed"
    cost_usd: float = 0.0
    duration_sec: float = 0.0

@router.post("/semantic/index")
def index_vector_document(
    req: IndexDocumentRequest,
    current_user: User = Depends(get_current_active_user)
):
    """Index code, execution logs, or documentation into semantic vector memory."""
    engine = get_memory_engine()
    doc = engine.semantic.index_document(
        doc_id=req.doc_id,
        content=req.content,
        metadata=req.metadata
    )
    return {
        "status": "indexed",
        "doc_id": doc.doc_id,
        "vector_dimensions": len(doc.vector or []),
        "total_documents": engine.semantic.count()
    }

@router.post("/semantic/search")
def search_semantic_memory(
    req: SemanticSearchRequest,
    current_user: User = Depends(get_current_active_user)
):
    """Perform cosine similarity vector search across indexed knowledge."""
    engine = get_memory_engine()
    docs = engine.semantic.search(
        query_text=req.query_text,
        limit=req.limit,
        filters=req.filters,
        min_score=req.min_score
    )
    return {
        "query": req.query_text,
        "results_count": len(docs),
        "results": [
            {
                "doc_id": d.doc_id,
                "content": d.content,
                "metadata": d.metadata,
                "similarity_score": d.similarity_score
            }
            for d in docs
        ]
    }

@router.get("/graph/{run_id}")
def get_graph_lineage(
    run_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Fetch knowledge graph topological lineage for a given workflow run."""
    engine = get_memory_engine()
    lineage = engine.recall_workflow_lineage(run_id)
    return {
        "run_id": run_id,
        "nodes_count": len(lineage.nodes),
        "edges_count": len(lineage.edges),
        "lineage": lineage.model_dump() if hasattr(lineage, "model_dump") else lineage.dict()
    }

@router.get("/graph/{run_id}/ascii")
def get_graph_ascii(
    run_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Render execution graph as an ASCII hierarchy."""
    engine = get_memory_engine()
    ascii_tree = engine.graph.render_ascii_lineage(run_id)
    return {
        "run_id": run_id,
        "ascii_tree": ascii_tree
    }

@router.get("/session/{session_id}")
def get_session_memory(
    session_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Fetch session context scratchpad and conversation history."""
    engine = get_memory_engine()
    session = engine.session.get_session(session_id)
    history = engine.session.get_history(session_id)
    return {
        "session_id": session_id,
        "state": session.data if session else {},
        "ttl_seconds": session.ttl_seconds if session else 0,
        "history": history
    }

@router.get("/snapshot/{run_id}")
def get_unified_snapshot(
    run_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Retrieve full 4-tier unified memory snapshot (Session, Relational, Graph, Semantic)."""
    engine = get_memory_engine()
    snapshot = engine.get_unified_snapshot(run_id)
    return {
        "run_id": run_id,
        "snapshot": snapshot.model_dump() if hasattr(snapshot, "model_dump") else snapshot.dict()
    }

@router.post("/remember")
def remember_workflow(
    req: RememberWorkflowRequest,
    current_user: User = Depends(get_current_active_user)
):
    """Commit multi-tier memory records atomically for a workflow execution."""
    engine = get_memory_engine()
    res = engine.remember_workflow_execution(
        run_id=req.run_id,
        goal=req.goal,
        tasks=req.tasks,
        results=req.results,
        status=req.status,
        cost_usd=req.cost_usd,
        duration_sec=req.duration_sec
    )
    return res
