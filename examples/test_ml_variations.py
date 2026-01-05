"""ML State Detector - Varyasyon Testi"""

import sys
sys.path.append('.')

from src.graph import GraphBuilder
from src.constraints import ConstraintSolver
from src.utils import setup_logging

setup_logging(level="INFO")


def main():
    print("=" * 80)
    print(" ML STATE DETECTOR - VARYASYON TESTİ")
    print(" Pattern'de olmayan ifadeleri test ediyoruz")
    print("=" * 80)
    print()
    
    builder = GraphBuilder()
    solver = ConstraintSolver(mode='permissive')
    
    # ÖNEMLİ: Bu varyasyonlar pattern'de YOK!
    # ML bunları tespit edebilecek mi?
    test_cases = [
        {
            'name': 'Klasik (Pattern var)',
            'text': 'Ali öldü. Ali koştu.',
            'expected_violation': True
        },
        {
            'name': 'Varyasyon 1: "can verdi"',
            'text': 'Ali can verdi. Ali koştu.',
            'expected_violation': True  # ML tespit etmeli!
        },
        {
            'name': 'Varyasyon 2: "hayatını kaybetti"',
            'text': 'Ali hayatını kaybetti. Ali yürüdü.',
            'expected_violation': True  # ML tespit etmeli!
        },
        {
            'name': 'Varyasyon 3: "vefat etti"',
            'text': 'Ayşe vefat etti. Ayşe konuştu.',
            'expected_violation': True  # ML tespit etmeli!
        },
        {
            'name': 'Yorgunluk Varyasyonu: "bitkin düştü"',
            'text': 'Mehmet bitkin düştü. Hemen koştu.',
            'expected_violation': True  # ML: bitkin = yorgun
        },
        {
            'name': 'Tutarlı: Önce eylem, sonra durum',
            'text': 'Ali koştu. Ali öldü.',  # Sıra doğru
            'expected_violation': False
        },
    ]
    
    successes = 0
    failures = 0
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n{'═' * 80}")
        print(f" TEST {i}: {test['name']}")
        print(f"{'═' * 80}")
        print(f"📝 Metin: {test['text']}")
        print(f"🎯 Beklenen: {'İhlal VAR' if test['expected_violation'] else 'İhlal YOK'}")
        print(f"\n{'─' * 80}")
        
        try:
            # Graf oluştur
            graph = builder.build_from_text(test['text'])
            
            stats = graph.get_node_count()
            print(f"Graf: {stats['entities']} varlık, {stats['events']} olay, {stats['states']} durum")
            
            # Kısıt kontrolü
            violations = solver.check_graph(graph)
            
            has_violation = len(violations) > 0
            expected = test['expected_violation']
            
            # Başarı kontrolü
            if has_violation == expected:
                print(f"\n✅ BAŞARILI! ", end="")
                successes += 1
            else:
                print(f"\n❌ BAŞARISIZ! ", end="")
                failures += 1
            
            if has_violation:
                print(f"İhlal bulundu ({len(violations)} tane):")
                for v in violations[:2]:  # İlk 2
                    print(f"   • {v.message}")
            else:
                print("İhlal bulunamadı.")
        
        except Exception as e:
            print(f"\n❌ HATA: {e}")
            failures += 1
    
    # Özet
    print(f"\n\n{'═' * 80}")
    print(f" SONUÇ")
    print(f"{'═' * 80}")
    print(f"✅ Başarılı: {successes}/{len(test_cases)} ({successes/len(test_cases)*100:.0f}%)")
    print(f"❌ Başarısız: {failures}/{len(test_cases)}")
    print()
    
    if successes == len(test_cases):
        print("🎉 TÜM TESTLER GEÇTI!")
        print("ML State Detector pattern olmadan da çalışıyor!")
    elif successes >= len(test_cases) * 0.7:
        print("✅ Sistem iyi çalışıyor ama iyileştirilebilir")
    else:
        print("⚠️  Sistem iyileştirme gerektirir")
    
    print(f"{'═' * 80}\n")


if __name__ == "__main__":
    main()










