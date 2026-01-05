"""Mantıksal kısıt kuralları - First-order logic"""

from dataclasses import dataclass
from typing import List, Dict, Callable, Optional
from enum import Enum
from loguru import logger


class RulePriority(Enum):
    """Kural önceliği"""
    CRITICAL = 1      # İhlal edilemez (ölü → eylem yok)
    HIGH = 2          # Ciddi ihlal (konum çakışması)
    MEDIUM = 3        # Orta seviye (durum sürekliliği)
    LOW = 4           # Uyarı seviyesi (olası tutarsızlık)


@dataclass
class ConstraintRule:
    """
    Tek bir kısıt kuralı
    
    Format: IF condition THEN action
    
    Örnek:
        IF ölü(X, t) THEN NOT eylem(X, t'>t)
    """
    
    id: str                           # Kural ID
    name: str                         # İnsan okunabilir ad
    description: str                  # Açıklama
    priority: RulePriority            # Öncelik
    
    # Kural fonksiyonu: (graph, context) → List[violation]
    check_function: Callable
    
    # Düzeltme fonksiyonu (opsiyonel)
    fix_function: Optional[Callable] = None
    
    # Meta bilgiler
    category: str = "general"         # Kategori (lifecycle, physical, temporal)
    enabled: bool = True              # Aktif mi?


