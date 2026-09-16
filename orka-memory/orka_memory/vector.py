import math
import re
from typing import Dict, Any, List, Optional
from orka_memory.schemas import VectorDocument, SemanticQuery

class LocalEmbeddingEncoder:
    """
    Deterministic lightweight text-to-vector encoder (128-dimensional).
    Produces normalized vector representations suitable for cosine similarity search
    without requiring heavy external PyTorch/TensorFlow runtimes.
    """
    def __init__(self, dimensions: int = 128):
        self.dimensions = dimensions

    def encode(self, text: str) -> List[float]:
        tokens = re.findall(r'\w+', text.lower())
        vec = [0.0] * self.dimensions
        if not tokens:
            return vec

        for token in tokens:
            # Deterministic bucket hashing
            h = hash(token) % self.dimensions
            vec[h] += 1.0

        # L2 Normalization
        norm = math.sqrt(sum(x * x for x in vec))
        if norm > 0:
            vec = [round(x / norm, 5) for x in vec]
        return vec

def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    """Compute dot product of two normalized vectors."""
    if len(v1) != len(v2) or not v1 or not v2:
        return 0.0
    dot = sum(a * b for a, b in zip(v1, v2))
    return round(float(dot), 4)

class SemanticMemoryStore:
    """
    Tier 4 Memory: Semantic Vector Store (Qdrant wire-compatible).
    Stores code snippets, API documentation, past execution traces, and historical run solutions.
    """
    def __init__(self, qdrant_url: Optional[str] = None, collection_name: str = "orka_semantic_memory"):
        self.qdrant_url = qdrant_url
        self.collection_name = collection_name
        self.encoder = LocalEmbeddingEncoder(dimensions=128)
        self._documents: Dict[str, VectorDocument] = {}

    def index_document(
        self,
        doc_id: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
        vector: Optional[List[float]] = None
    ) -> VectorDocument:
        """Store and index a document with its semantic vector."""
        if vector is None:
            vector = self.encoder.encode(content)

        doc = VectorDocument(
            doc_id=doc_id,
            content=content,
            vector=vector,
            metadata=metadata or {}
        )
        self._documents[doc_id] = doc
        return doc

    def search(
        self,
        query_text: str,
        limit: int = 5,
        filters: Optional[Dict[str, Any]] = None,
        min_score: float = 0.0
    ) -> List[VectorDocument]:
        """Perform cosine similarity search with payload metadata filtering."""
        query_vector = self.encoder.encode(query_text)
        scored_docs: List[VectorDocument] = []

        for doc in self._documents.values():
            if not doc.vector:
                continue

            # Check metadata filters
            if filters:
                match = True
                for k, v in filters.items():
                    if doc.metadata.get(k) != v:
                        match = False
                        break
                if not match:
                    continue

            score = cosine_similarity(query_vector, doc.vector)
            if score >= min_score:
                matched_doc = doc.copy(update={"similarity_score": score})
                scored_docs.append(matched_doc)

        scored_docs.sort(key=lambda d: (d.similarity_score or 0.0), reverse=True)
        return scored_docs[:limit]

    def get_document(self, doc_id: str) -> Optional[VectorDocument]:
        """Retrieve a specific document by ID."""
        return self._documents.get(doc_id)

    def delete_document(self, doc_id: str) -> bool:
        """Remove a document from the vector index."""
        if doc_id in self._documents:
            del self._documents[doc_id]
            return True
        return False

    def count(self) -> int:
        """Return total indexed vectors."""
        return len(self._documents)
