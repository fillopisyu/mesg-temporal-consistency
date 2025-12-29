"""Ana graf oluşturucu - MESG Core"""

import networkx as nx
from typing import List, Optional, Dict, Set, Tuple
from loguru import logger

from ..morphology import MorphologyAnalyzer
from ..morphology.contextual_mapper import ContextualTemporalMapper
from .models import (
    EntityNode, EventNode, StateNode,
    Edge, EdgeType, EntityType, TimeInterval, Node
)
from .extractors import SubjectExtractor, RelationExtractor
from .ml_state_detector import get_hybrid_state_detector


class MESGraph:
    """
    MESG Graf Yapısı - NetworkX üzerine kurulu
    
    Node tipleri:
    - Entity: Varlıklar (Ali, araba)
    - Event: Olaylar (koşmak, yemek)
    - State: Durumlar (yorgun, mutlu)
    
    Edge tipleri:
    - PERFORMS: Entity → Event
    - HAS_STATE: Entity → State
    - CAUSES: Event → State
    - PRECEDES: Event → Event
    """
    
    def __init__(self):
        # Directed graph (zamansal sıralama için)
        self.graph = nx.DiGraph()
        
        # Node registries (hızlı erişim için)
        self.entities: Dict[str, EntityNode] = {}
        self.events: Dict[str, EventNode] = {}
        self.states: Dict[str, StateNode] = {}
        
        # Entity aliasları (zamir çözümleme için)
        self.entity_aliases: Dict[str, str] = {}  # alias → entity_id
        
        logger.info("MESGraph oluşturuldu")
    
    def add_entity(self, entity: EntityNode) -> str:
        """Entity node ekle"""
        self.graph.add_node(entity.id, data=entity)
        self.entities[entity.id] = entity
        
        # Alias'ları kaydet
        for alias in entity.aliases:
            self.entity_aliases[alias.lower()] = entity.id
        self.entity_aliases[entity.name.lower()] = entity.id
        
        logger.debug(f"Entity eklendi: {entity.name} (ID: {entity.id})")
        return entity.id
    
    def add_event(self, event: EventNode) -> str:
        """Event node ekle"""
        self.graph.add_node(event.id, data=event)
        self.events[event.id] = event
        
        logger.debug(f"Event eklendi: {event.action} @t={event.timestamp}")
        return event.id
    
    def add_state(self, state: StateNode) -> str:
        """State node ekle"""
        self.graph.add_node(state.id, data=state)
        self.states[state.id] = state
        
        logger.debug(f"State eklendi: {state.state_name} @t={state.timestamp}")
        return state.id
    
    def add_edge(self, edge: Edge) -> str:
        """Edge ekle"""
        self.graph.add_edge(
            edge.source_id,
            edge.target_id,
            key=edge.id,
            data=edge
        )
        
        logger.debug(f"Edge eklendi: {edge}")
        return edge.id
    
    def find_entity(self, name: str) -> Optional[EntityNode]:
        """Entity'yi ada veya alias'a göre bul"""
        entity_id = self.entity_aliases.get(name.lower())
        if entity_id:
            return self.entities.get(entity_id)
        return None
    
    def get_or_create_entity(
        self,
        name: str,
        entity_type: EntityType = EntityType.UNKNOWN
    ) -> EntityNode:
        """Entity bul veya yarat"""
        existing = self.find_entity(name)
        if existing:
            return existing
        
        # Yeni entity yarat
        entity = EntityNode(
            name=name,
            entity_type=entity_type,
            aliases=[name]
        )
        self.add_entity(entity)
        return entity
    
    def get_entity_state_at(
        self,
        entity_id: str,
        timestamp: float
    ) -> List[StateNode]:
        """Belirli zamanda entity'nin durumlarını getir"""
        states = []
        
        # Entity'den çıkan HAS_STATE edge'leri bul
        for _, target_id, edge_data in self.graph.out_edges(entity_id, data=True):
            edge = edge_data.get('data')
            if edge and edge.edge_type == EdgeType.HAS_STATE:
                state = self.states.get(target_id)
                if state and state.is_active_at(timestamp):
                    states.append(state)
        
        return states
    
    def get_events_in_range(
        self,
        start: float,
        end: float
    ) -> List[EventNode]:
        """Zaman aralığındaki olayları getir"""
        return [
            event for event in self.events.values()
            if start <= event.timestamp <= end
        ]
    
    def get_timeline(self) -> List[Tuple[float, Node]]:
        """Tüm node'ları zamansal sıraya göre getir"""
        timeline = []
        
        for entity in self.entities.values():
            timeline.append((entity.timestamp, entity))
        
        for event in self.events.values():
            timeline.append((event.timestamp, event))
        
        for state in self.states.values():
            timeline.append((state.timestamp, state))
        
        # Zamana göre sırala
        timeline.sort(key=lambda x: x[0])
        return timeline
    
    def export_dict(self) -> Dict:
        """Graf'ı dictionary'ye dönüştür (serialization için)"""
        return {
            'entities': [e.to_dict() for e in self.entities.values()],
            'events': [e.to_dict() for e in self.events.values()],
            'states': [s.to_dict() for s in self.states.values()],
            'edges': [
                edge_data['data'].to_dict()
                for _, _, edge_data in self.graph.edges(data=True)
            ]
        }
    
    def get_node_count(self) -> Dict[str, int]:
        """Node sayılarını getir"""
        return {
            'entities': len(self.entities),
            'events': len(self.events),
            'states': len(self.states),
            'edges': self.graph.number_of_edges()
        }


