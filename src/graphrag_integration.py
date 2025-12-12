"""
Integration layer for connecting streaming graph maintenance with GraphRAG.

This module provides interfaces for using the AGM sketch hierarchy in GraphRAG
scenarios where entities and relations arrive as a stream.
"""

from typing import List, Dict, Set, Optional, Iterator
from datetime import datetime

from src.streaming_processor import StreamingProcessor
from src.edge import Edge
from src.reconstruction import GraphReconstructor
from src.agm_hierarchy import AGMSketchHierarchy


class EntityRelation:
    """
    Represents an entity-relation pair for GraphRAG.
    
    Attributes:
        source_entity: Source entity identifier
        target_entity: Target entity identifier
        relation_type: Type of relation (e.g., "mentions", "references", "related_to")
        weight: Confidence or strength of relation
        metadata: Additional metadata (e.g., document ID, timestamp)
    """
    
    def __init__(
        self,
        source_entity: str,
        target_entity: str,
        relation_type: str = "related_to",
        weight: float = 1.0,
        metadata: Optional[Dict] = None
    ) -> None:
        """
        Initialize entity-relation.
        
        Args:
            source_entity: Source entity identifier
            target_entity: Target entity identifier
            relation_type: Type of relation
            weight: Relation weight/confidence
            metadata: Additional metadata
        """
        self.source_entity = source_entity
        self.target_entity = target_entity
        self.relation_type = relation_type
        self.weight = weight
        self.metadata = metadata or {}
    
    def to_edge(self) -> Edge:
        """
        Convert to Edge for graph processing.
        
        Returns:
            Edge object
        """
        return Edge(
            source=self.source_entity,
            target=self.target_entity,
            weight=self.weight,
            timestamp=self.metadata.get('timestamp')
        )
    
    def __repr__(self) -> str:
        """String representation."""
        return f"EntityRelation({self.source_entity} --[{self.relation_type}]--> {self.target_entity})"


