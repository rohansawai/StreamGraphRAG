"""
Visualization utilities for graph and performance data.
"""

from typing import List, Dict, Optional
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime

from src.performance_monitor import OperationMetrics
from src.agm_hierarchy import AGMSketchHierarchy


def plot_performance_metrics(metrics_history: List[OperationMetrics], save_path: Optional[str] = None) -> None:
    """
    Plot performance metrics over time.
    
    Args:
        metrics_history: List of operation metrics
        save_path: Optional path to save the plot
    """
    if not metrics_history:
        return
    
    # Convert to DataFrame
    data = []
    for m in metrics_history:
        data.append({
            'timestamp': m.timestamp,
            'duration_ms': m.duration_ms,
            'operation': m.operation_type,
            'edge_count': m.edge_count or 0,
            'node_count': m.node_count or 0,
        })
    
    df = pd.DataFrame(data)
    
    # Create subplots
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    
    # Plot 1: Duration over time
    for op_type in df['operation'].unique():
        op_data = df[df['operation'] == op_type]
        axes[0, 0].plot(op_data['timestamp'], op_data['duration_ms'], label=op_type, alpha=0.7)
    axes[0, 0].set_xlabel('Time')
    axes[0, 0].set_ylabel('Duration (ms)')
    axes[0, 0].set_title('Operation Duration Over Time')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    # Plot 2: Edge count over time
    axes[0, 1].plot(df['timestamp'], df['edge_count'], label='Edges', color='blue')
    axes[0, 1].set_xlabel('Time')
    axes[0, 1].set_ylabel('Edge Count')
    axes[0, 1].set_title('Edge Count Over Time')
    axes[0, 1].grid(True, alpha=0.3)
    
    # Plot 3: Node count over time
    axes[1, 0].plot(df['timestamp'], df['node_count'], label='Nodes', color='green')
    axes[1, 0].set_xlabel('Time')
    axes[1, 0].set_ylabel('Node Count')
    axes[1, 0].set_title('Node Count Over Time')
    axes[1, 0].grid(True, alpha=0.3)
    
    # Plot 4: Operation distribution
    op_counts = df['operation'].value_counts()
    axes[1, 1].bar(op_counts.index, op_counts.values, color=['blue', 'red', 'green', 'orange'][:len(op_counts)])
    axes[1, 1].set_xlabel('Operation Type')
    axes[1, 1].set_ylabel('Count')
    axes[1, 1].set_title('Operation Distribution')
    axes[1, 1].grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path)
    else:
        plt.show()


def plot_hierarchy_levels(hierarchy: AGMSketchHierarchy, save_path: Optional[str] = None) -> None:
    """
    Visualize the AGM hierarchy levels.
    
    Args:
        hierarchy: AGMSketchHierarchy to visualize
        save_path: Optional path to save the plot
    """
    stats = hierarchy.get_stats()
    level_stats = stats.get('level_stats', {})
    
    if not level_stats:
        return
    
    levels = sorted(level_stats.keys())
    edge_counts = [level_stats[l]['edges'] for l in levels]
    forest_edge_counts = [level_stats[l]['forest_edges'] for l in levels]
    node_counts = [level_stats[l]['nodes'] for l in levels]
    
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    
    # Plot 1: Edges per level
    axes[0].bar(levels, edge_counts, label='Total Edges', alpha=0.7)
    axes[0].bar(levels, forest_edge_counts, label='Forest Edges', alpha=0.7)
    axes[0].set_xlabel('Level')
    axes[0].set_ylabel('Edge Count')
    axes[0].set_title('Edges per Level')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3, axis='y')
    
    # Plot 2: Nodes per level
    axes[1].bar(levels, node_counts, color='green', alpha=0.7)
    axes[1].set_xlabel('Level')
    axes[1].set_ylabel('Node Count')
    axes[1].set_title('Nodes per Level')
    axes[1].grid(True, alpha=0.3, axis='y')
    
    # Plot 3: Level sizes (log scale)
    axes[2].semilogy(levels, edge_counts, 'o-', label='Total Edges')
    axes[2].semilogy(levels, forest_edge_counts, 's-', label='Forest Edges')
    axes[2].set_xlabel('Level')
    axes[2].set_ylabel('Edge Count (log scale)')
    axes[2].set_title('Level Sizes (Log Scale)')
    axes[2].legend()
    axes[2].grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path)
    else:
        plt.show()


def create_interactive_performance_chart(metrics_history: List[OperationMetrics]) -> go.Figure:
    """
    Create an interactive Plotly chart for performance metrics.
    
    Args:
        metrics_history: List of operation metrics
        
    Returns:
        Plotly figure
    """
    if not metrics_history:
        return go.Figure()
    
    data = []
    for m in metrics_history:
        data.append({
            'timestamp': datetime.fromtimestamp(m.timestamp),
            'duration_ms': m.duration_ms,
            'operation': m.operation_type,
            'edge_count': m.edge_count or 0,
            'node_count': m.node_count or 0,
        })
    
    df = pd.DataFrame(data)
    
    fig = go.Figure()
    
    # Add traces for each operation type
    for op_type in df['operation'].unique():
        op_data = df[df['operation'] == op_type]
        fig.add_trace(go.Scatter(
            x=op_data['timestamp'],
            y=op_data['duration_ms'],
            mode='lines+markers',
            name=op_type,
            opacity=0.7
        ))
    
    fig.update_layout(
        title='Operation Duration Over Time',
        xaxis_title='Time',
        yaxis_title='Duration (ms)',
        hovermode='closest',
        height=400
    )
    
    return fig


def create_throughput_chart(metrics_history: List[OperationMetrics], window_size: int = 100) -> go.Figure:
    """
    Create a throughput chart (operations per second).
    
    Args:
        metrics_history: List of operation metrics
        window_size: Window size for calculating throughput
        
    Returns:
        Plotly figure
    """
    if not metrics_history:
        return go.Figure()
    
    # Calculate throughput in sliding windows
    timestamps = [m.timestamp for m in metrics_history]
    throughputs = []
    window_times = []
    
    for i in range(window_size, len(timestamps)):
        window_start = timestamps[i - window_size]
        window_end = timestamps[i]
        window_duration = window_end - window_start
        
        if window_duration > 0:
            throughput = window_size / window_duration
            throughputs.append(throughput)
            window_times.append(datetime.fromtimestamp(window_end))
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=window_times,
        y=throughputs,
        mode='lines',
        name='Throughput',
        line=dict(color='blue', width=2)
    ))
    
    fig.update_layout(
        title='Throughput (Operations per Second)',
        xaxis_title='Time',
        yaxis_title='Ops/sec',
        hovermode='closest',
        height=400
    )
    
    return fig

