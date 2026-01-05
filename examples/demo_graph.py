"""Graf modülü demo"""

import sys
sys.path.append('.')

from src.graph import GraphBuilder, TemporalQuery
from src.utils import setup_logging

# Loglama başlat
setup_logging(level="INFO")


def main():
    print("=" * 80)
    print(" MESG - OLAY-DURUM GRAFİĞİ DEMO")
    print("=" * 80)
    print()
    
    # Graf builder oluştur
    builder = GraphBuilder()
    
    # Test metinleri
    test_texts = [
        {
            'title': 'Basit Hikaye',
            'text': 'Ali dün sabah koştu. Çok yoruldu. Akşam uyudu.'
        },
        {
            'title': 'Zamansal İfadeler',
            'text': 'Ali 10 yıl önce İstanbul\'a geldi. Bugün hala burada yaşıyor.'
        },
        {
            'title': 'Durum Takibi',
            'text': 'Ayşe sabah mutlu oldu. Öğleden sonra üzüldü. Akşam tekrar mutlu oldu.'
        },
        {
            'title': 'Nedensellik',
            'text': 'Mehmet çok koştu. Yoruldu. Bu yüzden dinlendi.'
        }
    ]
    
    for i, test in enumerate(test_texts, 1):
        print(f"\n{'─' * 80}")
        print(f"📝 Test {i}: {test['title']}")
        print(f"{'─' * 80}")
        print(f"Metin: {test['text']}")
        print()
        
        # Graf oluştur
        graph = builder.build_from_text(test['text'])
        
        # İstatistikler
        stats = graph.get_node_count()
        print(f"📊 Graf İstatistikleri:")
        print(f"   • Varlıklar (Entity): {stats['entities']}")
        print(f"   • Olaylar (Event): {stats['events']}")
        print(f"   • Durumlar (State): {stats['states']}")
        print(f"   • İlişkiler (Edge): {stats['edges']}")
        print()
        
        # Zamansal anlatı
        query = TemporalQuery(graph)
        narrative = query.get_timeline_narrative()
        print(f"📖 Zamansal Anlatı:")
        print(narrative)
        print()
        
        # Varlık bazlı sorgular
        if stats['entities'] > 0:
            entity_name = list(graph.entities.values())[0].name
            print(f"🔍 '{entity_name}' Analizi:")
            
            # Olayları getir
            events = query.get_events_for_entity(entity_name)
            if events:
                print(f"   Olaylar:")
                for event in events:
                    print(f"     • t={event.timestamp:+.0f}: {event.action} "
                          f"({event.tense}, {'tamamlandı' if event.completed else 'devam ediyor'})")
            
            # Durumları getir (her zaman dilimi için)
            time_points = sorted(set(e.timestamp for e in events))
            if time_points:
                print(f"   Durumlar:")
                for t in time_points:
                    states = query.get_entity_state_at_time(entity_name, t)
                    if states:
                        state_names = [s.state_name for s in states]
                        print(f"     • t={t:+.0f}: {', '.join(state_names)}")
        
        # Çelişki kontrolü
        conflicts = query.check_conflicts()
        if conflicts:
            print(f"\n⚠️  ÇELIŞKILER BULUNDU:")
            for conflict in conflicts:
                print(f"   • {conflict['message']}")
        else:
            print(f"\n✅ Çelişki bulunamadı")
        
        print()
    
    print("=" * 80)
    print(" ✅ DEMO TAMAMLANDI")
    print("=" * 80)
    print()
    
    # Detaylı graf görselleştirme
    print("\n📊 Graf Yapısı (JSON):")
    print("-" * 80)
    
    # Son test'in graf'ını göster
    import json
    graph_dict = graph.export_dict()
    print(json.dumps(graph_dict, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()










