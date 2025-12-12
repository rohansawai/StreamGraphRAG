"""
Streamlit Dashboard for Streaming GraphRAG with AGM Sketches
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import time
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.streaming_processor import StreamingProcessor
from src.stream_sources import generate_random_stream, generate_path_stream, load_stream_from_file
from src.stream_processor import StreamEvent, EdgeOperation
from src.edge import Edge
from src.reconstruction import GraphReconstructor


# Page configuration
st.set_page_config(
    page_title="StreamGraphRAG Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'processor' not in st.session_state:
    st.session_state.processor = None
if 'streaming' not in st.session_state:
    st.session_state.streaming = False
if 'stream_history' not in st.session_state:
    st.session_state.stream_history = []


def main():
    """Main dashboard application."""
    st.title("📊 StreamGraphRAG Dashboard")
    st.markdown("**Streaming Graph Maintenance with AGM Connectivity Sketches**")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Initialize processor
        if st.button("🔄 Initialize Processor", use_container_width=True):
            seed = st.session_state.get('seed', 42)
            st.session_state.processor = StreamingProcessor(seed=seed, enable_monitoring=True)
            st.session_state.stream_history = []
            st.success("Processor initialized!")
        
        seed = st.number_input("Random Seed", value=42, key='seed')
        
        st.divider()
        
        # Stream controls
        st.header("📡 Stream Controls")
        
        stream_type = st.selectbox(
            "Stream Type",
            ["Random", "Path Graph", "From File"],
            key='stream_type'
        )
        
        if stream_type == "Random":
            num_edges = st.slider("Number of Edges", 10, 10000, 1000, key='num_edges')
            num_nodes = st.slider("Number of Nodes", 10, 1000, 100, key='num_nodes')
            insert_prob = st.slider("Insert Probability", 0.0, 1.0, 0.8, key='insert_prob')
        elif stream_type == "Path Graph":
            num_nodes = st.slider("Number of Nodes", 2, 1000, 100, key='path_nodes')
        else:
            file_path = st.text_input("File Path", key='file_path')
        
        if st.button("▶️ Start Streaming", use_container_width=True, disabled=st.session_state.processor is None):
            if st.session_state.processor is None:
                st.error("Please initialize processor first!")
            else:
                st.session_state.streaming = True
                process_stream(stream_type, num_edges if stream_type == "Random" else None,
                             num_nodes if stream_type != "From File" else None,
                             insert_prob if stream_type == "Random" else None,
                             file_path if stream_type == "From File" else None)
        
        if st.button("⏹️ Stop Streaming", use_container_width=True):
            st.session_state.streaming = False
        
        if st.button("🗑️ Reset", use_container_width=True):
            if st.session_state.processor:
                st.session_state.processor.reset()
            st.session_state.stream_history = []
            st.rerun()
    
    # Main content
    if st.session_state.processor is None:
        st.info("👈 Please initialize the processor from the sidebar to begin.")
        return
    
    # Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Overview", "🕸️ Graph Visualization", "⚡ Performance", "🔍 Query Interface", "📊 Hierarchy"
    ])
    
    with tab1:
        show_overview()
    
    with tab2:
        show_graph_visualization()
    
    with tab3:
        show_performance()
    
    with tab4:
        show_query_interface()
    
    with tab5:
        show_hierarchy_view()


def process_stream(stream_type, num_edges=None, num_nodes=None, insert_prob=None, file_path=None):
    """Process a stream of edges."""
    processor = st.session_state.processor
    
    if stream_type == "Random":
        stream = generate_random_stream(num_edges, num_nodes, seed=42, insert_probability=insert_prob)
    elif stream_type == "Path Graph":
        stream = generate_path_stream(num_nodes, seed=42)
    else:
        try:
            stream = load_stream_from_file(file_path)
        except Exception as e:
            st.error(f"Error loading file: {e}")
            return
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    count = 0
    total = num_edges if num_edges else (num_nodes - 1 if stream_type == "Path Graph" else 1000)
    
    for event in stream:
        if not st.session_state.streaming:
            break
        
        processor.process_event(event)
        count += 1
        
        if count % 10 == 0:
            progress = count / total if total > 0 else 0
            progress_bar.progress(min(progress, 1.0))
            status_text.text(f"Processed {count} events...")
    
    progress_bar.progress(1.0)
    status_text.text(f"✅ Completed! Processed {count} events.")
    st.session_state.streaming = False


def show_overview():
    """Show overview dashboard."""
    processor = st.session_state.processor
    stats = processor.get_stats()
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Edges", stats['edges'])
    with col2:
        st.metric("Total Nodes", stats['nodes'])
    with col3:
        st.metric("Active Levels", stats['levels'])
    with col4:
        if 'performance' in stats:
            throughput = stats['performance'].get('throughput_ops_per_sec', 0)
            st.metric("Throughput", f"{throughput:.1f} ops/s")
        else:
            st.metric("Throughput", "N/A")
    
    st.divider()
    
    # Hierarchy stats
    st.subheader("📊 Hierarchy Statistics")
    hierarchy_stats = stats.get('hierarchy', {})
    level_stats = hierarchy_stats.get('level_stats', {})
    
    if level_stats:
        df_levels = pd.DataFrame([
            {
                'Level': level,
                'Edges': data['edges'],
                'Forest Edges': data['forest_edges'],
                'Nodes': data['nodes']
            }
            for level, data in level_stats.items()
        ])
        
        st.dataframe(df_levels, use_container_width=True)
    else:
        st.info("No levels created yet. Start streaming to see statistics.")
    
    # Performance summary
    if 'performance' in stats:
        st.subheader("⚡ Performance Summary")
        perf = stats['performance']
        
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Total Operations:** {perf.get('total_operations', 0)}")
            st.write(f"**Elapsed Time:** {perf.get('elapsed_time_sec', 0):.2f} seconds")
            st.write(f"**Average Duration:** {perf.get('avg_duration_ms', 0):.2f} ms")
        
        with col2:
            st.write(f"**Throughput:** {perf.get('throughput_ops_per_sec', 0):.2f} ops/s")
            st.write(f"**Recent Throughput:** {perf.get('recent_throughput_ops_per_sec', 0):.2f} ops/s")
            
            op_counts = perf.get('operation_counts', {})
            st.write("**Operation Counts:**")
            for op, count in op_counts.items():
                st.write(f"  - {op}: {count}")


def show_graph_visualization():
    """Show graph visualization."""
    processor = st.session_state.processor
    hierarchy = processor.get_hierarchy()
    
    st.subheader("🕸️ Graph Structure")
    
    # Get reconstructed graph
    try:
        reconstructor = GraphReconstructor(hierarchy)
        graph = reconstructor.reconstruct_graph()
        
        edges = graph.get_all_edges()
        nodes = graph.get_nodes()
        
        st.write(f"**Nodes:** {len(nodes)}, **Edges:** {len(edges)}")
        
        if len(edges) > 0:
            # Create network graph visualization
            import networkx as nx
            
            G = nx.Graph()
            for edge in edges:
                G.add_edge(edge.source, edge.target, weight=edge.weight)
            
            # Use plotly for interactive visualization
            pos = nx.spring_layout(G, k=1, iterations=50)
            
            edge_x = []
            edge_y = []
            for edge in G.edges():
                x0, y0 = pos[edge[0]]
                x1, y1 = pos[edge[1]]
                edge_x.extend([x0, x1, None])
                edge_y.extend([y0, y1, None])
            
            node_x = [pos[node][0] for node in G.nodes()]
            node_y = [pos[node][1] for node in G.nodes()]
            
            fig = go.Figure()
            
            # Add edges
            fig.add_trace(go.Scatter(
                x=edge_x, y=edge_y,
                line=dict(width=0.5, color='#888'),
                hoverinfo='none',
                mode='lines'
            ))
            
            # Add nodes
            fig.add_trace(go.Scatter(
                x=node_x, y=node_y,
                mode='markers',
                marker=dict(
                    size=10,
                    color='lightblue',
                    line=dict(width=2, color='black')
                ),
                text=list(G.nodes()),
                hoverinfo='text'
            ))
            
            fig.update_layout(
                title="Graph Visualization",
                showlegend=False,
                hovermode='closest',
                margin=dict(b=20, l=5, r=5, t=40),
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                height=600
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No edges in graph. Start streaming to see visualization.")
    
    except Exception as e:
        st.error(f"Error visualizing graph: {e}")


def show_performance():
    """Show performance metrics."""
    processor = st.session_state.processor
    monitor = processor.get_monitor()
    
    if monitor is None:
        st.warning("Performance monitoring is disabled.")
        return
    
    st.subheader("⚡ Performance Metrics")
    
    # Get metrics history
    metrics = monitor.get_metrics_history()
    
    if not metrics:
        st.info("No metrics yet. Start streaming to see performance data.")
        return
    
    # Convert to DataFrame
    df = pd.DataFrame([
        {
            'timestamp': pd.Timestamp.fromtimestamp(m.timestamp),
            'duration_ms': m.duration_ms,
            'operation': m.operation_type,
            'edge_count': m.edge_count or 0,
            'node_count': m.node_count or 0,
        }
        for m in metrics
    ])
    
    # Duration over time
    fig1 = px.line(
        df, x='timestamp', y='duration_ms', color='operation',
        title='Operation Duration Over Time',
        labels={'duration_ms': 'Duration (ms)', 'timestamp': 'Time'}
    )
    st.plotly_chart(fig1, use_container_width=True)
    
    # Edge count over time
    fig2 = px.line(
        df, x='timestamp', y='edge_count',
        title='Edge Count Over Time',
        labels={'edge_count': 'Edge Count', 'timestamp': 'Time'}
    )
    st.plotly_chart(fig2, use_container_width=True)
    
    # Operation distribution
    op_counts = df['operation'].value_counts()
    fig3 = px.bar(
        x=op_counts.index, y=op_counts.values,
        title='Operation Distribution',
        labels={'x': 'Operation Type', 'y': 'Count'}
    )
    st.plotly_chart(fig3, use_container_width=True)


def show_query_interface():
    """Show query interface."""
    st.subheader("🔍 Connectivity Query Interface")
    
    processor = st.session_state.processor
    
    col1, col2 = st.columns(2)
    
    with col1:
        node1 = st.text_input("Node 1", value="node_0", key='query_node1')
    with col2:
        node2 = st.text_input("Node 2", value="node_1", key='query_node2')
    
    use_reconstruction = st.checkbox("Use Reconstruction", value=True, key='use_recon')
    
    if st.button("🔍 Query Connectivity", use_container_width=True):
        if node1 and node2:
            start_time = time.time()
            connected = processor.query_connectivity(node1, node2, use_reconstruction=use_reconstruction)
            query_time = (time.time() - start_time) * 1000
            
            if connected:
                st.success(f"✅ Nodes {node1} and {node2} are **connected** (Query time: {query_time:.2f} ms)")
            else:
                st.warning(f"❌ Nodes {node1} and {node2} are **not connected** (Query time: {query_time:.2f} ms)")
        else:
            st.error("Please enter both node names.")
    
    st.divider()
    
    # Connected components
    st.subheader("📦 Connected Components")
    
    if st.button("Get Connected Components", use_container_width=True):
        try:
            hierarchy = processor.get_hierarchy()
            reconstructor = GraphReconstructor(hierarchy)
            components = reconstructor.get_connected_components()
            
            st.write(f"Found **{len(components)}** connected component(s):")
            
            for i, component in enumerate(components, 1):
                with st.expander(f"Component {i} ({len(component)} nodes)"):
                    st.write(", ".join(sorted(component)))
        except Exception as e:
            st.error(f"Error getting components: {e}")


def show_hierarchy_view():
    """Show hierarchy visualization."""
    processor = st.session_state.processor
    hierarchy = processor.get_hierarchy()
    
    st.subheader("📊 AGM Hierarchy Levels")
    
    stats = hierarchy.get_stats()
    level_stats = stats.get('level_stats', {})
    
    if not level_stats:
        st.info("No levels created yet. Start streaming to see hierarchy.")
        return
    
    # Level statistics table
    df = pd.DataFrame([
        {
            'Level': level,
            'Total Edges': data['edges'],
            'Forest Edges': data['forest_edges'],
            'Nodes': data['nodes']
        }
        for level, data in sorted(level_stats.items())
    ])
    
    st.dataframe(df, use_container_width=True)
    
    # Visualization
    fig = go.Figure()
    
    levels = sorted(level_stats.keys())
    total_edges = [level_stats[l]['edges'] for l in levels]
    forest_edges = [level_stats[l]['forest_edges'] for l in levels]
    
    fig.add_trace(go.Bar(
        x=levels,
        y=total_edges,
        name='Total Edges',
        marker_color='lightblue'
    ))
    
    fig.add_trace(go.Bar(
        x=levels,
        y=forest_edges,
        name='Forest Edges',
        marker_color='lightcoral'
    ))
    
    fig.update_layout(
        title='Edges per Level',
        xaxis_title='Level',
        yaxis_title='Edge Count',
        barmode='group',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)


if __name__ == "__main__":
    main()

