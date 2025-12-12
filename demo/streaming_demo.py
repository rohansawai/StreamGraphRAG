"""
Demo script for streaming graph processing.
"""

import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.streaming_processor import StreamingProcessor
from src.stream_sources import generate_random_stream, generate_path_stream
from src.reconstruction import GraphReconstructor


def demo_basic_streaming():
    """Demonstrate basic streaming functionality."""
    print("\n" + "="*60)
    print("DEMO: Basic Streaming")
    print("="*60)
    
    processor = StreamingProcessor(seed=42, enable_monitoring=True)
    
    print("\n1. Processing random stream (100 edges)...")
    stream = generate_random_stream(100, num_nodes=50, seed=42)
    count = processor.process_stream(stream)
    
    stats = processor.get_stats()
    print(f"\n   Processed {count} events")
    print(f"   Final graph: {stats['edges']} edges, {stats['nodes']} nodes")
    print(f"   Active levels: {stats['levels']}")
    
    monitor = processor.get_monitor()
    if monitor:
        perf = monitor.get_stats_summary()
        print(f"   Throughput: {perf['throughput_ops_per_sec']:.2f} ops/s")


def demo_connectivity_queries():
    """Demonstrate connectivity queries."""
    print("\n" + "="*60)
    print("DEMO: Connectivity Queries")
    print("="*60)
    
    processor = StreamingProcessor(seed=42, enable_monitoring=True)
    
    print("\n1. Creating path graph (node_0 -> node_1 -> ... -> node_9)...")
    stream = generate_path_stream(10, seed=42)
    processor.process_stream(stream)
    
    print("\n2. Testing connectivity queries:")
    test_pairs = [
        ("node_0", "node_9", True),  # Should be connected
        ("node_0", "node_5", True),  # Should be connected
        ("node_0", "node_10", False),  # Should not exist
    ]
    
    for u, v, expected in test_pairs:
        result = processor.query_connectivity(u, v, use_reconstruction=True)
        status = "✅" if result == expected else "❌"
        print(f"   {status} {u} <-> {v}: {result} (expected: {expected})")


def demo_reconstruction():
    """Demonstrate graph reconstruction."""
    print("\n" + "="*60)
    print("DEMO: Graph Reconstruction")
    print("="*60)
    
    processor = StreamingProcessor(seed=42, enable_monitoring=True)
    
    print("\n1. Processing stream (200 edges)...")
    stream = generate_random_stream(200, num_nodes=50, seed=42)
    processor.process_stream(stream)
    
    hierarchy = processor.get_hierarchy()
    reconstructor = GraphReconstructor(hierarchy)
    
    print("\n2. Reconstructing graph from all levels...")
    graph = reconstructor.reconstruct_graph()
    
    print(f"\n   Reconstructed graph:")
    print(f"   - Edges: {graph.num_edges()}")
    print(f"   - Nodes: {graph.num_nodes()}")
    
    print("\n3. Getting connected components...")
    components = reconstructor.get_connected_components()
    print(f"   Found {len(components)} connected component(s)")
    for i, comp in enumerate(components[:5], 1):  # Show first 5
        print(f"   - Component {i}: {len(comp)} nodes")


def demo_performance_monitoring():
    """Demonstrate performance monitoring."""
    print("\n" + "="*60)
    print("DEMO: Performance Monitoring")
    print("="*60)
    
    processor = StreamingProcessor(seed=42, enable_monitoring=True)
    
    print("\n1. Processing stream with monitoring (500 edges)...")
    stream = generate_random_stream(500, num_nodes=100, seed=42)
    
    start_time = time.time()
    processor.process_stream(stream)
    total_time = time.time() - start_time
    
    monitor = processor.get_monitor()
    if monitor:
        perf = monitor.get_stats_summary()
        
        print(f"\n   Performance Summary:")
        print(f"   - Total operations: {perf['total_operations']}")
        print(f"   - Elapsed time: {perf['elapsed_time_sec']:.2f} seconds")
        print(f"   - Throughput: {perf['throughput_ops_per_sec']:.2f} ops/s")
        print(f"   - Average duration: {perf['avg_duration_ms']:.4f} ms")
        print(f"   - Recent throughput: {perf['recent_throughput_ops_per_sec']:.2f} ops/s")
        
        print(f"\n   Operation Breakdown:")
        for op, count in perf['operation_counts'].items():
            avg_dur = monitor.get_average_duration(op)
            print(f"   - {op}: {count} operations (avg: {avg_dur:.4f} ms)")


def run_full_demo():
    """Run complete demo."""
    print("\n" + "="*70)
    print(" " * 15 + "STREAMING GRAPHRAG DEMO")
    print("="*70)
    
    demo_basic_streaming()
    demo_connectivity_queries()
    demo_reconstruction()
    demo_performance_monitoring()
    
    print("\n" + "="*70)
    print(" " * 20 + "DEMO COMPLETE")
    print("="*70)
    print("\n💡 Tip: Run 'streamlit run dashboard/app.py' to see the interactive dashboard!")


if __name__ == "__main__":
    run_full_demo()

