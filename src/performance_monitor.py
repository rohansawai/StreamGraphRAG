"""
Performance monitoring for streaming graph operations.
"""

import time
from typing import Dict, List, Optional
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class OperationMetrics:
    """Metrics for a single operation."""
    operation_type: str  # 'insert', 'delete', 'query', 'reconstruct'
    timestamp: float
    duration_ms: float
    edge_count: Optional[int] = None
    node_count: Optional[int] = None
    level_count: Optional[int] = None
    memory_bytes: Optional[int] = None


class PerformanceMonitor:
    """
    Monitors performance metrics for streaming graph operations.
    
    Tracks:
    - Operation timings
    - Throughput (operations per second)
    - Memory usage
    - Graph statistics over time
    """
    
    def __init__(self, max_history: int = 1000) -> None:
        """
        Initialize performance monitor.
        
        Args:
            max_history: Maximum number of metrics to keep in history
        """
        self._metrics_history: deque = deque(maxlen=max_history)
        self._operation_counts: Dict[str, int] = {
            'insert': 0,
            'delete': 0,
            'query': 0,
            'reconstruct': 0,
        }
        self._total_operations: int = 0
        self._start_time: Optional[float] = None
        self._last_operation_time: Optional[float] = None
    
    def start(self) -> None:
        """Start monitoring session."""
        self._start_time = time.time()
        self._last_operation_time = self._start_time
    
    def record_operation(
        self,
        operation_type: str,
        duration_ms: float,
        edge_count: Optional[int] = None,
        node_count: Optional[int] = None,
        level_count: Optional[int] = None,
        memory_bytes: Optional[int] = None
    ) -> None:
        """
        Record an operation with its metrics.
        
        Args:
            operation_type: Type of operation ('insert', 'delete', 'query', 'reconstruct')
            duration_ms: Duration in milliseconds
            edge_count: Number of edges after operation
            node_count: Number of nodes after operation
            level_count: Number of levels (for hierarchy)
            memory_bytes: Memory usage in bytes
        """
        timestamp = time.time()
        
        metric = OperationMetrics(
            operation_type=operation_type,
            timestamp=timestamp,
            duration_ms=duration_ms,
            edge_count=edge_count,
            node_count=node_count,
            level_count=level_count,
            memory_bytes=memory_bytes
        )
        
        self._metrics_history.append(metric)
        self._operation_counts[operation_type] = self._operation_counts.get(operation_type, 0) + 1
        self._total_operations += 1
        self._last_operation_time = timestamp
    
    def get_throughput(self) -> float:
        """
        Get current throughput (operations per second).
        
        Returns:
            Operations per second, or 0.0 if no operations
        """
        if self._start_time is None or self._total_operations == 0:
            return 0.0
        
        elapsed = time.time() - self._start_time
        if elapsed == 0:
            return 0.0
        
        return self._total_operations / elapsed
    
    def get_recent_throughput(self, window_seconds: float = 10.0) -> float:
        """
        Get throughput over recent time window.
        
        Args:
            window_seconds: Time window in seconds
            
        Returns:
            Operations per second in recent window
        """
        if not self._metrics_history:
            return 0.0
        
        current_time = time.time()
        window_start = current_time - window_seconds
        
        recent_ops = sum(
            1 for m in self._metrics_history
            if m.timestamp >= window_start
        )
        
        return recent_ops / window_seconds if window_seconds > 0 else 0.0
    
    def get_average_duration(self, operation_type: Optional[str] = None) -> float:
        """
        Get average operation duration.
        
        Args:
            operation_type: Specific operation type, or None for all
            
        Returns:
            Average duration in milliseconds
        """
        if not self._metrics_history:
            return 0.0
        
        relevant_metrics = [
            m for m in self._metrics_history
            if operation_type is None or m.operation_type == operation_type
        ]
        
        if not relevant_metrics:
            return 0.0
        
        return sum(m.duration_ms for m in relevant_metrics) / len(relevant_metrics)
    
    def get_operation_counts(self) -> Dict[str, int]:
        """
        Get count of each operation type.
        
        Returns:
            Dictionary mapping operation type to count
        """
        return self._operation_counts.copy()
    
    def get_total_operations(self) -> int:
        """Get total number of operations."""
        return self._total_operations
    
    def get_metrics_history(
        self,
        operation_type: Optional[str] = None,
        limit: Optional[int] = None
    ) -> List[OperationMetrics]:
        """
        Get metrics history.
        
        Args:
            operation_type: Filter by operation type, or None for all
            limit: Maximum number of metrics to return
            
        Returns:
            List of metrics
        """
        metrics = list(self._metrics_history)
        
        if operation_type is not None:
            metrics = [m for m in metrics if m.operation_type == operation_type]
        
        if limit is not None:
            metrics = metrics[-limit:]
        
        return metrics
    
    def get_stats_summary(self) -> Dict:
        """
        Get summary statistics.
        
        Returns:
            Dictionary with summary statistics
        """
        return {
            'total_operations': self._total_operations,
            'operation_counts': self.get_operation_counts(),
            'throughput_ops_per_sec': self.get_throughput(),
            'recent_throughput_ops_per_sec': self.get_recent_throughput(),
            'avg_duration_ms': self.get_average_duration(),
            'avg_insert_duration_ms': self.get_average_duration('insert'),
            'avg_delete_duration_ms': self.get_average_duration('delete'),
            'avg_query_duration_ms': self.get_average_duration('query'),
            'elapsed_time_sec': time.time() - self._start_time if self._start_time else 0.0,
        }
    
    def reset(self) -> None:
        """Reset all metrics."""
        self._metrics_history.clear()
        self._operation_counts = {
            'insert': 0,
            'delete': 0,
            'query': 0,
            'reconstruct': 0,
        }
        self._total_operations = 0
        self._start_time = None
        self._last_operation_time = None
    
    def __repr__(self) -> str:
        """String representation."""
        return f"PerformanceMonitor(ops={self._total_operations}, throughput={self.get_throughput():.2f} ops/s)"

