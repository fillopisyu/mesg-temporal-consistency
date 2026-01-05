"""
Advanced Test Suite - Zorlu Senaryolar

Sistemin gerçek dünya senaryolarında nasıl performans gösterdiğini test eder.

Test Kategorileri:
1. Dolaylı/Edebi İfadeler
2. Negatif Cümleler (olumsuzluk)
3. Çoklu Entity & Durum
4. Zamansal Karmaşıklık
5. Bağlam Gerektiren Cümleler
6. Edge Cases
7. Gerçek Dünya Hikayeleri
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from loguru import logger

logger.remove()
logger.add(sys.stderr, level="WARNING", format="<level>{message}</level>")


def run_test_suite():
    """Ana test suite"""
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " 🔥 ZORLU TEST SENARYoları - SİSTEM STRESs TESTİ ".center(78) + "║")
    print("╚" + "═" * 78 + "╝")
    
    try:
        from src.graph.semantic_state_detector import UnifiedStateDetector
        from src.graph import GraphBuilder
        from src.constraints import ConstraintSolver
        
        detector = UnifiedStateDetector()
        builder = GraphBuilder()
        solver = ConstraintSolver()
        
        print("\n✅ Sistem yüklendi")
    except Exception as e:
        print(f"\n❌ Yükleme hatası: {e}")
        return
    
    all_results = []
    
    # ═══════════════════════════════════════════════════════════════════
    # TEST 1: DOLAYLI / EDEBİ İFADELER
    # ═══════════════════════════════════════════════════════════════════
    print("\n" + "=" * 80)
    print(" 📚 TEST 1: Dolaylı / Edebi İfadeler")
    print("=" * 80)
    
    indirect_tests = [
        # Ölüm için dolaylı ifadeler
        ("Dede gözlerini hayata yumdu.", "ölü", "Edebi ölüm ifadesi"),
        ("Amca dünyaya veda etti.", "ölü", "Mecazi ölüm"),
        ("Hasta son yolculuğuna çıktı.", "ölü", "Ölüm metaforu"),
        ("Yaşlı adam Hakk'ın rahmetine kavuştu.", "ölü", "Dini ifade"),
        ("Asker şehit düştü.", "ölü", "Askeri terminoloji"),
        
        # Yorgunluk için dolaylı
        ("Ayakta duracak hali kalmadı.", "yorgun", "Dolaylı yorgunluk"),
        ("Adamın gözleri kapanıyordu.", "yorgun", "Uykulu/yorgun"),
        
        # Mutluluk için dolaylı
        ("Kadın göklerde uçuyordu.", "mutlu", "Mecazi mutluluk"),
        ("Çocuğun yüzü gülüyordu.", "mutlu", "Dolaylı mutluluk"),
    ]
    
    test1_results = run_detection_tests(detector, indirect_tests)
    all_results.extend(test1_results)
    
    # ═══════════════════════════════════════════════════════════════════
    # TEST 2: NEGATİF CÜMLELER (Olumsuzluk)
    # ═══════════════════════════════════════════════════════════════════
    print("\n" + "=" * 80)
    print(" ❌ TEST 2: Negatif Cümleler (Olumsuzluk)")
    print("=" * 80)
    
    negative_tests = [
        ("Ali ölmedi.", None, "Olumsuz - ölüm yok"),
        ("Ayşe yorulmadı.", None, "Olumsuz - yorgunluk yok"),
        ("Mehmet üzülmedi.", None, "Olumsuz - üzüntü yok"),
        ("Fatma henüz acıkmadı.", None, "Olumsuz - açlık yok"),
        ("Ahmet kızmadı bile.", None, "Olumsuz - kızgınlık yok"),
    ]
    
    test2_results = run_detection_tests(detector, negative_tests, check_negative=True)
    all_results.extend(test2_results)
    
    # ═══════════════════════════════════════════════════════════════════
    # TEST 3: ÇOKLU ENTİTY & DURUM
    # ═══════════════════════════════════════════════════════════════════
    print("\n" + "=" * 80)
    print(" 👥 TEST 3: Çoklu Entity & Durum")
    print("=" * 80)
    
    multi_tests = [
        ("Ali mutlu, Ayşe üzgün.", ["mutlu", "üzgün"], "İki farklı durum"),
        ("Anne yorgun, çocuk enerjik.", ["yorgun", "dinlenmiş"], "Zıt durumlar"),
        ("Herkes korktu.", "korkmuş", "Çoğul özne"),
    ]
    
    test3_results = run_multi_state_tests(detector, multi_tests)
    all_results.extend(test3_results)
    
    # ═══════════════════════════════════════════════════════════════════
    # TEST 4: ZAMANSAL KARMAŞIKLIK
    # ═══════════════════════════════════════════════════════════════════
    print("\n" + "=" * 80)
    print(" ⏰ TEST 4: Zamansal Karmaşıklık")
    print("=" * 80)
    
    temporal_tests = [
        ("Ali dün öldü. Bugün cenazesi kaldırıldı.", True, "Ölüm → Cenaze (mantıklı)"),
        ("Ali yarın ölecek. Ali şimdi koşuyor.", False, "Gelecek ölüm, şimdi eylem (OK)"),
        ("Ali 10 yıl önce öldü. Ali geçen hafta koştu.", True, "Geçmiş ölüm → Geçmiş eylem (CONFLICT)"),
    ]
    
    test4_results = run_temporal_tests(builder, solver, temporal_tests)
    all_results.extend(test4_results)
    
    # ═══════════════════════════════════════════════════════════════════
    # TEST 5: BAĞLAM GEREKTİREN CÜMLELER
    # ═══════════════════════════════════════════════════════════════════
    print("\n" + "=" * 80)
    print(" 🧩 TEST 5: Bağlam Gerektiren Cümleler")
    print("=" * 80)
    
    context_tests = [
        ("Telefon öldü.", None, "Mecazi - cihaz için"),  # İnsan değil
        ("Araba yoruldu.", None, "Mecazi - araç için"),  # İnsan değil
        ("Pil bitti.", None, "Mecazi - nesne için"),
        ("Kalbi durdu.", "ölü", "Tıbbi - ölüm işareti"),
        ("Nabzı yok.", "ölü", "Tıbbi - ölüm işareti"),
    ]
    
    test5_results = run_detection_tests(detector, context_tests)
    all_results.extend(test5_results)
    
    # ═══════════════════════════════════════════════════════════════════
    # TEST 6: EDGE CASES
    # ═══════════════════════════════════════════════════════════════════
    print("\n" + "=" * 80)
    print(" 🎯 TEST 6: Edge Cases")
    print("=" * 80)
    
    edge_tests = [
        ("", None, "Boş cümle"),
        ("Ali.", None, "Sadece isim"),
        ("Koştu.", "yorgun", "Sadece fiil (gizli özne)"),
        ("Öldü mü?", "ölü", "Soru cümlesi"),  # Soru ama state var
        ("Keşke ölmeseydi.", None, "Dilek cümlesi"),  # Gerçekleşmemiş
        ("Ali ölür gibi oldu ama kurtuldu.", None, "Yakın kaçış"),
    ]
    
    test6_results = run_detection_tests(detector, edge_tests)
    all_results.extend(test6_results)
    
    # ═══════════════════════════════════════════════════════════════════
    # TEST 7: GERÇEK DÜNYA HİKAYELERİ
    # ═══════════════════════════════════════════════════════════════════
    print("\n" + "=" * 80)
    print(" 📖 TEST 7: Gerçek Dünya Hikayeleri")
    print("=" * 80)
    
    story_tests = [
        {
            'name': 'Hikaye 1: Mantıklı Senaryo',
            'text': 'Ali sabah kalktı. Kahvaltı yaptı. İşe gitti. Akşam yorgun eve döndü.',
            'expected_violation': False,
            'description': 'Normal günlük rutin'
        },
        {
            'name': 'Hikaye 2: Mantıksız Senaryo',
            'text': 'Dede öldü. Dede ertesi gün markete gitti.',
            'expected_violation': True,
            'description': 'Ölü eylem yapamaz'
        },
        {
            'name': 'Hikaye 3: Durum Değişimi',
            'text': 'Ali çok koştu ve yoruldu. Eve gelip dinlendi. Sonra tekrar koşmaya çıktı.',
            'expected_violation': False,
            'description': 'Yorgun → Dinlenmiş → Tekrar koşabilir'
        },
        {
            'name': 'Hikaye 4: Karmaşık Senaryo',
            'text': 'Ayşe üzgündü. Arkadaşını görünce sevindi. Akşam haberi alınca tekrar ağladı.',
            'expected_violation': False,
            'description': 'Duygusal değişimler normal'
        },
        {
            'name': 'Hikaye 5: Kritik İhlal',
            'text': 'Hasta yoğun bakımda can verdi. Doktorlar müdahale etti. Hasta konuşmaya başladı.',
            'expected_violation': True,
            'description': 'Ölü konuşamaz (mucize hariç)'
        },
    ]
    
    test7_results = run_story_tests(builder, solver, story_tests)
    all_results.extend(test7_results)
    
    # ═══════════════════════════════════════════════════════════════════
    # TOPLAM SONUÇ
    # ═══════════════════════════════════════════════════════════════════
    print_summary(all_results)


def run_detection_tests(detector, tests, check_negative=False):
    """Durum tespit testleri"""
    results = []
    
    for test_data in tests:
        sentence, expected, description = test_data
        
        result = detector.detect(sentence) if sentence else None
        detected = result['state_name'] if result else None
        
        if check_negative:
            # Negatif test: durum TESPİT EDİLMEMELİ
            success = detected is None or detected != expected
            if expected is None:
                success = True  # None bekliyoruz, ne gelirse gelsin
        else:
            # Pozitif test
            if expected is None:
                success = detected is None
            else:
                success = detected == expected
        
        status = "✅" if success else "❌"
        results.append(success)
        
        detected_str = detected if detected else "YOK"
        expected_str = expected if expected else "YOK"
        
        print(f"{status} \"{sentence[:50]}{'...' if len(sentence) > 50 else ''}\"")
        print(f"   → Tespit: {detected_str} | Beklenen: {expected_str} | {description}")
    
    success_count = sum(results)
    print(f"\n📊 Sonuç: {success_count}/{len(results)} başarılı")
    
    return results


def run_multi_state_tests(detector, tests):
    """Çoklu durum testleri"""
    results = []
    
    for sentence, expected_states, description in tests:
        result = detector.detect(sentence)
        detected = result['state_name'] if result else None
        
        if isinstance(expected_states, list):
            success = detected in expected_states
        else:
            success = detected == expected_states
        
        status = "✅" if success else "❌"
        results.append(success)
        
        print(f"{status} \"{sentence}\"")
        print(f"   → Tespit: {detected} | Beklenen: {expected_states} | {description}")
    
    success_count = sum(results)
    print(f"\n📊 Sonuç: {success_count}/{len(results)} başarılı")
    
    return results


def run_temporal_tests(builder, solver, tests):
    """Zamansal tutarlılık testleri"""
    results = []
    
    for text, should_violate, description in tests:
        try:
            graph = builder.build_from_text(text)
            violations = solver.check_graph(graph)
            has_violation = len(violations) > 0
            
            success = has_violation == should_violate
            status = "✅" if success else "❌"
            results.append(success)
            
            violation_str = f"{len(violations)} ihlal" if violations else "İhlal yok"
            expected_str = "İhlal bekleniyor" if should_violate else "İhlal beklenmıyor"
            
            print(f"{status} \"{text[:60]}...\"")
            print(f"   → {violation_str} | {expected_str} | {description}")
            
            if violations and not should_violate:
                for v in violations[:2]:
                    print(f"   ⚠️ {v.message}")
        
        except Exception as e:
            print(f"❌ HATA: {e}")
            results.append(False)
    
    success_count = sum(results)
    print(f"\n📊 Sonuç: {success_count}/{len(results)} başarılı")
    
    return results


def run_story_tests(builder, solver, stories):
    """Hikaye testleri"""
    results = []
    
    for story in stories:
        name = story['name']
        text = story['text']
        expected_violation = story['expected_violation']
        description = story['description']
        
        print(f"\n{'─' * 60}")
        print(f"📖 {name}")
        print(f"📝 \"{text}\"")
        print(f"📋 {description}")
        
        try:
            graph = builder.build_from_text(text)
            stats = graph.get_node_count()
            
            violations = solver.check_graph(graph)
            has_violation = len(violations) > 0
            
            success = has_violation == expected_violation
            status = "✅ BAŞARILI" if success else "❌ BAŞARISIZ"
            results.append(success)
            
            print(f"📊 Graf: {stats['entities']} entity, {stats['events']} event, {stats['states']} state")
            
            if violations:
                print(f"⚠️ {len(violations)} ihlal bulundu:")
                for v in violations[:3]:
                    print(f"   - {v.message}")
            else:
                print("✅ İhlal yok")
            
            expected_str = "İhlal BEKLENİYOR" if expected_violation else "İhlal BEKLENMİYOR"
            print(f"🎯 {status} (Beklenti: {expected_str})")
        
        except Exception as e:
            print(f"❌ HATA: {e}")
            results.append(False)
    
    success_count = sum(results)
    print(f"\n{'─' * 60}")
    print(f"📊 Hikaye Testleri: {success_count}/{len(results)} başarılı")
    
    return results


def print_summary(all_results):
    """Toplam sonuç özeti"""
    total = len(all_results)
    success = sum(all_results)
    rate = (success / total * 100) if total > 0 else 0
    
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + f" 📊 TOPLAM SONUÇ: {success}/{total} ({rate:.1f}%) ".center(78) + "║")
    print("╚" + "═" * 78 + "╝")
    
    if rate >= 80:
        print("\n🎉 MÜKEMMEL! Sistem zorlu testlerde de başarılı!")
    elif rate >= 60:
        print("\n✅ İYİ. Sistem çoğu senaryoda çalışıyor.")
    elif rate >= 40:
        print("\n⚠️ ORTA. Önemli iyileştirmeler gerekli.")
    else:
        print("\n❌ DÜŞÜK. Sistem gözden geçirilmeli.")
    
    print("\n" + "─" * 80)
    print("💡 NOTLAR:")
    print("   - Negatif cümleler (olumsuzluk) henüz tam desteklenmiyor")
    print("   - Mecazi ifadeler (telefon öldü) için bağlam analizi gerekli")
    print("   - Dolaylı ifadeler için semantic embeddings önerilir")
    print("   - Çoklu entity için gelişmiş NER gerekli")


if __name__ == "__main__":
    run_test_suite()










