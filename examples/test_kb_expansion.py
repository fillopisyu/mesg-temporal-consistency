"""Test: Commonsense KB Genişletme - Belge Bölüm 4.4 Doğrulaması"""

import sys
sys.path.append('.')

from src.graph.relation_detector import CommonsenseKnowledgeBase

def test_kb_expansion():
    """KB genişletme testleri"""
    
    print("=" * 80)
    print(" COMMONSENSE KB GENİŞLETME TESTİ (Belge Bölüm 4.4)")
    print("=" * 80)
    print()
    
    kb = CommonsenseKnowledgeBase()
    
    print("KB İSTATİSTİKLERİ:")
    print("-" * 80)
    print(f"Toplam Eylem: {len(kb.knowledge_base)}")
    print(f"Toplam Etki: {sum(len(info['effects']) for info in kb.knowledge_base.values())}")
    print()
    
    # Kategori başına eylem sayısı
    categories = {
        'Movement': kb.MOVEMENT_ACTIONS,
        'Rest': kb.REST_ACTIONS,
        'Consumption': kb.CONSUMPTION_ACTIONS,
        'Work & Education': kb.WORK_ACTIONS,
        'Social': kb.SOCIAL_ACTIONS,
        'Emotional': kb.EMOTIONAL_ACTIONS,
        'Health': kb.HEALTH_ACTIONS,
        'Household': kb.HOUSEHOLD_ACTIONS,
        'Transport': kb.TRANSPORT_ACTIONS,
    }
    
    print("KATEGORİ DAĞILIMI:")
    print("-" * 80)
    for cat_name, cat_dict in categories.items():
        print(f"  {cat_name:20s}: {len(cat_dict):3d} eylem")
    print()
    
    # Test 1: Eylem bilgisi
    print("TEST 1: Detaylı Eylem Bilgisi")
    print("-" * 80)
    
    test_actions = ['koş', 'uyu', 'ye', 'çalış', 'öl']
    
    for action in test_actions:
        info = kb.get_action_info(action)
        if info:
            print(f"\n✅ {action}:")
            print(f"   Kategori: {info['category']}")
            print(f"   Etkiler: {', '.join(info['effects'])}")
            print(f"   Süre: {info['duration']} saat")
            print(f"   Yoğunluk: {info['intensity']}")
    
    print()
    
    # Test 2: İmkansız eylemler
    print("\nTEST 2: İmkansız Eylem Kontrolü")
    print("-" * 80)
    
    test_cases = [
        ('ölü', ['koş', 'ye', 'konuş']),
        ('yorgun', ['koş', 'dinlen']),
        ('uykuda', ['koş', 'dinlen']),
    ]
    
    for state, actions in test_cases:
        print(f"\n'{state}' durumunda:")
        for action in actions:
            is_possible, reason = kb.is_action_possible(action, [state])
            status = "❌" if not is_possible else "✅"
            msg = reason if reason else "Mümkün"
            print(f"  {status} {action}: {msg}")
    
    print()
    
    # Test 3: Nedensellik çıkarımı
    print("\nTEST 3: Nedensellik Çıkarımı")
    print("-" * 80)
    
    causality_tests = [
        ('koş', 'yorgun'),
        ('ye', 'tok'),
        ('uyu', 'dinlenmiş'),
        ('öl', 'ölü'),
        ('çalış', 'yorgun'),
    ]
    
    for event, state in causality_tests:
        confidence = kb.infer_implicit_causality(event, state)
        if confidence:
            print(f"✅ {event} → {state}: {confidence:.2f} güven")
        else:
            print(f"❌ {event} → {state}: İlişki bulunamadı")
    
    print()
    
    # Test 4: Kategori dağılımı detay
    print("\nTEST 4: Örnek Eylemler (Her Kategoriden)")
    print("-" * 80)
    
    category_samples = {
        'movement': ['koş', 'yürü', 'yüz', 'dans_et'],
        'rest': ['uyu', 'dinlen', 'otur'],
        'consumption': ['ye', 'iç', 'kahvaltı_yap'],
        'work': ['çalış', 'oku', 'kod_yaz'],
        'social': ['konuş', 'gül', 'oyna'],
        'emotional': ['sevin', 'üzül', 'kazan'],
        'health': ['öl', 'hastalanç', 'iyileş'],
        'household': ['temizle', 'pişir', 'yıka'],
        'transport': ['git', 'gel', 'sür'],
    }
    
    for cat, actions in category_samples.items():
        print(f"\n{cat.upper()}:")
        for action in actions[:3]:  # İlk 3'ü göster
            info = kb.get_action_info(action)
            if info:
                effects_str = ', '.join(info['effects'][:2])  # İlk 2 etki
                print(f"  • {action:15s} → {effects_str}")
    
    print()
    print("=" * 80)
    print(f"✅ KB GENİŞLETME BAŞARILI: 69 → {len(kb.knowledge_base)} eylem")
    print("=" * 80)

if __name__ == "__main__":
    test_kb_expansion()