class GraphBuilder:
    """
    Graf oluşturucu - Cümlelerden graf oluşturur
    
    Pipeline:
    1. Morfolojik analiz
    2. Özne çıkarma
    3. Node oluşturma (Entity, Event, State)
    4. İlişki çıkarma
    5. Edge oluşturma
    """
    
    def __init__(self):
        self.morphology = MorphologyAnalyzer()
        self.temporal_mapper = ContextualTemporalMapper()
        self.subject_extractor = SubjectExtractor()
        self.relation_extractor = RelationExtractor()
        self.state_detector = get_hybrid_state_detector()  # ML + Pattern hybrid
        
        logger.info("GraphBuilder başlatıldı")
    
    def build_from_text(self, text: str) -> MESGraph:
        """
        Metinden graf oluştur
        
        Args:
            text: Analiz edilecek metin (bir veya birden fazla cümle)
            
        Returns:
            MESGraph instance
        """
        graph = MESGraph()
        
        # Morfolojik analiz
        sentence_analyses = self.morphology.analyze_text(text)
        
        # Her cümleyi işle
        previous_event = None
        
        for analysis in sentence_analyses:
            sentence_graph = self._process_sentence(analysis, graph)
            
            # Ardışık olayları PRECEDES ile bağla
            if previous_event and sentence_graph.get('event'):
                edge = Edge(
                    source_id=previous_event,
                    target_id=sentence_graph['event'],
                    edge_type=EdgeType.PRECEDES,
                    timestamp=sentence_graph.get('timestamp', 0),
                    temporal_relation='after'
                )
                graph.add_edge(edge)
            
            if sentence_graph.get('event'):
                previous_event = sentence_graph['event']
        
        logger.info(f"Graf oluşturuldu: {graph.get_node_count()}")
        return graph
    
    def _process_sentence(
        self,
        analysis: 'SentenceAnalysis',
        graph: MESGraph
    ) -> Dict:
        """
        Tek cümleyi işle
        
        Returns:
            {'entity': entity_id, 'event': event_id, 'state': state_id, 'timestamp': float}
        """
        result = {}
        sentence = analysis.raw_text
        
        # Fiilleri al
        verbs = analysis.get_verbs()
        if not verbs:
            logger.debug(f"Fiil bulunamadı: {sentence}")
            return result
        
        # Ana fiil (genelde son fiil)
        main_verb = verbs[-1]
        
        # Bağlamsal zamansal değer ayarla
        adjusted_temporal, time_expr = self.temporal_mapper.adjust_temporal_value(
            main_verb.temporal_value or 0,
            sentence
        )
        
        discrete_temporal = self.temporal_mapper.get_discrete_value(adjusted_temporal)
        result['timestamp'] = discrete_temporal
        
        # Özne çıkar
        subject_name, subject_type = self.subject_extractor.extract_subject(
            sentence,
            main_verb
        )
        
        # Entity node (özne)
        entity = graph.get_or_create_entity(
            name=subject_name,
            entity_type=EntityType.PERSON if subject_type == 'explicit' else EntityType.UNKNOWN
        )
        result['entity'] = entity.id
        
        # Durum kontrolü (Hybrid: ML + Pattern)
        state_info = self.state_detector.detect(
            sentence=sentence,
            action_verb=main_verb.root
        )
        
        if state_info:
            # State node oluştur
            state = StateNode(
                state_name=state_info['state_name'],
                timestamp=discrete_temporal,
                validity=TimeInterval(
                    start=discrete_temporal,
                    end=None,  # Henüz bilinmiyor
                    is_active=True
                ),
                is_critical=state_info.get('is_critical', False),
                is_permanent=state_info.get('is_permanent', False),
                properties={'verb': state_info.get('verb')}
            )
            state_id = graph.add_state(state)
            result['state'] = state_id
            
            # Entity → State edge
            edge = Edge(
                source_id=entity.id,
                target_id=state_id,
                edge_type=EdgeType.HAS_STATE,
                timestamp=discrete_temporal
            )
            graph.add_edge(edge)
        
        # Event node oluştur
        event = EventNode(
            action=main_verb.root,
            verb=main_verb.word,
            timestamp=discrete_temporal,
            duration=main_verb.duration,
            completed=main_verb.is_completed(),
            tense=main_verb.tense.value,
            aspect=main_verb.aspect.value,
            polarity=main_verb.polarity.value,
            properties={
                'sentence': sentence,
                'time_expression': time_expr.text if time_expr else None
            }
        )
        event_id = graph.add_event(event)
        result['event'] = event_id
        
        # Entity → Event edge (PERFORMS)
        edge = Edge(
            source_id=entity.id,
            target_id=event_id,
            edge_type=EdgeType.PERFORMS,
            timestamp=discrete_temporal
        )
        graph.add_edge(edge)
        
        # Event → State edge (CAUSES) eğer durum varsa
        if state_info and result.get('state'):
            edge = Edge(
                source_id=event_id,
                target_id=result['state'],
                edge_type=EdgeType.CAUSES,
                timestamp=discrete_temporal
            )
            graph.add_edge(edge)
        
        logger.debug(f"Cümle işlendi: {sentence[:50]}... → {result}")
        return result

