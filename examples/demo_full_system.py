"""Tam sistem demo - Morfoloji + Graf + Kısıt"""

import sys
sys.path.append('.')

from src.graph import GraphBuilder
from src.constraints import ConstraintSolver
from src.utils import setup_logging

# Loglama
setup_logging(level="INFO")


def main():
    print("=" * 80)
    print(" MESG - TAM SİSTEM DEMO")
    print(" Morfoloji + Graf + İlişki Tespiti + Kısıt Çözücü")
    print("=" * 80)
    print()
    
    # Sistemleri başlat
    builder = GraphBuilder()
    solver = ConstraintSolver(mode='permissive')
    
    # Test senaryoları
    test_cases = [
        {
            'name': 'Tutarlı Hikaye',
            'text': 'Ali dün sabah koştu. Yoruldu. Akşam dinlendi ve uyudu.',
            'expected': 'İhlal yok'
        },
        {
            'name': '🔴 KRİTİK İHLAL: Ölü → Eylem',
            'text': 'Ali öldü. Ali koştu.',
            'expected': 'CRITICAL: Ölü varlık eylem yapamaz'
        },
        {
            'name': '🟠 FİZİKSEL İHLAL: Yorgun → Koş',
            'text': 'Ali çok koştu. Yoruldu. Hemen tekrar koştu.',
            'expected': 'HIGH: Yorgun varlık ağır eylem yapamaz'
        },
        {
            'name': 'Implicit Nedensellik',
            'text': 'Ali çok koştu. Yoruldu. Uyudu.',
            'expected': 'İhlal yok, nedensellik tespit edilmeli'
        },
        {
            'name': 'Zaman İfadeleri',
            'text': 'Ali 10 yıl önce İstanbul\'a geldi. Bugün hala burada.',
            'expected': 'Zamansal değerler doğru'
        },
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n{'═' * 80}")
        print(f" TEST {i}: {test['name']}")
        print(f"{'═' * 80}")
        print(f"📝 Metin:")
        print(f"   {test['text']}")
        print(f"\n🎯 Beklenen: {test['expected']}")
        print(f"\n{'─' * 80}")
        
        try:
            # 1. Graf oluştur
            print("\n1️⃣  Graf oluşturuluyor...")
            graph = builder.build_from_text(test['text'])
            
            stats = graph.get_node_count()
            print(f"   ✅ Graf oluşturuldu:")
            print(f"      • Varlıklar: {stats['entities']}")
            print(f"      • Olaylar: {stats['events']}")
            print(f"      • Durumlar: {stats['states']}")
            print(f"      • İlişkiler: {stats['edges']}")
            
            # 2. Kısıt kontrolü
            print("\n2️⃣  Kısıtlar kontrol ediliyor...")
            violations = solver.check_graph(graph)
            
            if not violations:
                print("   ✅ Kısıt ihlali yok! Graf tutarlı.")
            else:
                print(f"   ⚠️  {len(violations)} ihlal bulundu!\n")
                
                # İhlalleri göster
                for v in violations:
                    icon = "🔴" if v.severity == 'critical' else "🟠" if v.severity == 'high' else "🟡"
                    print(f"   {icon} [{v.severity.upper()}] {v.rule_name}")
                    print(f"      {v.message}")
            
            # 3. Detaylı rapor
            if violations and i in [2, 3]:  # Sadece ilginç testler için
                print(f"\n3️⃣  Detaylı rapor:")
                report = solver.format_report(violations)
                print(report)
        
        except Exception as e:
            print(f"   ❌ HATA: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n{'═' * 80}")
    print(" ✅ TÜM TESTLER TAMAMLANDI")
    print(f"{'═' * 80}\n")
    
    # Sistem özeti
    print("\n📊 SİSTEM ÖZETİ")
    print("─" * 80)
    print("✅ Morfolojik Analiz: Zeyrek FST + Fallback Pattern")
    print("✅ Zaman İfadeleri: 50+ pattern, contextual mapping")
    print("✅ Özne Tespiti: 4 strateji (heuristic + şahıs eki)")
    print("✅ İlişki Çıkarma: Explicit bağlaç + Commonsense KB")
    print("✅ Graf: NetworkX directed graph")
    print("✅ Kısıt Çözücü: 8 mantıksal kural")
    print()
    print("🔧 GELİŞTİRİLEBİLİR:")
    print("⏳ spaCy Dependency Parsing (kurulursa otomatik)")
    print("⏳ Stanza NLP (alternatif)")
    print("⏳ Semantic similarity (sentence-transformers)")
    print("⏳ LLM fallback (GPT-4)")
    print("─" * 80)


if __name__ == "__main__":
    main()










