"""
Union-Find (Disjoint Set Union) data structure for efficient connectivity queries.

Provides O(α(n)) amortized time complexity for union and find operations,
where α is the inverse Ackermann function (effectively constant for practical purposes).
"""

from typing import Dict, Set, Optional


class UnionFind:
    """
    Union-Find data structure for maintaining disjoint sets with efficient union and find operations.
    
    Supports:
    - find(x): Find the representative of the set containing x
    - union(x, y): Merge the sets containing x and y
    - connected(x, y): Check if x and y are in the same set
    - get_components(): Get all connected components
    """
    
    def __init__(self) -> None:
        """Initialize an empty Union-Find structure."""
        self._parent: Dict[str, str] = {}
        self._rank: Dict[str, int] = {}
        self._component_count: int = 0
    
    def _ensure_node(self, x: str) -> None:
        """
        Ensure a node exists in the structure.
        
        Args:
            x: Node identifier
        """
        if x not in self._parent:
            self._parent[x] = x
            self._rank[x] = 0
            self._component_count += 1
    
    def find(self, x: str) -> str:
        """
        Find the representative (root) of the set containing x.
        Uses path compression for efficiency.
        
        Args:
            x: Node identifier
            
        Returns:
            Representative of the set containing x
        """
        self._ensure_node(x)
        
        # Path compression: make parent point directly to root
        if self._parent[x] != x:
            self._parent[x] = self.find(self._parent[x])
        
        return self._parent[x]
    
    def union(self, x: str, y: str) -> bool:
        """
        Merge the sets containing x and y.
        Uses union by rank for efficiency.
        
        Args:
            x: First node identifier
            y: Second node identifier
            
        Returns:
            True if sets were merged (they were different), False if already in same set
        """
        root_x = self.find(x)
        root_y = self.find(y)
        
        # Already in same set
        if root_x == root_y:
            return False
        
        # Union by rank: attach smaller tree under larger tree
        if self._rank[root_x] < self._rank[root_y]:
            self._parent[root_x] = root_y
        elif self._rank[root_x] > self._rank[root_y]:
            self._parent[root_y] = root_x
        else:
            # Same rank: attach one to other and increment rank
            self._parent[root_y] = root_x
            self._rank[root_x] += 1
        
        self._component_count -= 1
        return True
    
    def connected(self, x: str, y: str) -> bool:
        """
        Check if x and y are in the same set.
        
        Args:
            x: First node identifier
            y: Second node identifier
            
        Returns:
            True if x and y are connected, False otherwise
        """
        if x not in self._parent or y not in self._parent:
            return False
        return self.find(x) == self.find(y)
    
    def get_components(self) -> Dict[str, Set[str]]:
        """
        Get all connected components.
        
        Returns:
            Dictionary mapping component root to set of nodes in that component
        """
        components: Dict[str, Set[str]] = {}
        
        for node in self._parent.keys():
            root = self.find(node)
            if root not in components:
                components[root] = set()
            components[root].add(node)
        
        return components
    
    def component_count(self) -> int:
        """
        Get the number of connected components.
        
        Returns:
            Number of disjoint sets
        """
        return self._component_count
    
    def size(self) -> int:
        """
        Get the number of nodes in the structure.
        
        Returns:
            Number of nodes
        """
        return len(self._parent)
    
    def clear(self) -> None:
        """Clear all nodes and components."""
        self._parent.clear()
        self._rank.clear()
        self._component_count = 0
    
    def __repr__(self) -> str:
        """String representation of the Union-Find structure."""
        return f"UnionFind(nodes={self.size()}, components={self.component_count()})"

