"""
Multi-level AGM connectivity sketch hierarchy implementation.

Maintains O(log n) levels of connectivity sketches, each with different sampling probabilities.
This is the core of the AGM algorithm for maintaining compressed spanning forests.
"""

import math
from typing import Dict, List, Set, Optional
import random

from src.edge import Edge
from src.connectivity_sketch import ConnectivitySketch
from src.hash_utils import TwoWiseIndependentHash


class AGMSketchHierarchy:
    """
    Multi-level hierarchy of connectivity sketches.
    
    Each level i maintains a connectivity sketch with sampling probability 1/2^(i+1).
    Level 0: probability 1/2
    Level 1: probability 1/4
    Level 2: probability 1/8
    etc.
    
    An edge belongs to level i if its hash value is less than 2^i (modulo some base).
    This gives approximately the right sampling probability.
    """
    
    def __init__(self, seed: int = None, max_levels: int = 32) -> None:
        """
        Initialize an empty AGM sketch hierarchy.
        
        Args:
            seed: Optional random seed for reproducibility
            max_levels: Maximum number of levels to support (default: 32, enough for 2^32 nodes)
        """
        self._seed = seed
        self._max_levels = max_levels
        self._hash_func = TwoWiseIndependentHash(seed=seed)
        self._levels: Dict[int, ConnectivitySketch] = {}
        self._all_edges: Set[tuple[str, str]] = set()
        self._edge_map: dict[tuple[str, str], Edge] = {}
        self._num_nodes: int = 0
    
    def _normalize_edge(self, edge: Edge) -> tuple[str, str]:
        """
        Normalize edge for consistent representation.
        
        Args:
            edge: Edge to normalize
            
        Returns:
            Normalized tuple (min_node, max_node)
        """
        return edge.normalized()
    
    def _compute_edge_hash(self, edge_tuple: tuple[str, str]) -> int:
        """
        Compute hash value for an edge tuple.
        
        Args:
            edge_tuple: Normalized edge tuple
            
        Returns:
            Hash value
        """
        return self._hash_func.hash_tuple(edge_tuple)
    
    def _get_levels_for_edge(self, edge_tuple: tuple[str, str]) -> List[int]:
        """
        Determine which levels an edge belongs to based on hash value.
        
        An edge belongs to level i with probability approximately 1/2^(i+1).
        Level 0: probability 1/2, Level 1: probability 1/4, etc.
        
        Implementation: Edge is in level i if the i-th bit of the hash is 1.
        This gives the right probability distribution.
        
        Args:
            edge_tuple: Normalized edge tuple
            
        Returns:
            List of level indices where this edge should be included
        """
        levels = []
        base_hash = self._compute_edge_hash(edge_tuple)
        # Normalize hash to [0, 2^31)
        base_hash = abs(base_hash) % (2**31)
        
        # For each level, compute a level-specific hash and check threshold
        for level in range(self._max_levels):
            # Create level-specific hash by combining base hash with level
            # Use a large prime multiplier to ensure good mixing
            level_hash = (base_hash + level * 2654435761) % (2**31)
            
            # Threshold for level i: 2^(30-i) gives probability 1/2^(i+1)
            # Level 0: threshold = 2^30 (probability 1/2)
            # Level 1: threshold = 2^29 (probability 1/4)
            # Level 2: threshold = 2^28 (probability 1/8)
            if level <= 30:
                threshold = 2 ** (30 - level)
                if level_hash < threshold:
                    levels.append(level)
        
        # Ensure at least level 0 is included (fallback for edge cases)
        # This ensures every edge is in at least one level
        if not levels:
            # Use a different hash function for fallback
            alt_hash = (base_hash * 1103515245 + 12345) % (2**31)
            if alt_hash < 2**30:
                levels = [0]
            else:
                # Very rare case - assign to level 0 anyway to ensure connectivity
                levels = [0]
        
        return levels
    
    def _ensure_level(self, level: int) -> ConnectivitySketch:
        """
        Ensure a level exists, creating it if necessary.
        
        Args:
            level: Level index
            
        Returns:
            ConnectivitySketch for that level
        """
        if level not in self._levels:
            # Use different seed for each level to ensure independence
            level_seed = (self._seed or random.randint(0, 2**31)) + level
            self._levels[level] = ConnectivitySketch(seed=level_seed)
        return self._levels[level]
    
    def _update_node_count(self) -> None:
        """Update the count of unique nodes across all levels."""
        nodes = set()
        for edge_tuple in self._all_edges:
            u, v = edge_tuple
            nodes.add(u)
            nodes.add(v)
        self._num_nodes = len(nodes)
    
    def insert_edge(self, edge: Edge) -> bool:
        """
        Insert an edge into the hierarchy.
        
        Edge is added to all levels where it belongs based on hash value.
        
        Args:
            edge: Edge to insert
            
        Returns:
            True if edge was added (new), False if it already existed
        """
        edge_tuple = self._normalize_edge(edge)
        
        # Check if edge already exists
        if edge_tuple in self._all_edges:
            return False
        
        # Store edge
        self._all_edges.add(edge_tuple)
        self._edge_map[edge_tuple] = edge
        
        # Determine which levels this edge belongs to
        levels = self._get_levels_for_edge(edge_tuple)
        
        # Add edge to all relevant levels
        for level in levels:
            sketch = self._ensure_level(level)
            sketch.insert(edge)
        
        self._update_node_count()
        return True
    
    def delete_edge(self, edge: Edge) -> bool:
        """
        Delete an edge from the hierarchy.
        
        Edge is removed from all levels where it exists.
        
        Args:
            edge: Edge to delete
            
        Returns:
            True if edge was removed, False if it didn't exist
        """
        edge_tuple = self._normalize_edge(edge)
        
        if edge_tuple not in self._all_edges:
            return False
        
        # Determine which levels this edge belongs to
        levels = self._get_levels_for_edge(edge_tuple)
        
        # Remove edge from all relevant levels
        for level in levels:
            if level in self._levels:
                self._levels[level].delete(edge)
        
        # Remove from storage
        self._all_edges.remove(edge_tuple)
        if edge_tuple in self._edge_map:
            del self._edge_map[edge_tuple]
        
        self._update_node_count()
        return True
    
    def get_level(self, level: int) -> Optional[ConnectivitySketch]:
        """
        Get the connectivity sketch at a specific level.
        
        Args:
            level: Level index
            
        Returns:
            ConnectivitySketch at that level, or None if level doesn't exist
        """
        return self._levels.get(level)
    
    def get_all_levels(self) -> Dict[int, ConnectivitySketch]:
        """
        Get all active levels.
        
        Returns:
            Dictionary mapping level index to ConnectivitySketch
        """
        return self._levels.copy()
    
    def get_spanning_forests(self) -> Dict[int, List[Edge]]:
        """
        Get spanning forests from all levels.
        
        Returns:
            Dictionary mapping level index to list of edges in that level's forest
        """
        forests = {}
        for level, sketch in self._levels.items():
            forests[level] = sketch.get_spanning_forest()
        return forests
    
    def query_connectivity(self, u: str, v: str, use_reconstruction: bool = True) -> bool:
        """
        Query connectivity between two nodes.
        
        If use_reconstruction is True, reconstructs graph from all levels for accuracy.
        Otherwise, queries individual levels (faster but less accurate).
        
        Args:
            u: First node identifier
            v: Second node identifier
            use_reconstruction: Whether to use graph reconstruction (default: True)
            
        Returns:
            True if nodes are connected, False otherwise
        """
        if u == v:
            return True
        
        if use_reconstruction:
            # Use reconstruction for more accurate results
            from src.reconstruction import GraphReconstructor
            reconstructor = GraphReconstructor(self)
            return reconstructor.query_connectivity(u, v)
        else:
            # Query individual levels (faster but less accurate)
            if not self._levels:
                return False
            
            # Check all levels, starting from lowest (most complete)
            for level in sorted(self._levels.keys()):
                sketch = self._levels[level]
                if sketch.is_connected(u, v):
                    return True
            
            return False
    
    def get_connected_components(self, level: Optional[int] = None, use_reconstruction: bool = True) -> List[Set[str]]:
        """
        Get connected components from a specific level or reconstructed graph.
        
        Args:
            level: Specific level to query, or None for reconstructed graph
            use_reconstruction: If level is None, whether to use reconstruction (default: True)
            
        Returns:
            List of sets, where each set contains nodes in one component
        """
        if level is not None:
            # Query specific level
            if level not in self._levels:
                return []
            return self._levels[level].get_connected_components()
        
        # Use reconstruction for more accurate results
        if use_reconstruction:
            from src.reconstruction import GraphReconstructor
            reconstructor = GraphReconstructor(self)
            return reconstructor.get_connected_components()
        else:
            # Fallback to level 0
            if 0 not in self._levels:
                return []
            return self._levels[0].get_connected_components()
    
    def num_levels(self) -> int:
        """
        Get the number of active levels.
        
        Returns:
            Number of levels that have been created
        """
        return len(self._levels)
    
    def num_edges(self) -> int:
        """
        Get the total number of edges in the hierarchy.
        
        Returns:
            Number of unique edges
        """
        return len(self._all_edges)
    
    def num_nodes(self) -> int:
        """
        Get the number of unique nodes.
        
        Returns:
            Number of nodes
        """
        return self._num_nodes
    
    def get_stats(self) -> dict:
        """
        Get statistics about the hierarchy.
        
        Returns:
            Dictionary with hierarchy statistics
        """
        level_stats = {}
        for level, sketch in self._levels.items():
            level_stats[level] = {
                "edges": sketch.num_edges(),
                "forest_edges": sketch.num_forest_edges(),
                "nodes": sketch.num_nodes(),
            }
        
        return {
            "total_edges": self.num_edges(),
            "total_nodes": self.num_nodes(),
            "num_levels": self.num_levels(),
            "level_stats": level_stats,
        }
    
    def clear(self) -> None:
        """Clear all edges and levels from the hierarchy."""
        self._levels.clear()
        self._all_edges.clear()
        self._edge_map.clear()
        self._num_nodes = 0
    
    def __repr__(self) -> str:
        """String representation of the hierarchy."""
        return (f"AGMSketchHierarchy(edges={self.num_edges()}, "
                f"nodes={self.num_nodes()}, levels={self.num_levels()})")

