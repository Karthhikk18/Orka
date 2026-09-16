import sys
import os
from pathlib import Path
from typing import Optional

memory_pkg_path = Path(__file__).resolve().parents[2] / "orka-memory"
if str(memory_pkg_path) not in sys.path:
    sys.path.insert(0, str(memory_pkg_path))

from orka_memory import TripleMemoryEngine

_memory_engine_instance: Optional[TripleMemoryEngine] = None

def get_memory_engine() -> TripleMemoryEngine:
    global _memory_engine_instance
    if _memory_engine_instance is None:
        # Check environment or use local sqlite file for relational store
        db_path = Path(__file__).resolve().parents[1] / "orka_memory.db"
        db_url = os.getenv("ORKA_MEMORY_DB_URL", f"sqlite:///{db_path}")
        redis_url = os.getenv("REDIS_URL", None)
        qdrant_url = os.getenv("QDRANT_URL", None)
        neo4j_uri = os.getenv("NEO4J_URI", None)
        _memory_engine_instance = TripleMemoryEngine(
            db_url=db_url,
            redis_url=redis_url,
            neo4j_uri=neo4j_uri,
            qdrant_url=qdrant_url
        )
    return _memory_engine_instance
