"""Graf sorgulama - Zamansal ve yapısal sorgular"""

from typing import List, Optional, Dict, Set
from loguru import logger

from .models import EntityNode, EventNode, StateNode, EdgeType, Node
from .graph_builder import MESGraph


class TemporalQuery:
    """
    Graf üzerinde zamansal sorgular
    
    Örnekler:
    - "t=-1 zamanında Ali'nin durumu ne?"
    - "Ali ne zaman koştu?"
    - "Koşmadan önce ne oldu?"
    """
    
    def __init__(self, graph: MESGraph):
        self.graph = graph
    
    def get_entity_state_at_time(
        self,
        entity_name: str,
        timestamp: float
    ) -> List[StateNode]:
        """
        Belirli zamanda entity'nin durumlarını getir
        
        Args:
            entity_name: Entity adı (örn: "Ali")
            timestamp: Zaman değeri
            
        Returns:
            StateNode listesi
        """
        entity = self.graph.find_entity(entity_name)
        if not entity:
            logger.warning(f"Entity bulunamadı: {entity_name}")
            return []
        
        return self.graph.get_entity_state_at(entity.id, timestamp)
    
    def get_events_for_entity(
        self,
        entity_name: str,
        time_range: Optional[tuple] = None
    ) -> List[EventNode]:
        """
        Entity'nin yaptığı olayları getir
        
        Args:
            entity_name: Entity adı
            time_range: (start, end) zamansal aralık (opsiyonel)
            
        Returns:
            EventNode listesi
        """
        entity = self.graph.find_entity(entity_name)
        if not entity:
            return []
        
        events = []
        
        # Entity'den çıkan PERFORMS edge'lerini bul
        for _, target_id, edge_data in self.graph.graph.out_edges(entity.id, data=True):
            edge = edge_data.get('data')
            if edge and edge.edge_type == EdgeType.PERFORMS:
                event = self.graph.events.get(target_id)
                if event:
                    # Zaman aralığı kontrolü
                    if time_range:
                        start, end = time_range
                        if start <= event.timestamp <= end:
                            events.append(event)
                    else:
                        events.append(event)
        
        # Zamana göre sırala
        events.sort(key=lambda e: e.timestamp)
        return events
    
    def find_causal_chain(
        self,
        start_event_action: str
    ) -> List[Dict]:
        """
        Nedensellik zinciri bul
        
        Örnek: "koş" → [yorgun] → [uyu]
        
        Args:
            start_event_action: Başlangıç eylem (fiil kökü)
            
        Returns:
            [{type: 'event/state', node: ..., relation: ...}, ...]
        """
        # Başlangıç event'ini bul
        start_event = None
        for event in self.graph.events.values():
            if event.action == start_event_action:
                start_event = event
                break
        
        if not start_event:
            return []
        
        chain = [{'type': 'event', 'node': start_event, 'relation': 'start'}]
        
        # CAUSES edge'lerini takip et
        current_id = start_event.id
        visited = {current_id}
        
        while True:
            found = False
            
            for _, target_id, edge_data in self.graph.graph.out_edges(current_id, data=True):
                edge = edge_data.get('data')
                
                if edge and edge.edge_type == EdgeType.CAUSES and target_id not in visited:
                    # State'e ulaştık
                    state = self.graph.states.get(target_id)
                    if state:
                        chain.append({
                            'type': 'state',
                            'node': state,
                            'relation': 'causes'
                        })
                        current_id = target_id
                        visited.add(current_id)
                        found = True
                        break
                
                elif edge and edge.edge_type == EdgeType.PRECEDES and target_id not in visited:
                    # Sonraki event'e
                    event = self.graph.events.get(target_id)
                    if event:
                        chain.append({
                            'type': 'event',
                            'node': event,
                            'relation': 'precedes'
                        })
                        current_id = target_id
                        visited.add(current_id)
                        found = True
                        break
            
            if not found:
                break
        
        return chain
    
    def get_timeline_narrative(self) -> str:
        """
        Graf'ın zamansal anlatımını üret
        
        Returns:
            Metin formatında timeline
        """
        timeline = self.graph.get_timeline()
        
        narrative_lines = []
        narrative_lines.append("=== ZAMANSAL ANLATİ ===\n")
        
        for timestamp, node in timeline:
            if isinstance(node, EntityNode):
                narrative_lines.append(f"[t={timestamp:+.1f}] 👤 {node.name} sahnede")
            
            elif isinstance(node, EventNode):
                # Entity'yi bul
                entity_name = "?"
                for source_id, target_id, edge_data in self.graph.graph.in_edges(node.id, data=True):
                    edge = edge_data.get('data')
                    if edge and edge.edge_type == EdgeType.PERFORMS:
                        entity = self.graph.entities.get(source_id)
                        if entity:
                            entity_name = entity.name
                            break
                
                duration_str = f" ({node.duration:.1f}h)" if node.duration else ""
                status = "✓" if node.completed else "⟳"
                narrative_lines.append(
                    f"[t={timestamp:+.1f}] {status} {entity_name} {node.action} yaptı{duration_str}"
                )
            
            elif isinstance(node, StateNode):
                # Entity'yi bul
                entity_name = "?"
                for source_id, target_id, edge_data in self.graph.graph.in_edges(node.id, data=True):
                    edge = edge_data.get('data')
                    if edge and edge.edge_type == EdgeType.HAS_STATE:
                        entity = self.graph.entities.get(source_id)
                        if entity:
                            entity_name = entity.name
                            break
                
                status = "●" if node.validity.is_active else "○"
                narrative_lines.append(
                    f"[t={timestamp:+.1f}] {status} {entity_name} {node.state_name}"
                )
        
        return "\n".join(narrative_lines)
    
    def check_conflicts(self) -> List[Dict]:
        """
        Graf'ta çelişkiler var mı kontrol et
        
        Returns:
            Çelişki listesi
        """
        conflicts = []
        
        # Aynı entity'nin aynı anda iki farklı durumda olması
        for entity in self.graph.entities.values():
            states_by_time = {}
            
            for _, target_id, edge_data in self.graph.graph.out_edges(entity.id, data=True):
                edge = edge_data.get('data')
                if edge and edge.edge_type == EdgeType.HAS_STATE:
                    state = self.graph.states.get(target_id)
                    if state:
                        t = state.timestamp
                        if t not in states_by_time:
                            states_by_time[t] = []
                        states_by_time[t].append(state)
            
            # Çakışma kontrolü
            for t, states in states_by_time.items():
                if len(states) > 1:
                    # Çelişen durumlar mı?
                    state_names = [s.state_name for s in states]
                    conflicts.append({
                        'type': 'state_conflict',
                        'entity': entity.name,
                        'timestamp': t,
                        'states': state_names,
                        'message': f"{entity.name} aynı anda hem {state_names[0]} hem {state_names[1]} olamaz"
                    })
        
        return conflicts