class RuleEngine:
    """
    Kural motoru - Tüm kuralları yönetir ve uygular
    """
    
    def __init__(self):
        self.rules: Dict[str, ConstraintRule] = {}
        self._register_default_rules()
        logger.info(f"RuleEngine başlatıldı ({len(self.rules)} kural)")
    
    def _register_default_rules(self):
        """Varsayılan kuralları kaydet"""
        
        # === 1. YAŞAM DÖNGÜSÜ KURALLARI ===
        
        self.register_rule(ConstraintRule(
            id="no_action_after_death",
            name="Ölü Varlık Eylem Yapamaz",
            description="Ölü durumundaki bir varlık herhangi bir eylem yapamaz",
            priority=RulePriority.CRITICAL,
            check_function=self._check_no_action_after_death,
            category="lifecycle"
        ))
        
        self.register_rule(ConstraintRule(
            id="birth_before_action",
            name="Doğum Eyleme Önceliklidir",
            description="Bir varlık doğmadan önce eylem yapamaz",
            priority=RulePriority.CRITICAL,
            check_function=self._check_birth_before_action,
            category="lifecycle"
        ))
        
        # === 2. FİZİKSEL KISITLAR ===
        
        self.register_rule(ConstraintRule(
            id="no_simultaneous_locations",
            name="Aynı Anda İki Yerde Olunamaz",
            description="Bir varlık aynı zamanda birden fazla konumda bulunamaz",
            priority=RulePriority.HIGH,
            check_function=self._check_no_simultaneous_locations,
            category="physical"
        ))
        
        self.register_rule(ConstraintRule(
            id="no_simultaneous_actions",
            name="Aynı Anda İki Eylem Yapılamaz",
            description="Bir varlık aynı zamanda birden fazla eylem yapamaz",
            priority=RulePriority.HIGH,
            check_function=self._check_no_simultaneous_actions,
            category="physical"
        ))
        
        self.register_rule(ConstraintRule(
            id="physical_impossibility",
            name="Fiziksel İmkansızlık",
            description="Belirli durumlar belirli eylemleri imkansız kılar",
            priority=RulePriority.HIGH,
            check_function=self._check_physical_impossibility,
            category="physical"
        ))
        
        # === 3. ZAMANSAL KISITLAR ===
        
        self.register_rule(ConstraintRule(
            id="temporal_ordering",
            name="Zamansal Sıralama",
            description="Olaylar mantıklı zamansal sırada olmalı",
            priority=RulePriority.MEDIUM,
            check_function=self._check_temporal_ordering,
            category="temporal"
        ))
        
        self.register_rule(ConstraintRule(
            id="state_persistence",
            name="Durum Sürekliliği",
            description="Durumlar sebep olmadan değişmemeli",
            priority=RulePriority.MEDIUM,
            check_function=self._check_state_persistence,
            category="temporal"
        ))
        
        # === 4. MANTIKSAL KISITLAR ===
        
        self.register_rule(ConstraintRule(
            id="causal_consistency",
            name="Nedensel Tutarlılık",
            description="Sebep sonuçtan önce gelmelidir",
            priority=RulePriority.MEDIUM,
            check_function=self._check_causal_consistency,
            category="logical"
        ))
        
        # === 5. STATE-ACTION UYUMSUZLUK KURALLARI ===
        
        self.register_rule(ConstraintRule(
            id="state_action_incompatibility",
            name="Durum-Eylem Uyumsuzluğu",
            description="Belirli durumlar belirli eylemleri imkansız kılar (bebek konuşamaz, emekli çalışamaz vb.)",
            priority=RulePriority.CRITICAL,
            check_function=self._check_state_action_incompatibility,
            category="semantic"
        ))
    
    def register_rule(self, rule: ConstraintRule):
        """Yeni kural ekle"""
        self.rules[rule.id] = rule
        logger.debug(f"Kural kaydedildi: {rule.name}")
    
    def get_rule(self, rule_id: str) -> Optional[ConstraintRule]:
        """Kural ID'sine göre kural getir"""
        return self.rules.get(rule_id)
    
    def get_rules_by_category(self, category: str) -> List[ConstraintRule]:
        """Kategoriye göre kuralları getir"""
        return [r for r in self.rules.values() if r.category == category]
    
    def get_rules_by_priority(self, priority: RulePriority) -> List[ConstraintRule]:
        """Önceliğe göre kuralları getir"""
        return [r for r in self.rules.values() if r.priority == priority]
    
    # === KURAL KONTROL FONKSİYONLARI ===
    
    def _check_no_action_after_death(self, graph, context) -> List[Dict]:
        """No actions after death"""
        violations = []
        
        from ..graph.models import EdgeType
        
        for entity in graph.entities.values():
            death_states = []
            for _, target_id, edge_data in graph.graph.out_edges(entity.id, data=True):
                edge = edge_data.get('data')
                if edge and edge.edge_type == EdgeType.HAS_STATE:
                    state = graph.states.get(target_id)
                    if state and 'öl' in state.state_name.lower():
                        death_states.append(state)
            
            if death_states:
                death_time = min(s.timestamp for s in death_states)
                for _, target_id, edge_data in graph.graph.out_edges(entity.id, data=True):
                    edge = edge_data.get('data')
                    if edge and edge.edge_type == EdgeType.PERFORMS:
                        event = graph.events.get(target_id)
                        if event and event.timestamp >= death_time:
                            violations.append({
                                'rule_id': 'no_action_after_death',
                                'severity': 'critical',
                                'entity': entity.name,
                                'event': event.action,
                                'death_time': death_time,
                                'event_time': event.timestamp,
                                'message': f"{entity.name} ölü (t={death_time}) iken {event.action} yapamaz (t={event.timestamp})"
                            })
        
        return violations
    
    def _check_birth_before_action(self, graph, context) -> List[Dict]:
        """Birth must precede actions"""
        violations = []
        
        from ..graph.models import EdgeType
        
        birth_states = {'canlı', 'doğdu', 'doğmuş'}
        birth_actions = {'doğ', 'doğdu', 'doğmak'}
        
        for entity in graph.entities.values():
            birth_time = None
            
            for _, target_id, edge_data in graph.graph.out_edges(entity.id, data=True):
                edge = edge_data.get('data')
                if edge and edge.edge_type == EdgeType.HAS_STATE:
                    state = graph.states.get(target_id)
                    if state and state.state_name.lower() in birth_states:
                        birth_time = state.timestamp if birth_time is None else min(birth_time, state.timestamp)
            
            for _, target_id, edge_data in graph.graph.out_edges(entity.id, data=True):
                edge = edge_data.get('data')
                if edge and edge.edge_type == EdgeType.PERFORMS:
                    event = graph.events.get(target_id)
                    if event and event.action in birth_actions:
                        birth_time = event.timestamp if birth_time is None else min(birth_time, event.timestamp)
            
            if birth_time is None:
                continue
            
            for _, target_id, edge_data in graph.graph.out_edges(entity.id, data=True):
                edge = edge_data.get('data')
                if edge and edge.edge_type == EdgeType.PERFORMS:
                    event = graph.events.get(target_id)
                    if event and event.timestamp < birth_time:
                        violations.append({
                            'rule_id': 'birth_before_action',
                            'severity': 'critical',
                            'entity': entity.name,
                            'event': event.action,
                            'birth_time': birth_time,
                            'event_time': event.timestamp,
                            'message': f"{entity.name} (t={birth_time}) doğmadan önce {event.action} yapamaz (t={event.timestamp})"
                        })
        
        return violations
    
    def _check_no_simultaneous_locations(self, graph, context) -> List[Dict]:
        """No simultaneous locations"""
        violations = []
        
        from ..graph.models import EdgeType
        
        for entity in graph.entities.values():
            locations_by_time = {}
            for _, target_id, edge_data in graph.graph.out_edges(entity.id, data=True):
                edge = edge_data.get('data')
                if edge and edge.edge_type == EdgeType.LOCATED_AT:
                    location = graph.entities.get(target_id)
                    if location:
                        t = edge.timestamp
                        locations_by_time.setdefault(t, set()).add(location.name)
            
            for t, locations in locations_by_time.items():
                if len(locations) > 1:
                    violations.append({
                        'rule_id': 'no_simultaneous_locations',
                        'severity': 'high',
                        'entity': entity.name,
                        'locations': list(locations),
                        'timestamp': t,
                        'message': f"{entity.name} aynı anda iki yerde olamaz: {', '.join(locations)}"
                    })
        
        return violations

    def _check_no_simultaneous_actions(self, graph, context) -> List[Dict]:
        """Aynı anda iki eylem yapılamaz"""
        violations = []
        
        from ..graph.models import EdgeType
        
        for entity in graph.entities.values():
            # Entity'nin tüm eylemlerini al
            entity_events = []
            
            for _, target_id, edge_data in graph.graph.out_edges(entity.id, data=True):
                edge = edge_data.get('data')
                if edge and edge.edge_type == EdgeType.PERFORMS:
                    event = graph.events.get(target_id)
                    if event:
                        entity_events.append(event)
            
            # Aynı zamanda olan eylemler
            for i, event1 in enumerate(entity_events):
                for event2 in entity_events[i+1:]:
                    # Zaman çakışması var mı?
                    if event1.timestamp == event2.timestamp:
                        # İkisi de devam ediyor mu?
                        if event1.is_ongoing() or event2.is_ongoing():
                            violations.append({
                                'rule_id': 'no_simultaneous_actions',
                                'severity': 'high',
                                'entity': entity.name,
                                'event1': event1.action,
                                'event2': event2.action,
                                'timestamp': event1.timestamp,
                                'message': f"{entity.name} aynı anda hem {event1.action} hem {event2.action} yapamaz"
                            })
        
        return violations
    
    def _check_physical_impossibility(self, graph, context) -> List[Dict]:
        """Fiziksel imkansızlıklar"""
        violations = []
        
        from ..graph.relation_detector import CommonsenseKnowledgeBase
        kb = CommonsenseKnowledgeBase()
        
        from ..graph.models import EdgeType
        
        for entity in graph.entities.values():
            # Entity'nin her zaman anındaki durumlarını ve eylemlerini kontrol et
            timeline = []
            
            # Olayları topla
            for _, target_id, edge_data in graph.graph.out_edges(entity.id, data=True):
                edge = edge_data.get('data')
                if edge and edge.edge_type == EdgeType.PERFORMS:
                    event = graph.events.get(target_id)
                    if event:
                        timeline.append(('event', event.timestamp, event))
                elif edge and edge.edge_type == EdgeType.HAS_STATE:
                    state = graph.states.get(target_id)
                    if state:
                        timeline.append(('state', state.timestamp, state))
            
            # Zamana göre sırala
            timeline.sort(key=lambda x: x[1])
            
            # Her olay için önceki durumları kontrol et
            for i, (item_type, t, item) in enumerate(timeline):
                if item_type == 'event':
                    # Bu zaman anındaki durumları bul
                    current_states = [
                        s.state_name for typ, ts, s in timeline[:i]
                        if typ == 'state' and ts <= t and s.is_active_at(t)
                    ]
                    
                    # Bu eylem bu durumlarda mümkün mü?
                    possible, reason = kb.is_action_possible(item.action, current_states)
                    
                    if not possible:
                        violations.append({
                            'rule_id': 'physical_impossibility',
                            'severity': 'high',
                            'entity': entity.name,
                            'event': item.action,
                            'states': current_states,
                            'timestamp': t,
                            'message': reason or f"{entity.name} {current_states} durumunda {item.action} yapamaz"
                        })
        
        return violations
    def _check_temporal_ordering(self, graph, context) -> List[Dict]:
        # Temporal ordering
        violations = []

        from ..graph.models import EdgeType

        # PRECEDES edges
        for source_id, target_id, edge_data in graph.graph.edges(data=True):
            edge = edge_data.get('data')

            if edge and edge.edge_type == EdgeType.PRECEDES:
                source_event = graph.events.get(source_id)
                target_event = graph.events.get(target_id)

                if source_event and target_event:
                    # Source cannot be after target
                    if source_event.timestamp > target_event.timestamp:
                        violations.append({
                            'rule_id': 'temporal_ordering',
                            'severity': 'medium',
                            'event1': source_event.action,
                            'event2': target_event.action,
                            't1': source_event.timestamp,
                            't2': target_event.timestamp,
                            'message': f"{source_event.action} (t={source_event.timestamp}) {target_event.action} (t={target_event.timestamp}) oncecinde olamaz"
                        })

        return violations

    def _check_causal_consistency(self, graph, context) -> List[Dict]:
        # Cause must precede effect
        violations = []

        from ..graph.models import EdgeType

        for source_id, target_id, edge_data in graph.graph.edges(data=True):
            edge = edge_data.get('data')
            if not edge or edge.edge_type != EdgeType.CAUSES:
                continue

            event = graph.events.get(source_id)
            state = graph.states.get(target_id)
            if not event or not state:
                continue

            if state.timestamp < event.timestamp:
                violations.append({
                    'rule_id': 'causal_consistency',
                    'severity': 'medium',
                    'event': event.action,
                    'state': state.state_name,
                    'event_time': event.timestamp,
                    'state_time': state.timestamp,
                    'message': f"Cause must precede effect: {event.action} (t={event.timestamp}) -> {state.state_name} (t={state.timestamp})"
                })

        return violations

    def _check_state_persistence(self, graph, context) -> List[Dict]:
        """State persistence for permanent states"""
        violations = []
        
        from ..graph.models import EdgeType
        
        for entity in graph.entities.values():
            states = []
            for _, target_id, edge_data in graph.graph.out_edges(entity.id, data=True):
                edge = edge_data.get('data')
                if edge and edge.edge_type == EdgeType.HAS_STATE:
                    state = graph.states.get(target_id)
                    if state:
                        states.append(state)
            
            if not states:
                continue
            
            permanent_states = [s for s in states if s.is_permanent]
            for perm_state in permanent_states:
                for state in states:
                    if state.timestamp > perm_state.timestamp and state.state_name != perm_state.state_name:
                        violations.append({
                            'rule_id': 'state_persistence',
                            'severity': 'medium',
                            'entity': entity.name,
                            'state': perm_state.state_name,
                            'conflict_state': state.state_name,
                            'timestamp': state.timestamp,
                            'message': f"{entity.name} kalıcı '{perm_state.state_name}' durumundan sonra '{state.state_name}' olamaz"
                        })
        
        return violations
    
    def _check_state_action_incompatibility(self, graph, context) -> List[Dict]:
        """
        State-Action Uyumsuzluk Kontrolü (Semantic Embedding Tabanlı)
        
        YAKLAŞIM:
        1. Sentence-Transformers kullanarak cümleleri embedding'e dönüştür
        2. Önceden tanımlı state-action uyumsuzluk pattern'leri ile karşılaştır
        3. Cosine similarity > threshold ise uyumsuzluk tespit et
        
        Bu yaklaşım keyword matching'den farklı olarak:
        - "konuştu" ve "sohbet etti" aynı şekilde algılanır
        - "doğdu" ve "dünyaya geldi" aynı state olarak algılanır
        - Yeni kelimeler/ifadeler için yeni kural yazmaya gerek yok
        """
        violations = []
        
        # Orijinal metni al
        original_text = context.get('original_text', '')
        
        if not original_text:
            return violations
        
        try:
            # Semantic checker'ı import et ve kullan
            from .semantic_checker import check_semantic_compatibility
            
            # Semantic kontrol yap
            semantic_violations = check_semantic_compatibility(original_text)
            
            # Sonuçları violation formatına dönüştür
            for sv in semantic_violations:
                violations.append({
                    'rule_id': sv.get('rule_id', 'semantic_state_action_incompatibility'),
                    'severity': sv.get('severity', 'critical'),
                    'state': sv.get('state', 'unknown'),
                    'state_sentence': sv.get('state_sentence', ''),
                    'action_sentence': sv.get('action_sentence', ''),
                    'state_similarity': sv.get('state_similarity', 0),
                    'action_similarity': sv.get('action_similarity', 0),
                    'message': sv.get('message', 'Semantic state-action incompatibility detected')
                })
            
            logger.debug(f"Semantic checker found {len(violations)} violations")
            
        except Exception as e:
            logger.warning(f"Semantic checker error, falling back to keyword: {e}")
            # Fallback: Basit keyword matching
            violations.extend(self._fallback_keyword_check(original_text))
        
        return violations
    
    def _fallback_keyword_check(self, text: str) -> List[Dict]:
        """Fallback keyword-based check when semantic checker fails"""
        violations = []
        
        def normalize(s):
            if not s:
                return ''
            return s.lower().replace('ö', 'o').replace('ü', 'u').replace('ş', 's').replace('ı', 'i').replace('ğ', 'g').replace('ç', 'c')
        
        text_norm = normalize(text)
        
        patterns = [
            {
                'state': ['dogdu', 'dunyaya geldi'],
                'actions': ['konustu', 'yurudu', 'kostu', 'araba', 'sinav'],
                'msg': 'Bebek bu eylemi yapamaz'
            },
            {
                'state': ['emekli'],
                'actions': ['ise gitti', 'mesai', 'vardiya'],
                'msg': 'Emekli çalışamaz'
            }
        ]
        
        for p in patterns:
            has_state = any(s in text_norm for s in p['state'])
            has_action = any(a in text_norm for a in p['actions'])
            if has_state and has_action:
                violations.append({
                    'rule_id': 'fallback_keyword',
                    'severity': 'high',
                    'message': p['msg']
                })
        
        return violations










