"""
Enhanced streaming processor with AGM hierarchy integration and performance monitoring.
"""

from typing import Optional, Iterator, Callable
from datetime import datetime
import time
import sys

from src.edge import Edge
from src.agm_hierarchy import AGMSketchHierarchy
from src.stream_processor import StreamEvent, EdgeOperation
from src.performance_monitor import PerformanceMonitor


class StreamingProcessor:
    """
    Enhanced stream processor with AGM hierarchy and performance monitoring.
    
    Processes edge streams while maintaining AGM sketches and tracking performance.
    """
    
    def __init__(self, seed: int = None, enable_monitoring: bool = True) -> None:
        """
        Initialize streaming processor.
        
        Args:
            seed: Optional random seed for reproducibility
            enable_monitoring: Whether to enable performance monitoring
        """
        self._hierarchy = AGMSketchHierarchy(seed=seed)
        self._monitor = PerformanceMonitor() if enable_monitoring else None
        self._enable_monitoring = enable_monitoring
        
        if self._monitor:
            self._monitor.start()
    
    def insert_edge(
        self,
        source: str,
        target: str,
        weight: float = 1.0,
        timestamp: Optional[datetime] = None
    ) -> bool:
        """
        Insert an edge into the hierarchy.
        
        Args:
            source: Source node
            target: Target node
            weight: Edge weight (default: 1.0)
            timestamp: Optional timestamp
            
        Returns:
            True if edge was added, False if it already existed
        """
        start_time = time.time()
        edge = Edge(source, target, weight, timestamp)
        
        result = self._hierarchy.insert_edge(edge)
        
        if self._monitor:
            duration_ms = (time.time() - start_time) * 1000
            self._monitor.record_operation(
                operation_type='insert',
                duration_ms=duration_ms,
                edge_count=self._hierarchy.num_edges(),
                node_count=self._hierarchy.num_nodes(),
                level_count=self._hierarchy.num_levels(),
                memory_bytes=self._estimate_memory()
            )
        
        return result
    
    def delete_edge(
        self,
        source: str,
        target: str,
        weight: float = 1.0,
        timestamp: Optional[datetime] = None
    ) -> bool:
        """
        Delete an edge from the hierarchy.
        
        Args:
            source: Source node
            target: Target node
            weight: Edge weight (for matching, default: 1.0)
            timestamp: Optional timestamp
            
        Returns:
            True if edge was removed, False if it didn't exist
        """
        start_time = time.time()
        edge = Edge(source, target, weight, timestamp)
        
        result = self._hierarchy.delete_edge(edge)
        
        if self._monitor:
            duration_ms = (time.time() - start_time) * 1000
            self._monitor.record_operation(
                operation_type='delete',
                duration_ms=duration_ms,
                edge_count=self._hierarchy.num_edges(),
                node_count=self._hierarchy.num_nodes(),
                level_count=self._hierarchy.num_levels(),
                memory_bytes=self._estimate_memory()
            )
        
        return result
    
    def process_event(self, event: StreamEvent) -> bool:
        """
        Process a single stream event.
        
        Args:
            event: Stream event to process
            
        Returns:
            True if operation was successful, False otherwise
        """
        if event.operation == EdgeOperation.INSERT:
            return self.insert_edge(
                event.edge.source,
                event.edge.target,
                event.edge.weight,
                event.edge.timestamp
            )
        elif event.operation == EdgeOperation.DELETE:
            return self.delete_edge(
                event.edge.source,
                event.edge.target,
                event.edge.weight,
                event.edge.timestamp
            )
        else:
            raise ValueError(f"Unknown operation: {event.operation}")
    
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
    
    def query_connectivity(self, u: str, v: str, use_reconstruction: bool = True) -> bool:
        """
        Query connectivity between two nodes.
        
        Args:
            u: First node identifier
            v: Second node identifier
            use_reconstruction: Whether to use reconstruction (default: True)
            
        Returns:
            True if nodes are connected, False otherwise
        """
        start_time = time.time()
        
        result = self._hierarchy.query_connectivity(u, v, use_reconstruction=use_reconstruction)
        
        if self._monitor:
            duration_ms = (time.time() - start_time) * 1000
            self._monitor.record_operation(
                operation_type='query',
                duration_ms=duration_ms
            )
        
        return result
    
    def get_hierarchy(self) -> AGMSketchHierarchy:
        """
        Get the AGM hierarchy.
        
        Returns:
            AGMSketchHierarchy instance
        """
        return self._hierarchy
    
    def get_monitor(self) -> Optional[PerformanceMonitor]:
        """
        Get the performance monitor.
        
        Returns:
            PerformanceMonitor instance, or None if monitoring is disabled
        """
        return self._monitor
    
    def get_stats(self) -> dict:
        """
        Get statistics about the processor.
        
        Returns:
            Dictionary with statistics
        """
        stats = {
            'hierarchy': self._hierarchy.get_stats(),
            'edges': self._hierarchy.num_edges(),
            'nodes': self._hierarchy.num_nodes(),
            'levels': self._hierarchy.num_levels(),
        }
        
        if self._monitor:
            stats['performance'] = self._monitor.get_stats_summary()
        
        return stats
    
    def _estimate_memory(self) -> int:
        """
        Estimate memory usage in bytes.
        
        Returns:
            Estimated memory usage
        """
        # Simple estimation (avoid creating invalid edges)
        edge_size = sys.getsizeof(("node_a", "node_b")) + 100  # Approximate edge size
        node_size = sys.getsizeof("node_0")
        
        estimated = (
            self._hierarchy.num_edges() * edge_size * 2 +  # Edges stored in multiple places
            self._hierarchy.num_nodes() * node_size * 2 +  # Nodes
            self._hierarchy.num_levels() * 1000  # Overhead per level
        )
        
        return estimated
    
    def reset(self) -> None:
        """Reset the processor (clear hierarchy and metrics)."""
        self._hierarchy.clear()
        if self._monitor:
            self._monitor.reset()
            self._monitor.start()
    
    def __repr__(self) -> str:
        """String representation."""
        return f"StreamingProcessor(edges={self._hierarchy.num_edges()}, nodes={self._hierarchy.num_nodes()})"

