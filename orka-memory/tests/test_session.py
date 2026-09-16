import time
from orka_memory.session import SessionMemoryStore

def test_session_store_basic():
    store = SessionMemoryStore()
    store.set("sess-1", "user", "alice")
    store.set("sess-1", "role", "admin")

    assert store.get("sess-1", "user") == "alice"
    assert store.get("sess-1", "role") == "admin"
    assert store.get("sess-1", "missing", "default_val") == "default_val"

    session = store.get_session("sess-1")
    assert session is not None
    assert session.session_id == "sess-1"
    assert session.data["user"] == "alice"

def test_session_store_ttl_expiration():
    store = SessionMemoryStore()
    store.set("sess-temp", "token", "xyz123", ttl_seconds=1)
    assert store.get("sess-temp", "token") == "xyz123"

    time.sleep(1.2)
    assert store.get("sess-temp", "token") is None
    assert store.get_session("sess-temp") is None

def test_session_history():
    store = SessionMemoryStore()
    store.append_history("sess-chat", {"sender": "user", "msg": "hello"})
    store.append_history("sess-chat", {"sender": "assistant", "msg": "hi there"})

    hist = store.get_history("sess-chat")
    assert len(hist) == 2
    assert hist[0]["msg"] == "hello"
    assert hist[1]["msg"] == "hi there"

def test_session_delete_and_clear():
    store = SessionMemoryStore()
    store.set("s1", "a", 1)
    store.set("s2", "b", 2)
    assert store.delete_session("s1") is True
    assert store.get("s1", "a") is None
    assert store.get("s2", "b") == 2

    store.clear()
    assert store.get("s2", "b") is None
