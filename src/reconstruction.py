"""
Query-time graph reconstruction from AGM sketch hierarchy.

Reconstructs an approximate graph by merging spanning forests from all levels
of the AGM hierarchy. This provides more accurate connectivity queries.
"""

from typing import List, Set, Optional
from src.edge import Edge
from src.graph import Graph
from src.agm_hierarchy import AGMSketchHierarchy


class GraphReconstructor:
    """
    Reconstructs an approximate graph from AGM sketch hierarchy.
    
    Merges all spanning forests from all levels to create a more complete
    representation of the graph structure.
    """
    
    def __init__(self, hierarchy: AGMSketchHierarchy) -> None:
        """
        Initialize reconstructor with an AGM hierarchy.
        
        Args:
            hierarchy: AGMSketchHierarchy to reconstruct from
        """
        self._hierarchy = hierarchy
    
    def reconstruct_graph(self) -> Graph:
        """
        Reconstruct approximate graph by merging spanning forests from all levels.
        
        Returns:
            Graph containing all edges from all spanning forests
        """
        reconstructed = Graph()
        
        # Get spanning forests from all levels
        forests = self._hierarchy.get_spanning_forests()
        
        # Add all edges from all forests
        for level, forest_edges in forests.items():
            for edge in forest_edges:
                reconstructed.add_edge(edge)
        
        return reconstructed
    
    def query_connectivity(self, u: str, v: str) -> bool:
        """
        Query connectivity using reconstructed graph.
        
        This is more accurate than querying individual levels because
        it merges all spanning forests.
        
        Args:
            u: First node identifier
            v: Second node identifier
            
        Returns:
            True if nodes are connected in reconstructed graph, False otherwise
        """
        graph = self.reconstruct_graph()
        return graph.is_connected(u, v)
    
    def get_connected_components(self) -> List[Set[str]]:
        """
        Get connected components from reconstructed graph.
        
        Returns:
            List of sets, where each set contains nodes in one component
        """
        graph = self.reconstruct_graph()
        return graph.get_connected_components()
    
    def get_reconstructed_edges(self) -> List[Edge]:
        """
        Get all edges in the reconstructed graph.
        
        Returns:
            List of all edges from merged spanning forests
        """
        graph = self.reconstruct_graph()
        return graph.get_all_edges()
    
    def num_reconstructed_edges(self) -> int:
        """
        Get number of edges in reconstructed graph.
        
        Returns:
            Number of edges
        """
        graph = self.reconstruct_graph()
        return graph.num_edges()
    
    def num_reconstructed_nodes(self) -> int:
        """
        Get number of nodes in reconstructed graph.
        
        Returns:
            Number of nodes
        """
        graph = self.reconstruct_graph()
        return graph.num_nodes()


def reconstruct_from_hierarchy(hierarchy: AGMSketchHierarchy) -> Graph:
    """
    Convenience function to reconstruct graph from hierarchy.
    
    Args:
        hierarchy: AGMSketchHierarchy to reconstruct from
        
    Returns:
        Reconstructed Graph
    """
    reconstructor = GraphReconstructor(hierarchy)
    return reconstructor.reconstruct_graph()

