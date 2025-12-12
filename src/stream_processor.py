"""
StreamProcessor class for handling streaming edge operations.
"""

from typing import Optional, Callable, Iterator
from enum import Enum
from datetime import datetime

from src.graph import Graph
from src.edge import Edge


class EdgeOperation(Enum):
    """Enumeration for edge operations in the stream."""
    INSERT = "insert"
    DELETE = "delete"


class StreamEvent:
    """
    Represents an event in the edge stream.
    
    Attributes:
        operation: Type of operation (INSERT or DELETE)
        edge: The edge being operated on
        timestamp: When the event occurred
    """
    
    def __init__(
        self,
        operation: EdgeOperation,
        edge: Edge,
        timestamp: Optional[datetime] = None
    ) -> None:
        """
        Initialize a stream event.
        
        Args:
            operation: Type of operation
            edge: Edge to operate on
            timestamp: Optional timestamp (defaults to now if not provided)
        """
        self.operation = operation
        self.edge = edge
        self.timestamp = timestamp or datetime.now()
    
    def __repr__(self) -> str:
        """String representation of the stream event."""
        return f"StreamEvent({self.operation.value}, {self.edge}, ts={self.timestamp})"


class StreamProcessor:
    """
    Processes a stream of edge insertions and deletions, maintaining graph state.
    
    This is the foundation for the streaming graph maintenance system.
    """
    
    def __init__(self) -> None:
        """Initialize an empty stream processor."""
        self.graph = Graph()
        self._event_count: int = 0
        self._insert_count: int = 0
        self._delete_count: int = 0
    
    def process_event(self, event: StreamEvent) -> bool:
        """
        Process a single stream event (insertion or deletion).
        
        Args:
            event: Stream event to process
            
        Returns:
            True if operation was successful, False otherwise
        """
        self._event_count += 1
        
        if event.operation == EdgeOperation.INSERT:
            success = self.graph.add_edge(event.edge)
            if success:
                self._insert_count += 1
            return success
        
        elif event.operation == EdgeOperation.DELETE:
            success = self.graph.remove_edge(event.edge)
            if success:
                self._delete_count += 1
            return success
        
        else:
            raise ValueError(f"Unknown operation: {event.operation}")
    
    def insert_edge(
        self,
        source: str,
        target: str,
        weight: float = 1.0,
        timestamp: Optional[datetime] = None
    ) -> bool:
        """
        Insert an edge into the graph.
        
        Args:
            source: Source node
            target: Target node
            weight: Edge weight (default: 1.0)
            timestamp: Optional timestamp
            
        Returns:
            True if edge was added, False if it already existed
        """
        edge = Edge(source, target, weight, timestamp)
        event = StreamEvent(EdgeOperation.INSERT, edge, timestamp)
        return self.process_event(event)
    
    def delete_edge(
        self,
        source: str,
        target: str,
        weight: float = 1.0,
        timestamp: Optional[datetime] = None
    ) -> bool:
        """
        Delete an edge from the graph.
        
        Args:
            source: Source node
            target: Target node
            weight: Edge weight (for matching, default: 1.0)
            timestamp: Optional timestamp
            
        Returns:
            True if edge was removed, False if it didn't exist
        """
        edge = Edge(source, target, weight, timestamp)
        event = StreamEvent(EdgeOperation.DELETE, edge, timestamp)
        return self.process_event(event)
    
    def process_stream(self, events: Iterator[StreamEvent]) -> int:
        """
        Process a stream of events.
        
        Args:
            events: Iterator of stream events
            
        Returns:
            Number of events processed
        """
        count = 0
        for event in events:
            self.process_event(event)
            count += 1
        return count
    
    def get_graph(self) -> Graph:
        """
        Get the current graph state.
        
        Returns:
            Current graph instance
        """
        return self.graph
    
    def get_stats(self) -> dict:
        """
        Get statistics about processed events.
        
        Returns:
            Dictionary with event statistics
        """
        return {
            "total_events": self._event_count,
            "insertions": self._insert_count,
            "deletions": self._delete_count,
            "current_nodes": self.graph.num_nodes(),
            "current_edges": self.graph.num_edges(),
        }
    
    def reset(self) -> None:
        """Reset the processor (clear graph and statistics)."""
        self.graph.clear()
        self._event_count = 0
        self._insert_count = 0
        self._delete_count = 0
    
    def __repr__(self) -> str:
        """String representation of the stream processor."""
        return f"StreamProcessor(graph={self.graph}, events={self._event_count})"

