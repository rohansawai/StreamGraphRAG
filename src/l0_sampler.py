"""
L₀-sampler implementation for maintaining a random edge sample under insertions and deletions.

The L₀-sampler maintains a sample from the current set of edges by tracking
the edge with the minimum hash value. This works in the turnstile streaming model
where edges can be inserted and deleted.
"""

from typing import Optional
import random

from src.edge import Edge
from src.hash_utils import TwoWiseIndependentHash


class L0Sampler:
    """
    L₀-sampler that maintains a random edge sample under insertions and deletions.
    
    Uses the minimum hash value approach: maintains the edge with the smallest
    hash value. When an edge is deleted, the sampler needs to find the new minimum
    from the remaining edges. For efficiency, we maintain a priority structure.
    
    However, in the streaming setting, we can't store all edges. Instead, we use
    the fact that deletions are rare and can recompute when needed, or use a more
    sophisticated approach with multiple hash functions.
    
    For now, we implement a simplified version that maintains the minimum hash
    edge and handles deletions by tracking all active edges (for small to medium graphs).
    """
    
    def __init__(self, seed: int = None) -> None:
        """
        Initialize an empty L₀-sampler.
        
        Args:
            seed: Optional random seed for reproducibility
        """
        self._hash_func = TwoWiseIndependentHash(seed=seed)
        self._edge_hash_map: dict[tuple[str, str], tuple[Edge, int]] = {}
        # Maps normalized edge -> (edge, hash_value)
        self._min_hash: Optional[int] = None
        self._min_edge: Optional[tuple[str, str]] = None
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
    
    def _compute_hash(self, edge_tuple: tuple[str, str]) -> int:
        """
        Compute hash value for a normalized edge tuple.
        
        Args:
            edge_tuple: Normalized edge (min_node, max_node)
            
        Returns:
            Hash value
        """
        return self._hash_func.hash_tuple(edge_tuple)
    
    def _update_minimum(self) -> None:
        """
        Update the minimum hash value and corresponding edge.
        
        Called after insertions/deletions to maintain the minimum.
        """
        if not self._edge_hash_map:
            self._min_hash = None
            self._min_edge = None
            return
        
        # Find edge with minimum hash
        min_hash = None
        min_edge_tuple = None
        
        for edge_tuple, (_, hash_val) in self._edge_hash_map.items():
            if min_hash is None or hash_val < min_hash:
                min_hash = hash_val
                min_edge_tuple = edge_tuple
        
        self._min_hash = min_hash
        self._min_edge = min_edge_tuple
    
    def insert(self, edge: Edge) -> bool:
        """
        Insert an edge into the sampler.
        
        Args:
            edge: Edge to insert
            
        Returns:
            True if edge was added (new), False if it already existed
        """
        edge_tuple = self._normalize_edge(edge)
        
        # Check if edge already exists
        if edge_tuple in self._edge_hash_map:
            return False
        
        # Compute hash for this edge
        hash_val = self._compute_hash(edge_tuple)
        
        # Store edge and hash
        self._edge_hash_map[edge_tuple] = (edge, hash_val)
        
        # Update minimum if this is smaller
        if self._min_hash is None or hash_val < self._min_hash:
            self._min_hash = hash_val
            self._min_edge = edge_tuple
        
        return True
    
    def delete(self, edge: Edge) -> bool:
        """
        Delete an edge from the sampler.
        
        Args:
            edge: Edge to delete
            
        Returns:
            True if edge was removed, False if it didn't exist
        """
        edge_tuple = self._normalize_edge(edge)
        
        if edge_tuple not in self._edge_hash_map:
            return False
        
        # Check if we're deleting the minimum edge
        was_minimum = (edge_tuple == self._min_edge)
        
        # Remove edge
        del self._edge_hash_map[edge_tuple]
        
        # If we deleted the minimum, need to recompute
        if was_minimum:
            self._update_minimum()
        
        return True
    
    def sample(self) -> Optional[Edge]:
        """
        Get the current sample (edge with minimum hash value).
        
        Returns:
            Edge with minimum hash, or None if sampler is empty
        """
        if self._min_edge is None:
            return None
        
        edge, _ = self._edge_hash_map[self._min_edge]
        return edge
    
    def has_edge(self, edge: Edge) -> bool:
        """
        Check if an edge exists in the sampler.
        
        Args:
            edge: Edge to check
            
        Returns:
            True if edge exists, False otherwise
        """
        edge_tuple = self._normalize_edge(edge)
        return edge_tuple in self._edge_hash_map
    
    def size(self) -> int:
        """
        Get the number of edges in the sampler.
        
        Returns:
            Number of edges
        """
        return len(self._edge_hash_map)
    
    def is_empty(self) -> bool:
        """
        Check if sampler is empty.
        
        Returns:
            True if empty, False otherwise
        """
        return len(self._edge_hash_map) == 0
    
    def clear(self) -> None:
        """Clear all edges from the sampler."""
        self._edge_hash_map.clear()
        self._min_hash = None
        self._min_edge = None
    
    def get_all_edges(self) -> list[Edge]:
        """
        Get all edges currently in the sampler.
        
        Returns:
            List of all edges
        """
        return [edge for edge, _ in self._edge_hash_map.values()]
    
    def __repr__(self) -> str:
        """String representation of the sampler."""
        return f"L0Sampler(size={self.size()}, has_sample={self._min_edge is not None})"

