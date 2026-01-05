"""Ana graf oluşturucu - MESG Core"""

import networkx as nx
from typing import List, Optional, Dict, Set, Tuple
import re
from loguru import logger

from ..morphology import MorphologyAnalyzer
from ..morphology.contextual_mapper import ContextualTemporalMapper
from ..morphology.ml_temporal_extractor import get_hybrid_extractor
from .models import (
    EntityNode, EventNode, StateNode,
    Edge, EdgeType, EntityType, TimeInterval, Node
)
from .extractors import SubjectExtractor, RelationExtractor
from .ml_state_detector import get_hybrid_state_detector
from .coreference_resolver import CoreferenceResolver
from .spacy_subject_extractor import SpacySubjectExtractor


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
        
        # Edge registry
        self.edges: List[Edge] = []
        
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
        
        # Edge listesine de ekle
        self.edges.append(edge)
        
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
    
    def __init__(self, use_stanza: bool = True, use_spacy: bool = False):
        """
        Args:
            use_stanza: Stanza dependency parser kullan (varsayılan: True, EN İYİ)
            use_spacy: spaCy kullan (varsayılan: False, Türkçe model yok)
        """
        self.morphology = MorphologyAnalyzer()
        self.temporal_mapper = ContextualTemporalMapper()
        self.temporal_extractor = get_hybrid_extractor()
        self.relation_extractor = RelationExtractor()
        self.state_detector = get_hybrid_state_detector()  # ML + Pattern hybrid
        
        # Coreference: Enhanced version kullan
        try:
            from .enhanced_coreference import EnhancedCoreferenceResolver
            self.coreference_resolver = EnhancedCoreferenceResolver(use_stanza=use_stanza)
            self.use_enhanced_coref = True
            logger.info("EnhancedCoreferenceResolver yüklendi")
        except Exception as e:
            self.coreference_resolver = CoreferenceResolver()
            self.use_enhanced_coref = False
            logger.warning(f"Enhanced coref yüklenemedi, fallback: {e}")
        
        # Öncelik sırası: Stanza > spaCy > Kural tabanlı
        self.use_stanza = False
        self.use_spacy = False
        
        # 1. Stanza dene (en iyi)
        if use_stanza:
            try:
                from .stanza_parser import StanzaSubjectExtractor
                self.stanza_extractor = StanzaSubjectExtractor()
                if self.stanza_extractor.is_available():
                    self.use_stanza = True
                    logger.info("GraphBuilder başlatıldı (Stanza + EnhancedCoref)")
            except Exception as e:
                logger.warning(f"Stanza yüklenemedi: {e}")
        
        # 2. spaCy dene (fallback)
        if not self.use_stanza and use_spacy:
            self.spacy_extractor = SpacySubjectExtractor()
            if self.spacy_extractor.is_available():
                self.use_spacy = True
                logger.info("GraphBuilder başlatıldı (spaCy + coreference)")
        
        # 3. Kural tabanlı (son fallback)
        self.subject_extractor = SubjectExtractor()
        if not self.use_stanza and not self.use_spacy:
            logger.info("GraphBuilder başlatıldı (rule-based + coreference)")
    
    def build_from_text(self, text: str) -> MESGraph:
        """
        Metinden graf oluştur
        
        Args:
            text: Analiz edilecek metin (bir veya birden fazla cümle)
            
        Returns:
            MESGraph instance
        """
        graph = MESGraph()
        
        # Coreference resolver'ı sıfırla (yeni metin için)
        if hasattr(self.coreference_resolver, 'reset'):
            self.coreference_resolver.reset()
        
        # PRO-DROP: Stanza geçmişini sıfırla (Belge Bölüm 5.3)
        if self.use_stanza:
            try:
                from .stanza_parser import reset_stanza_history
                reset_stanza_history()
                logger.debug("🔄 Stanza PRO-DROP geçmişi sıfırlandı")
            except Exception as e:
                logger.debug(f"Stanza reset hatası: {e}")
        
        # Morfolojik analiz
        sentence_analyses = self.morphology.analyze_text(text)
        
        # Son bilinen entity (fallback için)
        last_known_entity = None
        
        # Her cümleyi işle
        previous_event = None
        
        for idx, analysis in enumerate(sentence_analyses):
            sentence = analysis.raw_text
            
            # Fiil şahıs ekini al (Zemberek'ten)
            verb_person = None
            if analysis.main_verb and analysis.main_verb.person:
                verb_person = analysis.main_verb.person.value
            
            # EnhancedCoreference ile özne çöz
            resolved_subject = None
            coref_confidence = 0.0
            
            if self.use_enhanced_coref:
                try:
                    # Enhanced resolver kullan
                    name, rtype, conf, is_ambig = self.coreference_resolver.process_sentence(
                        sentence, 
                        verb_person or '3sg'
                    )
                    if name and not is_ambig:
                        resolved_subject = name
                        coref_confidence = conf
                        logger.debug(f"✅ EnhancedCoref: '{sentence[:30]}...' → {name} (conf={conf:.2f})")
                except Exception as e:
                    logger.debug(f"Enhanced coref hatası: {e}")
            
            # Fallback: Stanza nsubj kontrol et
            if not resolved_subject and self.use_stanza:
                try:
                    subjects, stype, conf = self.stanza_extractor.extract_subject(
                        sentence,
                        {'person': verb_person}
                    )
                    
                    # SADECE gerçek nsubj/ner_person kabul et
                    if subjects and stype in ['nsubj', 'nsubj_propn', 'ner_person']:
                        resolved_subject = subjects[0]
                        coref_confidence = conf
                        last_known_entity = resolved_subject
                        logger.debug(f"✅ Stanza {stype}: '{sentence[:30]}...' → {resolved_subject}")
                    else:
                        # Stanza entity bulamadı
                        logger.debug(f"⚠️ Stanza entity bulamadı: {sentence[:40]}")
                        
                        # Last known entity kullan
                        if last_known_entity:
                            resolved_subject = last_known_entity
                            coref_confidence = 0.70
                            logger.debug(f"   → Last entity: {last_known_entity}")
                        elif verb_person:
                            # Gizli özne (Ben/Sen/O)
                            person_map = {'1sg': 'Ben', '2sg': 'Sen', '3sg': 'O',
                                          '1pl': 'Biz', '2pl': 'Siz', '3pl': 'Onlar'}
                            resolved_subject = person_map.get(verb_person, 'O')
                            coref_confidence = 0.50
                            logger.debug(f"   → Null subject: {resolved_subject}")
                        
                except Exception as e:
                    logger.debug(f"Stanza hatası: {e}")
            
            # If still unresolved, use rule-based subject
            if not resolved_subject:
                subject, stype = self.subject_extractor.extract_subject(sentence, analysis.main_verb)
                if subject:
                    resolved_subject = subject
                    coref_confidence = 0.60
                    logger.debug(f"INFO rule-based subject: {resolved_subject} ({stype})")
            
            # Final fallback: last entity or person suffix
            if not resolved_subject:
                if last_known_entity:
                    resolved_subject = last_known_entity
                    coref_confidence = 0.70
                    logger.debug(f"WARN fallback (son entity): {resolved_subject}")
                elif verb_person:
                    # Infer from person suffix
                    person_map = {'1sg': 'Ben', '2sg': 'Sen', '3sg': 'O',
                                  '1pl': 'Biz', '2pl': 'Siz', '3pl': 'Onlar'}
                    resolved_subject = person_map.get(verb_person, 'O')
                    coref_confidence = 0.50
                    logger.debug(f"WARN fallback (person suffix): {resolved_subject}")
            # Process sentence
            sentence_graph = self._process_sentence(
                analysis, 
                graph,
                resolved_subject=resolved_subject
            )
            
            # Link sequential events with PRECEDES
            events_in_sentence = sentence_graph.get('events', [])
            if previous_event and events_in_sentence:
                edge = Edge(
                    source_id=previous_event,
                    target_id=events_in_sentence[0],
                    edge_type=EdgeType.PRECEDES,
                    timestamp=sentence_graph.get('timestamp', 0),
                    temporal_relation='after'
                )
                graph.add_edge(edge)
            
            # Order events within sentence
            if len(events_in_sentence) > 1:
                for first, second in zip(events_in_sentence, events_in_sentence[1:]):
                    edge = Edge(
                        source_id=first,
                        target_id=second,
                        edge_type=EdgeType.PRECEDES,
                        timestamp=sentence_graph.get('timestamp', 0),
                        temporal_relation='after'
                    )
                    graph.add_edge(edge)
            
            if events_in_sentence:
                previous_event = events_in_sentence[-1]
            # Update last entity
            if sentence_graph.get('entity'):
                entity_obj = graph.entities.get(sentence_graph['entity'])
                if entity_obj and entity_obj.name not in ['O', 'Ben', 'Sen', 'Biz', 'Siz', 'Onlar']:
                    last_known_entity = entity_obj.name
        
        logger.info(f"Graf oluşturuldu: {graph.get_node_count()}")
        return graph
    
    def _process_sentence(
        self,
        analysis: 'SentenceAnalysis',
        graph: MESGraph,
        resolved_subject: Optional[str] = None  # Coreference-resolved subject (if any)
    ) -> Dict:
        """
        Process a single sentence.
        
        Args:
            analysis: Morfolojik analiz sonucu
            graph: MESGraph instance
            resolved_subject: Coreference resolution subject (if any)
        
        Returns:
            {'entity': entity_id, 'events': [event_id, ...], 'states': [state_id, ...], 'timestamp': float}
        """
        result = {}
        sentence = analysis.raw_text
        
        # Collect verbs in sentence order
        verbs = [t for t in analysis.tokens if t.is_verb()]
        if not verbs:
            logger.debug(f"Fiil bulunamadi: {sentence}")
            return result
        
        # Determine subject: use resolved_subject only
        if resolved_subject:
            subject_name = resolved_subject
            subject_type = 'resolved'
            confidence = 0.85
            logger.debug(f"Resolved subject: {subject_name}")
        else:
            # Fallback: subject unresolved - use "O"
            subject_name = 'O'
            subject_type = 'unknown'
            confidence = 0.30
            logger.debug("WARN subject unresolved, fallback='O'")
        
        # Entity node (?zne)
        entity = graph.get_or_create_entity(
            name=subject_name,
            entity_type=EntityType.PERSON if subject_type == 'explicit' else EntityType.UNKNOWN
        )
        result['entity'] = entity.id
        
        # Konum tespiti
        locations = self._extract_locations(sentence)
        location_timestamp = None
        
        result['events'] = []
        result['states'] = []
        result['timestamps'] = []
        result['timestamp'] = None
        
        for verb in verbs:
            # Adjust contextual temporal value
            adjusted_temporal, time_expr = self.temporal_extractor.adjust_temporal_value(
                verb.temporal_value or 0,
                sentence
            )
            
            discrete_temporal = self.temporal_mapper.get_discrete_value(adjusted_temporal)
            result['timestamps'].append(discrete_temporal)
            if result['timestamp'] is None:
                result['timestamp'] = discrete_temporal
            
            if locations and location_timestamp is None:
                location_timestamp = discrete_temporal
            
            time_expr_text = self._get_time_expr_text(time_expr)
            
            # Durum kontrol? (Hybrid: ML + Pattern)
            state_info = self.state_detector.detect(
                sentence=sentence,
                action_verb=verb.root
            )
            
            state_id = None
            if state_info:
                # State node olu?tur
                state = StateNode(
                    state_name=state_info['state_name'],
                    timestamp=discrete_temporal,
                    validity=TimeInterval(
                        start=discrete_temporal,
                        end=None,  # Hen?z bilinmiyor
                        is_active=True
                    ),
                    is_critical=state_info.get('is_critical', False),
                    is_permanent=state_info.get('is_permanent', False),
                    properties={'verb': state_info.get('verb')}
                )
                state_id = graph.add_state(state)
                result['states'].append(state_id)
                
                # Entity ? State edge
                edge = Edge(
                    source_id=entity.id,
                    target_id=state_id,
                    edge_type=EdgeType.HAS_STATE,
                    timestamp=discrete_temporal
                )
                graph.add_edge(edge)
            
            # Event node olu?tur
            event = EventNode(
                action=verb.root,
                verb=verb.word,
                timestamp=discrete_temporal,
                duration=verb.duration,
                completed=verb.is_completed(),
                tense=verb.tense.value,
                aspect=verb.aspect.value,
                polarity=verb.polarity.value,
                properties={
                    'sentence': sentence,
                    'time_expression': time_expr_text
                }
            )
            event_id = graph.add_event(event)
            result['events'].append(event_id)
            
            # Entity -> Event edge (PERFORMS)
            edge = Edge(
                source_id=entity.id,
                target_id=event_id,
                edge_type=EdgeType.PERFORMS,
                timestamp=discrete_temporal
            )
            graph.add_edge(edge)
            
            # Event -> State edge (CAUSES) if state exists
            if state_id:
                edge = Edge(
                    source_id=event_id,
                    target_id=state_id,
                    edge_type=EdgeType.CAUSES,
                    timestamp=discrete_temporal
                )
                graph.add_edge(edge)
        
        if locations and location_timestamp is not None:
            for location in locations:
                location_entity = graph.get_or_create_entity(
                    name=location,
                    entity_type=EntityType.LOCATION
                )
                edge = Edge(
                    source_id=entity.id,
                    target_id=location_entity.id,
                    edge_type=EdgeType.LOCATED_AT,
                    timestamp=location_timestamp
                )
                graph.add_edge(edge)
        
        logger.debug(f"Sentence processed: {sentence[:50]}... -> {result}")
        return result

    def _get_time_expr_text(self, time_expr) -> Optional[str]:
        """Temporal ifade metnini normalize et"""
        if not time_expr:
            return None
        if isinstance(time_expr, dict):
            return time_expr.get('text')
        return getattr(time_expr, 'text', None)

    def _extract_locations(self, sentence: str) -> List[str]:
        """Basit konum tespiti (-da/-de/-ta/-te ekleri)"""
        locations = set()
        
        proper_pattern = re.compile(
            r"\b([A-Z\u00c7\u011e\u0130\u00d6\u015e\u00dc][\w\u00c7\u011e\u0130\u00d6\u015e\u00dc\u00e7\u011f\u0131\u00f6\u015f\u00fc]+)'?(?:d[ae]|t[ae])\b"
        )
        common_pattern = re.compile(
            r"\b([a-z\u00e7\u011f\u0131\u00f6\u015f\u00fc]+)(?:d[ae]|t[ae])\b"
        )
        
        for match in proper_pattern.findall(sentence):
            locations.add(match)
        
        for match in common_pattern.findall(sentence):
            locations.add(match)
        
        return list(locations)
        
        # Ana fiil (genelde son fiil)
        main_verb = verbs[-1]
        
        # Bağlamsal zamansal değer ayarla
        adjusted_temporal, time_expr = self.temporal_mapper.adjust_temporal_value(
            main_verb.temporal_value or 0,
            sentence
        )
        
        discrete_temporal = self.temporal_mapper.get_discrete_value(adjusted_temporal)
        result['timestamp'] = discrete_temporal
        
        # Özne belirle: SADECE resolved_subject kullan (artık build_from_text'te belirleniyor)
        if resolved_subject:
            subject_name = resolved_subject
            subject_type = 'resolved'
            confidence = 0.85
            logger.debug(f"✅ Resolved subject: {subject_name}")
        else:
            # Fallback: subject bulunamadı - "O" kullan
            subject_name = 'O'
            subject_type = 'unknown'
            confidence = 0.30
            logger.debug(f"⚠️ Subject bulunamadı, fallback='O'")
        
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
        
        logger.debug(f"Sentence processed: {sentence[:50]}... -> {result}")
        return result
