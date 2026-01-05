"""Graf modülü testleri"""

import pytest
from src.graph import GraphBuilder, MESGraph, TemporalQuery
from src.graph.models import EntityNode, EventNode, StateNode, EdgeType


class TestGraphBuilder:
    """GraphBuilder test suite"""
    
    @pytest.fixture
    def builder(self):
        return GraphBuilder()
    
    def test_simple_sentence(self, builder):
        """Basit cümle graf oluşturma"""
        text = "Ali koştu."
        graph = builder.build_from_text(text)
        
        # En az 1 entity, 1 event olmalı
        assert len(graph.entities) >= 1
        assert len(graph.events) >= 1
        
        # Ali entity'si bulunmalı
        ali = graph.find_entity("Ali")
        assert ali is not None
        assert ali.name == "Ali"
    
    def test_temporal_expressions(self, builder):
        """Zaman ifadeleri testi"""
        text = "Ali 10 yıl önce koştu."
        graph = builder.build_from_text(text)
        
        # Event'in temporal value'su ayarlanmış olmalı
        events = list(graph.events.values())
        assert len(events) > 0
        
        event = events[0]
        # "10 yıl önce" → çok uzak geçmiş
        assert event.timestamp < -2
    
    def test_state_detection(self, builder):
        """Durum tespiti testi"""
        text = "Ali yoruldu."
        graph = builder.build_from_text(text)
        
        # State node oluşturulmalı
        assert len(graph.states) >= 1
        
        # "yorgun" state'i olmalı
        states = list(graph.states.values())
        assert any('yorgun' in s.state_name for s in states)
    
    def test_multiple_sentences(self, builder):
        """Çoklu cümle testi"""
        text = "Ali koştu. Sonra uyudu."
        graph = builder.build_from_text(text)
        
        # 2 event olmalı
        assert len(graph.events) >= 2
        
        # PRECEDES edge olmalı
        edges = [
            edge_data['data']
            for _, _, edge_data in graph.graph.edges(data=True)
        ]
        precedes_edges = [e for e in edges if e.edge_type == EdgeType.PRECEDES]
        assert len(precedes_edges) > 0


class TestTemporalQuery:
    """TemporalQuery test suite"""
    
    @pytest.fixture
    def graph(self):
        builder = GraphBuilder()
        return builder.build_from_text("Ali koştu ve yoruldu.")
    
    def test_get_events_for_entity(self, graph):
        """Entity'nin olaylarını getirme"""
        query = TemporalQuery(graph)
        events = query.get_events_for_entity("Ali")
        
        assert len(events) > 0
        assert all(e.action in ['koş', 'yorul'] for e in events)
    
    def test_timeline_narrative(self, graph):
        """Zamansal anlatı üretimi"""
        query = TemporalQuery(graph)
        narrative = query.get_timeline_narrative()
        
        assert isinstance(narrative, str)
        assert len(narrative) > 0
        assert "Ali" in narrative
    
    def test_state_tracking(self, graph):
        """Durum takibi"""
        query = TemporalQuery(graph)
        
        # Event timestamp'lerini al
        events = list(graph.events.values())
        if events:
            t = events[0].timestamp
            states = query.get_entity_state_at_time("Ali", t)
            
            # Bu basit testte state olabilir veya olmayabilir
            assert isinstance(states, list)


class TestMESGraph:
    """MESGraph test suite"""
    
    def test_add_entity(self):
        """Entity ekleme"""
        graph = MESGraph()
        
        entity = EntityNode(name="Ali")
        entity_id = graph.add_entity(entity)
        
        assert entity_id in graph.entities
        assert graph.find_entity("Ali") == entity
    
    def test_entity_aliases(self):
        """Entity alias sistemi"""
        graph = MESGraph()
        
        entity = EntityNode(name="Ali", aliases=["Ali", "o", "kardeşi"])
        graph.add_entity(entity)
        
        # Tüm alias'lar çalışmalı
        assert graph.find_entity("Ali") == entity
        assert graph.find_entity("o") == entity
        assert graph.find_entity("kardeşi") == entity
    
    def test_export_dict(self):
        """Graf export testi"""
        graph = MESGraph()
        
        entity = EntityNode(name="Ali")
        graph.add_entity(entity)
        
        exported = graph.export_dict()
        
        assert 'entities' in exported
        assert 'events' in exported
        assert 'states' in exported
        assert 'edges' in exported
        
        assert len(exported['entities']) == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])










