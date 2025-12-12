"""
Single-level AGM connectivity sketch implementation.

Maintains a compressed spanning forest of the graph using L₀-sampler.
This is the core building block for the multi-level AGM sketch hierarchy.
"""

from typing import Set, List, Optional
import random

from src.edge import Edge
from src.l0_sampler import L0Sampler
from src.union_find import UnionFind


class ConnectivitySketch:
    """
    Single-level connectivity sketch that maintains a spanning forest.
    
    Uses L₀-sampler to sample edges and Union-Find to maintain connectivity.
    The spanning forest is a set of edges that form trees covering all nodes.
    """
    
    def __init__(self, seed: int = None) -> None:
        """
        Initialize an empty connectivity sketch.
        
        Args:
            seed: Optional random seed for reproducibility
        """
        self._l0_sampler = L0Sampler(seed=seed)
        self._union_find = UnionFind()
        self._spanning_forest: Set[tuple[str, str]] = set()
        # Store all edges seen (for potential replacement when deleting from forest)
        self._all_edges: Set[tuple[str, str]] = set()
        # Map normalized edge -> actual Edge object
        self._edge_map: dict[tuple[str, str], Edge] = {}
        self._seed = seed
    
    def _normalize_edge(self, edge: Edge) -> tuple[str, str]:
        """
        Normalize edge for consistent representation.
        
        Args:
            edge: Edge to normalize
            
        Returns:
            Normalized tuple (min_node, max_node)
        """
        return edge.normalized()
    
    def _add_edge_to_forest(self, edge: Edge, edge_tuple: tuple[str, str]) -> bool:
        """
        Try to add an edge to the spanning forest.
        Edge is added only if it connects two different components.
        
        Args:
            edge: Edge to add
            edge_tuple: Normalized edge tuple
            
        Returns:
            True if edge was added to forest, False if it would create a cycle
        """
        u, v = edge_tuple
        
        # Check if adding this edge would connect two different components
        if self._union_find.connected(u, v):
            # Would create a cycle, don't add to forest
            return False
        
        # Add to spanning forest
        self._spanning_forest.add(edge_tuple)
        self._union_find.union(u, v)
        return True
    
    def _remove_edge_from_forest(self, edge_tuple: tuple[str, str]) -> bool:
        """
        Remove an edge from the spanning forest.
        Note: This doesn't try to find a replacement edge (Option B from plan).
        
        Args:
            edge_tuple: Normalized edge tuple to remove
            
        Returns:
            True if edge was removed from forest, False if it wasn't in forest
        """
        if edge_tuple not in self._spanning_forest:
            return False
        
        # Remove from forest
        self._spanning_forest.remove(edge_tuple)
        
        # Note: We don't update Union-Find here because:
        # 1. Union-Find doesn't support efficient deletion
        # 2. We'll rebuild it when needed (in get_spanning_forest or queries)
        # For now, we'll rebuild Union-Find on demand
        
        return True
    
    def _rebuild_union_find(self) -> None:
        """
        Rebuild Union-Find structure from current spanning forest.
        Called after deletions to maintain correct connectivity information.
        """
        self._union_find.clear()
        
        # Rebuild from spanning forest
        for edge_tuple in self._spanning_forest:
            if edge_tuple in self._edge_map:
                edge = self._edge_map[edge_tuple]
                u, v = edge_tuple
                self._union_find.union(u, v)
    
    def insert(self, edge: Edge) -> bool:
        """
        Insert an edge into the sketch.
        
        Args:
            edge: Edge to insert
            
        Returns:
            True if edge was added (new), False if it already existed
        """
        edge_tuple = self._normalize_edge(edge)
        
        # Check if edge already exists
        if edge_tuple in self._all_edges:
            return False
        
        # Add to L₀-sampler
        self._l0_sampler.insert(edge)
        
        # Store edge
        self._all_edges.add(edge_tuple)
        self._edge_map[edge_tuple] = edge
        
        # Try to add to spanning forest (if it connects components)
        self._add_edge_to_forest(edge, edge_tuple)
        
        return True
    
    def delete(self, edge: Edge) -> bool:
        """
        Delete an edge from the sketch.
        
        Args:
            edge: Edge to delete
            
        Returns:
            True if edge was removed, False if it didn't exist
        """
        edge_tuple = self._normalize_edge(edge)
        
        if edge_tuple not in self._all_edges:
            return False
        
        # Remove from L₀-sampler
        self._l0_sampler.delete(edge)
        
        # Remove from all edges
        self._all_edges.remove(edge_tuple)
        if edge_tuple in self._edge_map:
            del self._edge_map[edge_tuple]
        
        # Remove from spanning forest if present
        was_in_forest = self._remove_edge_from_forest(edge_tuple)
        
        # Rebuild Union-Find if we removed from forest
        if was_in_forest:
            self._rebuild_union_find()
        
        return True
    
    def get_spanning_forest(self) -> List[Edge]:
        """
        Get all edges in the current spanning forest.
        
        Returns:
            List of edges in the spanning forest
        """
        forest_edges = []
        for edge_tuple in self._spanning_forest:
            if edge_tuple in self._edge_map:
                forest_edges.append(self._edge_map[edge_tuple])
        return forest_edges
    
    def is_connected(self, u: str, v: str) -> bool:
        """
        Check if two nodes are connected in the spanning forest.
        
        Args:
            u: First node identifier
            v: Second node identifier
            
        Returns:
            True if nodes are connected, False otherwise
        """
        # Ensure Union-Find is up to date
        if not self._spanning_forest:
            return u == v  # Same node is always connected
        
        return self._union_find.connected(u, v)
    
    def get_connected_components(self) -> List[Set[str]]:
        """
        Get all connected components based on the spanning forest.
        
        Returns:
            List of sets, where each set contains nodes in one component
        """
        components_dict = self._union_find.get_components()
        return list(components_dict.values())
    
    def get_sampled_edge(self) -> Optional[Edge]:
        """
        Get the current sample from L₀-sampler.
        
        Returns:
            Sampled edge, or None if sampler is empty
        """
        return self._l0_sampler.sample()
    
    def num_edges(self) -> int:
        """
        Get the number of edges in the sketch.
        
        Returns:
            Number of edges
        """
        return len(self._all_edges)
    
    def num_forest_edges(self) -> int:
        """
        Get the number of edges in the spanning forest.
        
        Returns:
            Number of edges in spanning forest
        """
        return len(self._spanning_forest)
    
    def num_nodes(self) -> int:
        """
        Get the number of nodes in the sketch.
        
        Returns:
            Number of nodes
        """
        nodes = set()
        for edge_tuple in self._all_edges:
            u, v = edge_tuple
            nodes.add(u)
            nodes.add(v)
        return len(nodes)
    
    def clear(self) -> None:
        """Clear all edges and reset the sketch."""
        self._l0_sampler.clear()
        self._union_find.clear()
        self._spanning_forest.clear()
        self._all_edges.clear()
        self._edge_map.clear()
    
    def __repr__(self) -> str:
        """String representation of the connectivity sketch."""
        return (f"ConnectivitySketch(edges={self.num_edges()}, "
                f"forest_edges={self.num_forest_edges()}, "
                f"nodes={self.num_nodes()})")

