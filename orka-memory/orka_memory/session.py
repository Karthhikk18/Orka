import time
from typing import Dict, Any, Optional, List
from orka_memory.schemas import SessionState

class SessionMemoryStore:
    """
    Tier 1 Memory: Session & Context Cache (Redis-compatible).
    Provides rapid key-value storage and conversation scratchpad with TTL support.
    """
    def __init__(self, redis_url: Optional[str] = None):
        self.redis_url = redis_url
        self._memory_cache: Dict[str, Dict[str, Any]] = {}
        self._expiry_cache: Dict[str, float] = {}
        self._history_cache: Dict[str, List[Dict[str, Any]]] = {}

    def _is_expired(self, session_id: str) -> bool:
        if session_id in self._expiry_cache:
            if time.time() > self._expiry_cache[session_id]:
                self.delete_session(session_id)
                return True
        return False

    def set(self, session_id: str, key: str, value: Any, ttl_seconds: int = 3600):
        """Store a key-value attribute inside a session."""
        self._is_expired(session_id)
        if session_id not in self._memory_cache:
            self._memory_cache[session_id] = {}
        self._memory_cache[session_id][key] = value
        self._expiry_cache[session_id] = time.time() + ttl_seconds

    def get(self, session_id: str, key: str, default: Any = None) -> Any:
        """Retrieve a key from a session."""
        if self._is_expired(session_id):
            return default
        return self._memory_cache.get(session_id, {}).get(key, default)

    def get_session(self, session_id: str) -> Optional[SessionState]:
        """Fetch entire session state."""
        if self._is_expired(session_id) or session_id not in self._memory_cache:
            return None
        return SessionState(
            session_id=session_id,
            data=dict(self._memory_cache[session_id]),
            ttl_seconds=int(max(0, self._expiry_cache.get(session_id, time.time()) - time.time()))
        )

    def append_history(self, session_id: str, entry: Dict[str, Any]):
        """Append an event/message to the session conversation history."""
        self._is_expired(session_id)
        if session_id not in self._history_cache:
            self._history_cache[session_id] = []
        self._history_cache[session_id].append(entry)

    def get_history(self, session_id: str) -> List[Dict[str, Any]]:
        """Retrieve chronological history for a session."""
        if self._is_expired(session_id):
            return []
        return list(self._history_cache.get(session_id, []))

    def delete_session(self, session_id: str) -> bool:
        """Clear session state and expiration records."""
        deleted = False
        if session_id in self._memory_cache:
            del self._memory_cache[session_id]
            deleted = True
        if session_id in self._expiry_cache:
            del self._expiry_cache[session_id]
        if session_id in self._history_cache:
            del self._history_cache[session_id]
        return deleted

    def clear(self):
        """Flush all sessions."""
        self._memory_cache.clear()
        self._expiry_cache.clear()
        self._history_cache.clear()
