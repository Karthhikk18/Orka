from enum import Enum
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, Field

class MemoryTier(str, Enum):
    SESSION = "session"
    RELATIONAL = "relational"
    GRAPH = "graph"
    SEMANTIC = "semantic"

class SessionState(BaseModel):
    session_id: str
    data: Dict[str, Any] = Field(default_factory=dict)
    ttl_seconds: int = 3600
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class RelationalRecord(BaseModel):
    record_id: str
    run_id: str
    entity_type: str
    attributes: Dict[str, Any] = Field(default_factory=dict)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class GraphNode(BaseModel):
    node_id: str
    node_type: str  # e.g., "workflow", "task", "agent", "artifact"
    properties: Dict[str, Any] = Field(default_factory=dict)

class GraphEdge(BaseModel):
    source_id: str
    target_id: str
    relation_type: str  # e.g., "EXECUTES", "DEPENDS_ON", "PRODUCES", "CALLS"
    properties: Dict[str, Any] = Field(default_factory=dict)

class GraphLineage(BaseModel):
    nodes: List[GraphNode] = Field(default_factory=list)
    edges: List[GraphEdge] = Field(default_factory=list)

class VectorDocument(BaseModel):
    doc_id: str
    content: str
    vector: Optional[List[float]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    similarity_score: Optional[float] = None

class SemanticQuery(BaseModel):
    query_text: str
    limit: int = 5
    filters: Optional[Dict[str, Any]] = None
    min_score: float = 0.0

class UnifiedMemorySnapshot(BaseModel):
    session: Optional[SessionState] = None
    relational_records: List[RelationalRecord] = Field(default_factory=list)
    graph_lineage: Optional[GraphLineage] = None
    semantic_results: List[VectorDocument] = Field(default_factory=list)