class GraphRAGIntegration:
    """
    Integration layer for GraphRAG with streaming graph maintenance.
    
    Provides high-level interface for:
    - Processing entity-relation streams
    - Querying entity connectivity
    - Retrieving entity neighborhoods
    - Maintaining knowledge graph structure
    """
    
    def __init__(self, seed: int = None, enable_monitoring: bool = True) -> None:
        """
        Initialize GraphRAG integration.
        
        Args:
            seed: Optional random seed for reproducibility
            enable_monitoring: Whether to enable performance monitoring
        """
        self._processor = StreamingProcessor(seed=seed, enable_monitoring=enable_monitoring)
        self._entity_metadata: Dict[str, Dict] = {}  # Store entity metadata
        self._relation_metadata: Dict[tuple[str, str], Dict] = {}  # Store relation metadata
    
    def add_entity_relation(
        self,
        source_entity: str,
        target_entity: str,
        relation_type: str = "related_to",
        weight: float = 1.0,
        metadata: Optional[Dict] = None
    ) -> bool:
        """
        Add an entity-relation to the knowledge graph.
        
        Args:
            source_entity: Source entity identifier
            target_entity: Target entity identifier
            relation_type: Type of relation
            weight: Relation weight/confidence
            metadata: Additional metadata
            
        Returns:
            True if relation was added, False if it already existed
        """
        entity_rel = EntityRelation(
            source_entity=source_entity,
            target_entity=target_entity,
            relation_type=relation_type,
            weight=weight,
            metadata=metadata or {}
        )
        
        edge = entity_rel.to_edge()
        result = self._processor.insert_edge(
            edge.source,
            edge.target,
            edge.weight,
            edge.timestamp
        )
        
        if result:
            # Store metadata
            self._entity_metadata[source_entity] = metadata or {}
            self._entity_metadata[target_entity] = metadata or {}
            edge_tuple = edge.normalized()
            self._relation_metadata[edge_tuple] = {
                'relation_type': relation_type,
                'weight': weight,
                'metadata': metadata or {}
            }
        
        return result
    
    def remove_entity_relation(
        self,
        source_entity: str,
        target_entity: str
    ) -> bool:
        """
        Remove an entity-relation from the knowledge graph.
        
        Args:
            source_entity: Source entity identifier
            target_entity: Target entity identifier
            
        Returns:
            True if relation was removed, False if it didn't exist
        """
        edge = Edge(source_entity, target_entity)
        result = self._processor.delete_edge(edge.source, edge.target)
        
        if result:
            edge_tuple = edge.normalized()
            if edge_tuple in self._relation_metadata:
                del self._relation_metadata[edge_tuple]
        
        return result
    
    def process_entity_relation_stream(
        self,
        relations: Iterator[EntityRelation]
    ) -> int:
        """
        Process a stream of entity-relations.
        
        Args:
            relations: Iterator of EntityRelation objects
            
        Returns:
            Number of relations processed
        """
        count = 0
        for relation in relations:
            self.add_entity_relation(
                relation.source_entity,
                relation.target_entity,
                relation.relation_type,
                relation.weight,
                relation.metadata
            )
            count += 1
        return count
    
    def are_entities_connected(
        self,
        entity1: str,
        entity2: str,
        use_reconstruction: bool = True
    ) -> bool:
        """
        Check if two entities are connected in the knowledge graph.
        
        Args:
            entity1: First entity identifier
            entity2: Second entity identifier
            use_reconstruction: Whether to use reconstruction for accuracy
            
        Returns:
            True if entities are connected, False otherwise
        """
        return self._processor.query_connectivity(
            entity1,
            entity2,
            use_reconstruction=use_reconstruction
        )
    
    def get_entity_neighborhood(
        self,
        entity: str,
        max_hops: int = 1
    ) -> Set[str]:
        """
        Get neighboring entities within specified hops.
        
        Args:
            entity: Entity identifier
            max_hops: Maximum number of hops (default: 1 for direct neighbors)
            
        Returns:
            Set of neighboring entity identifiers
        """
        # Reconstruct graph to get full structure
        hierarchy = self._processor.get_hierarchy()
        reconstructor = GraphReconstructor(hierarchy)
        graph = reconstructor.reconstruct_graph()
        
        neighbors = set()
        current_level = {entity}
        visited = {entity}
        
        for hop in range(max_hops):
            next_level = set()
            for node in current_level:
                node_neighbors = graph.get_neighbors(node)
                for neighbor in node_neighbors:
                    if neighbor not in visited:
                        neighbors.add(neighbor)
                        next_level.add(neighbor)
                        visited.add(neighbor)
            current_level = next_level
        
        return neighbors
    
    def get_connected_entities(self, entity: str) -> Set[str]:
        """
        Get all entities connected to the given entity.
        
        Args:
            entity: Entity identifier
            
        Returns:
            Set of all connected entity identifiers
        """
        hierarchy = self._processor.get_hierarchy()
        reconstructor = GraphReconstructor(hierarchy)
        components = reconstructor.get_connected_components()
        
        # Find component containing the entity
        for component in components:
            if entity in component:
                return component - {entity}  # Exclude the entity itself
        
        return set()
    
    def get_entity_statistics(self) -> Dict:
        """
        Get statistics about entities and relations.
        
        Returns:
            Dictionary with statistics
        """
        hierarchy = self._processor.get_hierarchy()
        stats = self._processor.get_stats()
        
        return {
            'total_entities': stats['nodes'],
            'total_relations': stats['edges'],
            'active_levels': stats['levels'],
            'unique_entities': len(self._entity_metadata),
            'unique_relations': len(self._relation_metadata),
            'hierarchy_stats': hierarchy.get_stats(),
        }
    
    def get_relation_types(self) -> Dict[str, int]:
        """
        Get distribution of relation types.
        
        Returns:
            Dictionary mapping relation type to count
        """
        relation_types = {}
        for metadata in self._relation_metadata.values():
            rel_type = metadata.get('relation_type', 'unknown')
            relation_types[rel_type] = relation_types.get(rel_type, 0) + 1
        return relation_types
    
    def get_processor(self) -> StreamingProcessor:
        """
        Get the underlying streaming processor.
        
        Returns:
            StreamingProcessor instance
        """
        return self._processor
    
    def reset(self) -> None:
        """Reset the integration (clear all data)."""
        self._processor.reset()
        self._entity_metadata.clear()
        self._relation_metadata.clear()
    
    def __repr__(self) -> str:
        """String representation."""
        stats = self.get_entity_statistics()
        return f"GraphRAGIntegration(entities={stats['total_entities']}, relations={stats['total_relations']})"


def create_entity_relation_from_text(
    text: str,
    source_entity: str,
    target_entity: str,
    relation_type: str = "mentions",
    weight: float = 1.0
) -> EntityRelation:
    """
    Create an entity-relation from text (for document processing scenarios).
    
    Args:
        text: Source text/document
        source_entity: Source entity extracted from text
        target_entity: Target entity extracted from text
        relation_type: Type of relation
        weight: Relation weight
        
    Returns:
        EntityRelation object
    """
    metadata = {
        'source_text': text[:100],  # First 100 chars
        'timestamp': datetime.now(),
        'extracted_from': 'text'
    }
    
    return EntityRelation(
        source_entity=source_entity,
        target_entity=target_entity,
        relation_type=relation_type,
        weight=weight,
        metadata=metadata
    )

