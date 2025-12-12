"""
Graph class for maintaining graph structure with adjacency list representation.
"""

from typing import Dict, Set, List, Optional, Tuple
from collections import deque
from datetime import datetime

from src.edge import Edge


class Graph:
    """
    Undirected graph implementation using adjacency list representation.
    
    Supports edge insertions, deletions, and connectivity queries.
    """
    
    def __init__(self) -> None:
        """Initialize an empty graph."""
        self._adjacency_list: Dict[str, Dict[str, Edge]] = {}
        self._edges: Set[Tuple[str, str]] = set()
        self._num_edges: int = 0
    
    def add_edge(self, edge: Edge) -> bool:
        """
        Add an edge to the graph.
        
        Args:
            edge: Edge to add
            
        Returns:
            True if edge was added (new), False if it already existed
            
        Raises:
            ValueError: If edge is invalid
        """
        # Normalize for undirected graph
        u, v = edge.normalized()
        
        # Check if edge already exists
        if (u, v) in self._edges:
            return False
        
        # Add to adjacency lists
        if u not in self._adjacency_list:
            self._adjacency_list[u] = {}
        if v not in self._adjacency_list:
            self._adjacency_list[v] = {}
        
        self._adjacency_list[u][v] = edge
        self._adjacency_list[v][u] = edge
        self._edges.add((u, v))
        self._num_edges += 1
        
        return True
    
    def remove_edge(self, edge: Edge) -> bool:
        """
        Remove an edge from the graph.
        
        Args:
            edge: Edge to remove
            
        Returns:
            True if edge was removed, False if it didn't exist
        """
        u, v = edge.normalized()
        
        if (u, v) not in self._edges:
            return False
        
        # Remove from adjacency lists
        if u in self._adjacency_list and v in self._adjacency_list[u]:
            del self._adjacency_list[u][v]
        if v in self._adjacency_list and u in self._adjacency_list[v]:
            del self._adjacency_list[v][u]
        
        # Clean up empty adjacency lists
        if u in self._adjacency_list and len(self._adjacency_list[u]) == 0:
            del self._adjacency_list[u]
        if v in self._adjacency_list and len(self._adjacency_list[v]) == 0:
            del self._adjacency_list[v]
        
        self._edges.remove((u, v))
        self._num_edges -= 1
        
        return True
    
    def has_edge(self, source: str, target: str) -> bool:
        """
        Check if an edge exists between two nodes.
        
        Args:
            source: Source node
            target: Target node
            
        Returns:
            True if edge exists, False otherwise
        """
        u, v = Edge(source, target).normalized()
        return (u, v) in self._edges
    
    def get_edge(self, source: str, target: str) -> Optional[Edge]:
        """
        Get the edge between two nodes if it exists.
        
        Args:
            source: Source node
            target: Target node
            
        Returns:
            Edge if exists, None otherwise
        """
        u, v = Edge(source, target).normalized()
        if (u, v) in self._edges and u in self._adjacency_list:
            return self._adjacency_list[u].get(v)
        return None
    
    def get_neighbors(self, node: str) -> Set[str]:
        """
        Get all neighbors of a node.
        
        Args:
            node: Node identifier
            
        Returns:
            Set of neighbor node identifiers
        """
        if node not in self._adjacency_list:
            return set()
        return set(self._adjacency_list[node].keys())
    
    def get_all_edges(self) -> List[Edge]:
        """
        Get all edges in the graph.
        
        Returns:
            List of all edges
        """
        edges = []
        seen = set()
        for u, v in self._edges:
            if (u, v) not in seen:
                edge = self._adjacency_list[u][v]
                edges.append(edge)
                seen.add((u, v))
        return edges
    
    def get_nodes(self) -> Set[str]:
        """
        Get all nodes in the graph.
        
        Returns:
            Set of all node identifiers
        """
        return set(self._adjacency_list.keys())
    
    def num_nodes(self) -> int:
        """Get the number of nodes in the graph."""
        return len(self._adjacency_list)
    
    def num_edges(self) -> int:
        """Get the number of edges in the graph."""
        return self._num_edges
    
    def is_connected(self, source: str, target: str) -> bool:
        """
        Check if two nodes are connected using BFS.
        
        Args:
            source: Source node
            target: Target node
            
        Returns:
            True if nodes are connected, False otherwise
        """
        if source == target:
            return True
        
        if source not in self._adjacency_list or target not in self._adjacency_list:
            return False
        
        # BFS to find path
        visited: Set[str] = set()
        queue: deque = deque([source])
        visited.add(source)
        
        while queue:
            current = queue.popleft()
            
            if current == target:
                return True
            
            for neighbor in self._adjacency_list.get(current, {}).keys():
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        
        return False
    
    def get_connected_components(self) -> List[Set[str]]:
        """
        Get all connected components in the graph.
        
        Returns:
            List of sets, where each set contains nodes in one component
        """
        visited: Set[str] = set()
        components: List[Set[str]] = []
        
        for node in self._adjacency_list.keys():
            if node not in visited:
                # BFS to find component
                component: Set[str] = set()
                queue: deque = deque([node])
                visited.add(node)
                
                while queue:
                    current = queue.popleft()
                    component.add(current)
                    
                    for neighbor in self._adjacency_list.get(current, {}).keys():
                        if neighbor not in visited:
                            visited.add(neighbor)
                            queue.append(neighbor)
                
                components.append(component)
        
        return components
    
    def clear(self) -> None:
        """Clear all edges and nodes from the graph."""
        self._adjacency_list.clear()
        self._edges.clear()
        self._num_edges = 0
    
    def __repr__(self) -> str:
        """String representation of the graph."""
        return f"Graph(nodes={self.num_nodes()}, edges={self.num_edges()})"

