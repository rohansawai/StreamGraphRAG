"""
Edge class for representing graph edges in the streaming context.
"""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass(frozen=True)
class Edge:
    """
    Represents an edge in a graph with optional weight and timestamp.
    
    Attributes:
        source: Source node identifier
        target: Target node identifier
        weight: Optional edge weight (default: 1.0)
        timestamp: Optional timestamp when edge was created/observed
    """
    source: str
    target: str
    weight: float = 1.0
    timestamp: Optional[datetime] = None
    
    def __post_init__(self) -> None:
        """Validate edge data after initialization."""
        if not self.source or not self.target:
            raise ValueError("Source and target must be non-empty")
        if self.source == self.target:
            raise ValueError("Source and target cannot be the same (no self-loops)")
        if self.weight < 0:
            raise ValueError("Edge weight must be non-negative")
    
    def __repr__(self) -> str:
        """String representation of the edge."""
        ts_str = f", ts={self.timestamp}" if self.timestamp else ""
        weight_str = f", w={self.weight}" if self.weight != 1.0 else ""
        return f"Edge({self.source} -> {self.target}{weight_str}{ts_str})"
    
    def reverse(self) -> "Edge":
        """
        Create a reversed edge (swap source and target).
        
        Returns:
            New Edge with source and target swapped
        """
        return Edge(
            source=self.target,
            target=self.source,
            weight=self.weight,
            timestamp=self.timestamp
        )
    
    def normalized(self) -> tuple[str, str]:
        """
        Get normalized representation (sorted source/target for undirected graphs).
        
        Returns:
            Tuple of (min_node, max_node) for consistent edge representation
        """
        return (min(self.source, self.target), max(self.source, self.target))

