from orka_memory.graph import GraphMemoryStore

def test_graph_nodes_and_edges():
    store = GraphMemoryStore()
    
    node_a = store.add_node("node-1", "workflow", {"name": "deploy_prod"})
    node_b = store.add_node("node-2", "task", {"name": "run_tests"})
    edge = store.add_edge("node-1", "node-2", "CONTAINS")

    assert node_a.node_id == "node-1"
    assert node_b.node_type == "task"
    assert edge.relation_type == "CONTAINS"

    downstream = store.get_downstream_nodes("node-1")
    assert len(downstream) == 1
    assert downstream[0].node_id == "node-2"

    upstream = store.get_upstream_nodes("node-2")
    assert len(upstream) == 1
    assert upstream[0].node_id == "node-1"

def test_graph_lineage_traversal():
    store = GraphMemoryStore()
    store.add_node("wf-1", "workflow", {"goal": "build api"})
    store.add_node("t-1", "task", {"name": "plan"})
    store.add_node("t-2", "task", {"name": "code"})
    store.add_node("t-3", "task", {"name": "test"})

    store.add_edge("wf-1", "t-1", "EXECUTES")
    store.add_edge("t-1", "t-2", "DEPENDS_ON")
    store.add_edge("t-2", "t-3", "DEPENDS_ON")

    lineage = store.get_lineage(root_id="wf-1")
    assert len(lineage.nodes) == 4
    assert len(lineage.edges) == 3

def test_graph_cypher_export():
    store = GraphMemoryStore()
    store.add_node("agent-1", "agent", {"role": "Architect"})
    store.add_node("task-1", "task", {"name": "Design Schema"})
    store.add_edge("agent-1", "task-1", "PERFORMS")

    cypher = store.export_cypher()
    assert any("MERGE (n:Agent" in c for c in cypher)
    assert any("PERFORMS" in c for c in cypher)

def test_graph_ascii_lineage():
    store = GraphMemoryStore()
    store.add_node("root", "workflow", {"name": "Root Workflow"})
    store.add_node("c1", "task", {"name": "Child Task"})
    store.add_edge("root", "c1", "EXECUTES")

    ascii_rep = store.render_ascii_lineage("root")
    assert "[WORKFLOW] root" in ascii_rep
    assert "[TASK] c1" in ascii_rep
