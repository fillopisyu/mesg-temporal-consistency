"""
Coreference Integration - Detailed Debug Test
Daha detaylı output ile test
"""

import sys
from pathlib import Path

# Proje kökünü path'e ekle
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.graph.graph_builder import GraphBuilder
from src.graph.coreference_resolver import CoreferenceResolver
from loguru import logger

def test_simple_case():
    """Basit test case - detaylı debug"""
    
    print("\n" + "="*70)
    print("DETAYLI COREFERENCE TEST")
    print("="*70 + "\n")
    
    # Test 1: Basit null subject
    text = "Ali eve geldi. Yorgundu. Uyudu."
    print(f"Test Metni: \"{text}\"")
    print("-"*70)
    
    # 1. Sadece CoreferenceResolver test et
    print("\n1️⃣ COREFERENCE RESOLVER (standalone):")
    resolver = CoreferenceResolver()
    resolved_entities = resolver.resolve_text(text)
    
    for i, entity in enumerate(resolved_entities):
        print(f"  Cümle {i+1}:")
        print(f"    Original: '{entity.original_text}'")
        print(f"    Resolved: '{entity.resolved_name}'")
        print(f"    Type: {entity.resolution_type}")
        print(f"    Confidence: {entity.confidence:.2f}")
    
    # 2. GraphBuilder ile test et
    print("\n2️⃣ GRAPHBUILDER (coreference entegre):")
    builder = GraphBuilder()
    graph = builder.build_from_text(text)
    
    print(f"\n  Graf İstatistikleri:")
    print(f"    Entities: {len(graph.entities)}")
    print(f"    Events: {len(graph.events)}")
    print(f"   States: {len(graph.states)}")
    
    print(f"\n  Bulunan Entity'ler:")
    for entity_id, entity in graph.entities.items():
        print(f"    - {entity.name} (ID: {entity_id[:8]}...)")
    
    print(f"\n  Bulunan Events:")
    for event_id, event in graph.events.items():
        # Event'in entity'sini bul
        entity_edges = [
            (src, graph.entities[src].name) 
            for src, tgt in graph.graph.in_edges(event_id)
            if src in graph.entities
        ]
        entity_name = entity_edges[0][1] if entity_edges else "?"
        print(f"    - {entity_name} → {event.action} @t={event.timestamp}")
    
    # 3. Beklenen vs Gerçek
    print("\n3️⃣ SONUÇ:")
    expected_entity_count = 1  # Sadece "Ali"
    actual_entity_count = len(graph.entities)
    
    if actual_entity_count == expected_entity_count:
        print(f"  ✅ BAŞARILI: {actual_entity_count} entity (beklenen: {expected_entity_count})")
    else:
        print(f"  ❌ BAŞARISIZ: {actual_entity_count} entity (beklenen: {expected_entity_count})")
        print(f"  Fazladan entity'ler: {list(graph.entities.keys())}")
    
    print("\n" + "="*70)

if __name__ == "__main__":
    # Logger ayarları - daha fazla detay
    logger.remove()
    logger.add(sys.stderr, level="DEBUG", format="{message}")
    
    test_simple_case()
