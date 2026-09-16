from orka_memory.vector import SemanticMemoryStore, LocalEmbeddingEncoder, cosine_similarity

def test_local_embedding_encoder():
    encoder = LocalEmbeddingEncoder(dimensions=128)
    vec1 = encoder.encode("fastapi rest api endpoint for machine learning")
    vec2 = encoder.encode("fastapi rest api route for deep learning models")
    vec3 = encoder.encode("baking chocolate cake in the oven recipe")

    assert len(vec1) == 128
    sim_close = cosine_similarity(vec1, vec2)
    sim_distant = cosine_similarity(vec1, vec3)

    assert sim_close > sim_distant
    assert sim_close > 0.3

def test_semantic_memory_indexing_and_search():
    store = SemanticMemoryStore()

    store.index_document(
        doc_id="doc-api",
        content="ORKA workflow orchestrator handles multi-agent task execution and graph scheduling",
        metadata={"category": "architecture", "component": "workflow"}
    )
    store.index_document(
        doc_id="doc-auth",
        content="OAuth2 JWT authentication bearer tokens with role based access control",
        metadata={"category": "security", "component": "core"}
    )
    store.index_document(
        doc_id="doc-db",
        content="PostgreSQL relational database schema migration with Alembic",
        metadata={"category": "database", "component": "storage"}
    )

    assert store.count() == 3

    # Search without filters
    results = store.search("multi-agent workflow scheduling", limit=2)
    assert len(results) > 0
    assert results[0].doc_id == "doc-api"
    assert results[0].similarity_score is not None

    # Search with metadata filter
    sec_results = store.search("authentication tokens", filters={"category": "security"})
    assert len(sec_results) == 1
    assert sec_results[0].doc_id == "doc-auth"

def test_semantic_memory_delete():
    store = SemanticMemoryStore()
    store.index_document("doc-1", "test content")
    assert store.count() == 1

    deleted = store.delete_document("doc-1")
    assert deleted is True
    assert store.count() == 0
    assert store.get_document("doc-1") is None
