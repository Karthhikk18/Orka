from typing import Dict, Any, List, Optional, Set
from orka_memory.schemas import GraphNode, GraphEdge, GraphLineage

class GraphMemoryStore:
    """
    Tier 3 Memory: Knowledge Graph (Neo4j-compatible).
    Maintains graph topology of workflow runs, task dependencies, agent collaboration, and artifact lineage.
    Includes in-memory graph index with Cypher query generation for Neo4j synchronization.
    """
    def __init__(self, neo4j_uri: Optional[str] = None, neo4j_auth: Optional[tuple] = None):
        self.neo4j_uri = neo4j_uri
        self.neo4j_auth = neo4j_auth
        self._nodes: Dict[str, GraphNode] = {}
        self._edges: List[GraphEdge] = []
        self._adj_out: Dict[str, List[GraphEdge]] = {}
        self._adj_in: Dict[str, List[GraphEdge]] = {}

    def add_node(self, node_id: str, node_type: str, properties: Optional[Dict[str, Any]] = None) -> GraphNode:
        """Create or update a node in the knowledge graph."""
        node = GraphNode(node_id=node_id, node_type=node_type, properties=properties or {})
        self._nodes[node_id] = node
        if node_id not in self._adj_out:
            self._adj_out[node_id] = []
        if node_id not in self._adj_in:
            self._adj_in[node_id] = []
        return node

    def add_edge(self, source_id: str, target_id: str, relation_type: str, properties: Optional[Dict[str, Any]] = None) -> GraphEdge:
        """Create a directed edge between two nodes."""
        if source_id not in self._nodes:
            self.add_node(source_id, "unknown")
        if target_id not in self._nodes:
            self.add_node(target_id, "unknown")

        edge = GraphEdge(source_id=source_id, target_id=target_id, relation_type=relation_type, properties=properties or {})
        self._edges.append(edge)
        self._adj_out[source_id].append(edge)
        self._adj_in[target_id].append(edge)
        return edge

    def get_node(self, node_id: str) -> Optional[GraphNode]:
        """Fetch a specific node by ID."""
        return self._nodes.get(node_id)

    def get_downstream_nodes(self, node_id: str, relation_type: Optional[str] = None) -> List[GraphNode]:
        """Fetch all target nodes outgoing from this node."""
        outgoing = self._adj_out.get(node_id, [])
        results = []
        for edge in outgoing:
            if relation_type is None or edge.relation_type == relation_type:
                target = self._nodes.get(edge.target_id)
                if target:
                    results.append(target)
        return results

    def get_upstream_nodes(self, node_id: str, relation_type: Optional[str] = None) -> List[GraphNode]:
        """Fetch all source nodes incoming to this node."""
        incoming = self._adj_in.get(node_id, [])
        results = []
        for edge in incoming:
            if relation_type is None or edge.relation_type == relation_type:
                source = self._nodes.get(edge.source_id)
                if source:
                    results.append(source)
        return results

    def get_lineage(self, root_id: str) -> GraphLineage:
        """Traverse connected component starting from root_id via BFS."""
        visited_nodes: Set[str] = set()
        queue = [root_id]
        matched_edges: List[GraphEdge] = []

        while queue:
            curr = queue.pop(0)
            if curr in visited_nodes or curr not in self._nodes:
                continue
            visited_nodes.add(curr)
            for edge in self._adj_out.get(curr, []):
                matched_edges.append(edge)
                if edge.target_id not in visited_nodes:
                    queue.append(edge.target_id)

        nodes = [self._nodes[nid] for nid in visited_nodes if nid in self._nodes]
        return GraphLineage(nodes=nodes, edges=matched_edges)

    def export_cypher(self) -> List[str]:
        """Generate Cypher statements to replicate the graph in Neo4j."""
        cypher_stmts = []
        for node in self._nodes.values():
            props_str = ", ".join([f"{k}: '{v}'" if isinstance(v, str) else f"{k}: {v}" for k, v in node.properties.items()])
            cypher_stmts.append(f"MERGE (n:{node.node_type.capitalize()} {{id: '{node.node_id}'}}) SET n += {{{props_str}}};")
        
        for edge in self._edges:
            cypher_stmts.append(
                f"MATCH (a {{id: '{edge.source_id}'}}), (b {{id: '{edge.target_id}'}}) "
                f"MERGE (a)-[:{edge.relation_type}]->(b);"
            )
        return cypher_stmts

    def render_ascii_lineage(self, root_id: str, depth: int = 0, visited: Optional[Set[str]] = None) -> str:
        """Render a readable ASCII tree of execution topology."""
        if visited is None:
            visited = set()
        
        node = self._nodes.get(root_id)
        if not node:
            return f"[{root_id} (missing)]"
        
        visited.add(root_id)
        indent = "  " * depth
        prefix = "└── " if depth > 0 else ""
        lines = [f"{indent}{prefix}[{node.node_type.upper()}] {node.node_id} ({node.properties.get('name', '')})"]
        
        for edge in self._adj_out.get(root_id, []):
            if edge.target_id not in visited:
                child_tree = self.render_ascii_lineage(edge.target_id, depth + 1, visited)
                lines.append(f"{indent}    │ ({edge.relation_type})")
                lines.append(child_tree)
                
        return "\n".join(lines)
