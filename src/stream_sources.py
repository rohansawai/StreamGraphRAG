"""
Stream sources for generating edge streams.
"""

import random
from typing import Iterator, Optional
from datetime import datetime, timedelta

from src.edge import Edge
from src.stream_processor import StreamEvent, EdgeOperation


def generate_random_stream(
    num_edges: int,
    num_nodes: int = 100,
    seed: Optional[int] = None,
    insert_probability: float = 0.8
) -> Iterator[StreamEvent]:
    """
    Generate a random stream of edge events.
    
    Args:
        num_edges: Number of edge events to generate
        num_nodes: Number of unique nodes
        seed: Optional random seed
        insert_probability: Probability of insert vs delete (0.0 to 1.0)
        
    Yields:
        StreamEvent objects
    """
    rng = random.Random(seed)
    active_edges = set()
    base_time = datetime.now()
    
    for i in range(num_edges):
        # Decide insert or delete
        if rng.random() < insert_probability or len(active_edges) == 0:
            # Insert new edge
            source = f"node_{rng.randint(0, num_nodes - 1)}"
            target = f"node_{rng.randint(0, num_nodes - 1)}"
            
            # Avoid self-loops
            while target == source:
                target = f"node_{rng.randint(0, num_nodes - 1)}"
            
            edge = Edge(source, target, weight=rng.uniform(0.5, 2.0))
            edge_tuple = edge.normalized()
            
            # Only insert if not already active
            if edge_tuple not in active_edges:
                active_edges.add(edge_tuple)
                timestamp = base_time + timedelta(seconds=i * 0.1)
                yield StreamEvent(EdgeOperation.INSERT, edge, timestamp)
        else:
            # Delete random active edge
            if active_edges:
                edge_tuple = rng.choice(list(active_edges))
                active_edges.remove(edge_tuple)
                u, v = edge_tuple
                edge = Edge(u, v)
                timestamp = base_time + timedelta(seconds=i * 0.1)
                yield StreamEvent(EdgeOperation.DELETE, edge, timestamp)


def generate_path_stream(
    num_nodes: int,
    seed: Optional[int] = None
) -> Iterator[StreamEvent]:
    """
    Generate a stream that creates a path graph.
    
    Args:
        num_nodes: Number of nodes in the path
        seed: Optional random seed (not used for path, but for consistency)
        
    Yields:
        StreamEvent objects for creating path: node_0 -> node_1 -> ... -> node_n
    """
    base_time = datetime.now()
    
    for i in range(num_nodes - 1):
        edge = Edge(f"node_{i}", f"node_{i+1}")
        timestamp = base_time + timedelta(seconds=i * 0.1)
        yield StreamEvent(EdgeOperation.INSERT, edge, timestamp)


def load_stream_from_file(filepath: str) -> Iterator[StreamEvent]:
    """
    Load edge stream from a file.
    
    File format (one per line):
    INSERT,source,target,weight
    DELETE,source,target,weight
    
    Args:
        filepath: Path to file
        
    Yields:
        StreamEvent objects
    """
    base_time = datetime.now()
    
    with open(filepath, 'r') as f:
        for i, line in enumerate(f):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            parts = line.split(',')
            if len(parts) < 3:
                continue
            
            operation_str = parts[0].upper()
            source = parts[1]
            target = parts[2]
            weight = float(parts[3]) if len(parts) > 3 else 1.0
            
            if operation_str == 'INSERT':
                operation = EdgeOperation.INSERT
            elif operation_str == 'DELETE':
                operation = EdgeOperation.DELETE
            else:
                continue
            
            edge = Edge(source, target, weight)
            timestamp = base_time + timedelta(seconds=i * 0.1)
            yield StreamEvent(operation, edge, timestamp)

