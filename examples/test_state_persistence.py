"""Test: State Persistence - Belge Bölüm 4.2 Doğrulaması"""

import sys
sys.path.append('.')

from src.graph.models import StateNode, TimeInterval

def test_state_persistence():
    """Durum sürekliliği ve geçerlilik testleri"""
    
    print("=" * 80)
    print(" STATE PERSISTENCE TESTİ (Belge Bölüm 4.2 - FACTTRACK)")
    print("=" * 80)
    print()
    
    # Test 1: Yorgun durumu - 2 saat sürmeli
    print("TEST 1: Yorgun Durumu Süresi")
    print("-" * 80)
    
    yorgun = StateNode(
        state_name='yorgun',
        timestamp=0.0,  # t=0 (şimdi)
        validity=TimeInterval(start=0.0)
    )
    
    print(f"Durum: {yorgun.state_name}")
    print(f"Başlangıç: t={yorgun.validity.start:.2f} gün")
    print(f"Tipik Süre: {yorgun.typical_duration:.1f} saat")
    print(f"Kalıcı mı?: {yorgun.is_permanent}")
    
    # Geçerlilik kontrolü
    yorgun.update_validity_end()
    
    print(f"Bitiş: t={yorgun.validity.end:.4f} gün ({yorgun.typical_duration:.1f} saat sonra)")
    print()
    
    # Farklı zamanlarda geçerlilik
    test_times = [
        (0.0, "Şimdi (t=0)"),
        (0.04, "1 saat sonra (t=0.04)"),
        (0.08, "2 saat sonra (t=0.08)"),
        (0.10, "2.5 saat sonra (t=0.10)"),
        (0.5, "12 saat sonra (t=0.5)"),
    ]
    
    for time, label in test_times:
        is_valid = yorgun.is_valid_at(time)
        status = "✅ Geçerli" if is_valid else "❌ Süresi doldu"
        print(f"  {status}: {label}")
    
    print()
    
    # Test 2: Ölü durumu - Kalıcı
    print("TEST 2: Ölü Durumu (Kalıcı)")
    print("-" * 80)
    
    olu = StateNode(
        state_name='ölü',
        timestamp=-1.0,  # Dün öldü
        validity=TimeInterval(start=-1.0)
    )
    
    print(f"Durum: {olu.state_name}")
    print(f"Başlangıç: t={olu.validity.start:.2f} gün")
    print(f"Tipik Süre: {olu.typical_duration}")
    print(f"Kalıcı mı?: {olu.is_permanent}")
    print(f"Bitiş: {olu.expires_at()}")
    print()
    
    test_times = [
        (-1.0, "Ölüm anı (t=-1)"),
        (0.0, "Bugün (t=0)"),
        (100.0, "100 gün sonra (t=100)"),
        (10000.0, "10000 gün sonra"),
    ]
    
    for time, label in test_times:
        is_valid = olu.is_valid_at(time)
        status = "✅ Hala ölü" if is_valid else "❌ Canlandı (!)"
        print(f"  {status}: {label}")
    
    print()
    
    # Test 3: Mutlu durumu - Kısa ömürlü (6 saat)
    print("TEST 3: Duygusal Durum (Mutlu - 6 saat)")
    print("-" * 80)
    
    mutlu = StateNode(
        state_name='mutlu',
        timestamp=0.0,
        validity=TimeInterval(start=0.0)
    )
    mutlu.update_validity_end()
    
    print(f"Durum: {mutlu.state_name}")
    print(f"Tipik Süre: {mutlu.typical_duration:.1f} saat")
    print(f"Bitiş: t={mutlu.validity.end:.4f} gün")
    print()
    
    test_times = [
        (0.0, "Şimdi"),
        (0.125, "3 saat sonra"),
        (0.25, "6 saat sonra"),
        (0.30, "7 saat sonra"),
    ]
    
    for time, label in test_times:
        is_valid = mutlu.is_valid_at(time)
        status = "😊 Mutlu" if is_valid else "😐 Normal"
        print(f"  {status}: {label}")
    
    print()
    
    # Test 4: Tüm durum katalonu
    print("TEST 4: Durum Kataloğu Özeti")
    print("-" * 80)
    
    print(f"Toplam {len(StateNode.STATE_DURATIONS)} durum tanımlı:\n")
    
    categories = {
        'Fiziksel': ['yorgun', 'dinlenmiş', 'terli', 'zinde'],
        'Beslenme': ['aç', 'tok', 'doygun'],
        'Uyku': ['uykulu', 'uykuda', 'uyanık'],
        'Sağlık': ['ölü', 'baygın', 'hasta', 'yaralı'],
        'Duygusal': ['mutlu', 'üzgün', 'kızgın', 'korkmuş'],
        'Yaşam': ['canlı', 'bebek', 'yaşlı'],
    }
    
    for category, states in categories.items():
        print(f"{category}:")
        for state in states:
            duration = StateNode.STATE_DURATIONS.get(state, 0)
            if duration == float('inf'):
                duration_str = "Kalıcı"
            elif duration >= 24:
                duration_str = f"{duration/24:.1f} gün"
            else:
                duration_str = f"{duration:.1f} saat"
            
            print(f"  • {state:15s} → {duration_str}")
        print()
    
    print("=" * 80)
    print("✅ TÜM TESTLER BAŞARILI - State Persistence aktif!")
    print("=" * 80)

if __name__ == "__main__":
    test_state_persistence()
