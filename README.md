# StreamGraphRAG

Streaming Graph Maintenance for GraphRAG using AGM Connectivity Sketches

## Project Overview

This project implements streaming graph maintenance for GraphRAG, focusing on maintaining graphs as edges arrive in a stream. The implementation uses AGM (Ahn-Guh-McGregor) connectivity sketches to maintain compressed spanning forests.

## Setup

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Quick Start

### Run the Interactive Dashboard

```bash
streamlit run dashboard/app.py
```

### Run Demo Script

```bash
python demo/streaming_demo.py
```

### Run Benchmarks

```bash
# Run all benchmarks
python benchmarks/benchmark_streaming.py --all

# Run specific benchmarks
python benchmarks/benchmark_streaming.py --insertions 1000
python benchmarks/benchmark_streaming.py --stream 5000
python benchmarks/benchmark_streaming.py --queries 1000
```

### Benchmark Results
```
============================================================
STREAMING GRAPHRAG BENCHMARK SUITE
============================================================


--- SMALL SCALE (100 edges) ---

============================================================
Benchmark: Inserting 100 edges (50 nodes)
============================================================

Results:
  Total time: 0.0010 seconds
  Throughput: 100102.72 edges/second
  Average time per edge: 0.0100 ms

Graph Statistics:
  Edges: 50
  Nodes: 50
  Levels: 7

Performance Statistics:
  Total operations: 100
  Average duration: 0.0083 ms
  Throughput (monitor): 94423.77 ops/s

============================================================
Benchmark: Processing stream of 100 events
============================================================

Results:
  Events processed: 97
  Total time: 0.0019 seconds
  Throughput: 51761.77 events/second

Graph Statistics:
  Edges: 69
  Nodes: 47
  Levels: 7

Performance Statistics:
  Total operations: 97
  Average duration: 0.0146 ms
  Throughput: 50521.23 ops/s

============================================================
Benchmark: 100 connectivity queries
============================================================

Results:
  Queries executed: 100
  Total time: 0.0092 seconds
  Throughput: 10918.12 queries/second
  Average time per query: 0.0916 ms

Performance Statistics:
  Average query duration: 0.0898 ms

============================================================
Benchmark: Graph reconstruction (100 edges)
============================================================

Results:
  Reconstruction time: 0.0000 seconds
  Reconstructed edges: 62
  Reconstructed nodes: 68


--- MEDIUM SCALE (1,000 edges) ---

============================================================
Benchmark: Inserting 1000 edges (100 nodes)
============================================================

Results:
  Total time: 0.0043 seconds
  Throughput: 234580.76 edges/second
  Average time per edge: 0.0043 ms

Graph Statistics:
  Edges: 100
  Nodes: 100
  Levels: 7

Performance Statistics:
  Total operations: 1000
  Average duration: 0.0028 ms
  Throughput (monitor): 224222.39 ops/s

============================================================
Benchmark: Processing stream of 1000 events
============================================================

Results:
  Events processed: 968
  Total time: 0.0382 seconds
  Throughput: 25337.06 events/second

Graph Statistics:
  Edges: 526
  Nodes: 100
  Levels: 11

Performance Statistics:
  Total operations: 968
  Average duration: 0.0336 ms
  Throughput: 25151.53 ops/s

============================================================
Benchmark: 1000 connectivity queries
============================================================

Results:
  Queries executed: 1000
  Total time: 0.0766 seconds
  Throughput: 13050.59 queries/second
  Average time per query: 0.0766 ms

Performance Statistics:
  Average query duration: 0.0749 ms

============================================================
Benchmark: Graph reconstruction (1000 edges)
============================================================

Results:
  Reconstruction time: 0.0002 seconds
  Reconstructed edges: 294
  Reconstructed nodes: 100


--- LARGE SCALE (10,000 edges) ---

============================================================
Benchmark: Inserting 10000 edges (500 nodes)
============================================================

Results:
  Total time: 0.0364 seconds
  Throughput: 274393.98 edges/second
  Average time per edge: 0.0036 ms

Graph Statistics:
  Edges: 500
  Nodes: 500
  Levels: 10

Performance Statistics:
  Total operations: 10000
  Average duration: 0.0009 ms
  Throughput (monitor): 272591.05 ops/s

============================================================
Benchmark: Processing stream of 10000 events
============================================================

Results:
  Events processed: 9820
  Total time: 2.5164 seconds
  Throughput: 3902.36 events/second

Graph Statistics:
  Edges: 5926
  Nodes: 500
  Levels: 11

Performance Statistics:
  Total operations: 9820
  Average duration: 0.4336 ms
  Throughput: 3901.14 ops/s

============================================================
Benchmark: 5000 connectivity queries
============================================================

Results:
  Queries executed: 5000
  Total time: 0.3799 seconds
  Throughput: 13161.49 queries/second
  Average time per query: 0.0760 ms

Performance Statistics:
  Average query duration: 0.0743 ms

============================================================
Benchmark: Graph reconstruction (10000 edges)
============================================================

Results:
  Reconstruction time: 0.0004 seconds
  Reconstructed edges: 543
  Reconstructed nodes: 100

============================================================
BENCHMARK SUITE COMPLETE
============================================================
```