"""
Benchmarking script for streaming graph processing.
"""

import time
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.streaming_processor import StreamingProcessor
from src.stream_sources import generate_random_stream, generate_path_stream


def benchmark_insertions(num_edges: int, num_nodes: int = 100):
    """Benchmark edge insertions."""
    print(f"\n{'='*60}")
    print(f"Benchmark: Inserting {num_edges} edges ({num_nodes} nodes)")
    print(f"{'='*60}")
    
    processor = StreamingProcessor(seed=42, enable_monitoring=True)
    
    start_time = time.time()
    
    for i in range(num_edges):
        source = f"node_{i % num_nodes}"
        target = f"node_{(i + 1) % num_nodes}"
        processor.insert_edge(source, target)
    
    total_time = time.time() - start_time
    
    stats = processor.get_stats()
    monitor = processor.get_monitor()
    
    print(f"\nResults:")
    print(f"  Total time: {total_time:.4f} seconds")
    print(f"  Throughput: {num_edges / total_time:.2f} edges/second")
    print(f"  Average time per edge: {(total_time / num_edges) * 1000:.4f} ms")
    print(f"\nGraph Statistics:")
    print(f"  Edges: {stats['edges']}")
    print(f"  Nodes: {stats['nodes']}")
    print(f"  Levels: {stats['levels']}")
    
    if monitor:
        perf_stats = monitor.get_stats_summary()
        print(f"\nPerformance Statistics:")
        print(f"  Total operations: {perf_stats['total_operations']}")
        print(f"  Average duration: {perf_stats['avg_duration_ms']:.4f} ms")
        print(f"  Throughput (monitor): {perf_stats['throughput_ops_per_sec']:.2f} ops/s")


def benchmark_stream_processing(num_edges: int, num_nodes: int = 100):
    """Benchmark stream processing."""
    print(f"\n{'='*60}")
    print(f"Benchmark: Processing stream of {num_edges} events")
    print(f"{'='*60}")
    
    processor = StreamingProcessor(seed=42, enable_monitoring=True)
    stream = generate_random_stream(num_edges, num_nodes, seed=42)
    
    start_time = time.time()
    count = processor.process_stream(stream)
    total_time = time.time() - start_time
    
    stats = processor.get_stats()
    monitor = processor.get_monitor()
    
    print(f"\nResults:")
    print(f"  Events processed: {count}")
    print(f"  Total time: {total_time:.4f} seconds")
    print(f"  Throughput: {count / total_time:.2f} events/second")
    print(f"\nGraph Statistics:")
    print(f"  Edges: {stats['edges']}")
    print(f"  Nodes: {stats['nodes']}")
    print(f"  Levels: {stats['levels']}")
    
    if monitor:
        perf_stats = monitor.get_stats_summary()
        print(f"\nPerformance Statistics:")
        print(f"  Total operations: {perf_stats['total_operations']}")
        print(f"  Average duration: {perf_stats['avg_duration_ms']:.4f} ms")
        print(f"  Throughput: {perf_stats['throughput_ops_per_sec']:.2f} ops/s")


def benchmark_connectivity_queries(num_queries: int = 1000):
    """Benchmark connectivity queries."""
    print(f"\n{'='*60}")
    print(f"Benchmark: {num_queries} connectivity queries")
    print(f"{'='*60}")
    
    # Create a path graph first
    processor = StreamingProcessor(seed=42, enable_monitoring=True)
    stream = generate_path_stream(100, seed=42)
    processor.process_stream(stream)
    
    import random
    rng = random.Random(42)
    
    start_time = time.time()
    
    for _ in range(num_queries):
        node1 = f"node_{rng.randint(0, 99)}"
        node2 = f"node_{rng.randint(0, 99)}"
        processor.query_connectivity(node1, node2, use_reconstruction=True)
    
    total_time = time.time() - start_time
    
    monitor = processor.get_monitor()
    
    print(f"\nResults:")
    print(f"  Queries executed: {num_queries}")
    print(f"  Total time: {total_time:.4f} seconds")
    print(f"  Throughput: {num_queries / total_time:.2f} queries/second")
    print(f"  Average time per query: {(total_time / num_queries) * 1000:.4f} ms")
    
    if monitor:
        perf_stats = monitor.get_stats_summary()
        print(f"\nPerformance Statistics:")
        print(f"  Average query duration: {perf_stats.get('avg_query_duration_ms', 0):.4f} ms")


def benchmark_reconstruction(num_edges: int = 1000):
    """Benchmark graph reconstruction."""
    print(f"\n{'='*60}")
    print(f"Benchmark: Graph reconstruction ({num_edges} edges)")
    print(f"{'='*60}")
    
    processor = StreamingProcessor(seed=42, enable_monitoring=True)
    stream = generate_random_stream(num_edges, 100, seed=42)
    processor.process_stream(stream)
    
    from src.reconstruction import GraphReconstructor
    hierarchy = processor.get_hierarchy()
    reconstructor = GraphReconstructor(hierarchy)
    
    start_time = time.time()
    graph = reconstructor.reconstruct_graph()
    reconstruction_time = time.time() - start_time
    
    print(f"\nResults:")
    print(f"  Reconstruction time: {reconstruction_time:.4f} seconds")
    print(f"  Reconstructed edges: {graph.num_edges()}")
    print(f"  Reconstructed nodes: {graph.num_nodes()}")


def run_all_benchmarks():
    """Run all benchmarks."""
    print("\n" + "="*60)
    print("STREAMING GRAPHRAG BENCHMARK SUITE")
    print("="*60)
    
    # Small scale
    print("\n\n--- SMALL SCALE (100 edges) ---")
    benchmark_insertions(100, 50)
    benchmark_stream_processing(100, 50)
    benchmark_connectivity_queries(100)
    benchmark_reconstruction(100)
    
    # Medium scale
    print("\n\n--- MEDIUM SCALE (1,000 edges) ---")
    benchmark_insertions(1000, 100)
    benchmark_stream_processing(1000, 100)
    benchmark_connectivity_queries(1000)
    benchmark_reconstruction(1000)
    
    # Large scale
    print("\n\n--- LARGE SCALE (10,000 edges) ---")
    benchmark_insertions(10000, 500)
    benchmark_stream_processing(10000, 500)
    benchmark_connectivity_queries(5000)
    benchmark_reconstruction(10000)
    
    print("\n" + "="*60)
    print("BENCHMARK SUITE COMPLETE")
    print("="*60)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Benchmark streaming graph processing")
    parser.add_argument("--all", action="store_true", help="Run all benchmarks")
    parser.add_argument("--insertions", type=int, help="Benchmark insertions with N edges")
    parser.add_argument("--stream", type=int, help="Benchmark stream processing with N events")
    parser.add_argument("--queries", type=int, help="Benchmark connectivity queries (N queries)")
    parser.add_argument("--reconstruction", type=int, help="Benchmark reconstruction with N edges")
    
    args = parser.parse_args()
    
    if args.all:
        run_all_benchmarks()
    elif args.insertions:
        benchmark_insertions(args.insertions)
    elif args.stream:
        benchmark_stream_processing(args.stream)
    elif args.queries:
        benchmark_connectivity_queries(args.queries)
    elif args.reconstruction:
        benchmark_reconstruction(args.reconstruction)
    else:
        print("Running default benchmarks...")
        benchmark_insertions(1000, 100)
        benchmark_stream_processing(1000, 100)
        benchmark_connectivity_queries(1000)

