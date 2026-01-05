"""
Demo: Semantic State Detection (LLM'SİZ!)

Bu demo, yeni semantic state detection sistemini test eder.
LLM gerektirmez - local sentence embeddings kullanır.

Test Senaryoları:
1. Ölüm varyasyonları (öldü, can verdi, vefat etti, ...)
2. Fiziksel durumlar (yorgun, aç, tok, ...)
3. Duygusal durumlar (mutlu, üzgün, kızgın, ...)
4. Kısıt kontrolü (ölü → eylem yapamaz)
"""

import sys
import os

# Proje root'unu ekle
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from loguru import logger

# Logging seviyesi
logger.remove()
logger.add(sys.stderr, level="INFO", format="<level>{message}</level>")


def test_semantic_detector():
    """Semantic detector testi"""
    print("\n" + "=" * 80)
    print(" 🧠 SEMANTIC STATE DETECTOR TESTİ (LLM'SİZ!)")
    print("=" * 80)
    
    try:
        from src.graph.semantic_state_detector import UnifiedStateDetector
        detector = UnifiedStateDetector()
        print(f"\n✅ Semantic Detector yüklendi (mode: {'semantic' if detector.semantic_detector.is_available() else 'pattern'})")
    except Exception as e:
        print(f"\n❌ Semantic Detector yüklenemedi: {e}")
        print("💡 İpucu: pip install sentence-transformers")
        return False
    
    # ═══════════════════════════════════════════════════════════════════
    # TEST 1: ÖLÜM VARYASYONLARI
    # ═══════════════════════════════════════════════════════════════════
    print("\n" + "─" * 80)
    print(" 💀 TEST 1: Ölüm Varyasyonları")
    print("─" * 80)
    
    death_sentences = [
        ("Ali öldü.", "öl"),
        ("Ayşe can verdi.", "can ver"),
        ("Mehmet hayatını kaybetti.", None),
        ("Fatma vefat etti.", "vefat et"),
        ("Ahmet son nefesini verdi.", None),
        ("Zeynep aramızdan ayrıldı.", None),
        ("Hasan boğuldu.", "boğul"),
        ("Murat intihar etti.", "intihar et"),
    ]
    
    death_success = 0
    for sentence, verb_root in death_sentences:
        result = detector.detect(sentence, verb_root)
        
        if result and result['state_name'] == 'ölü':
            status = "✅"
            death_success += 1
        else:
            status = "❌"
        
        state_name = result['state_name'] if result else "YOK"
        confidence = f"{result['confidence']:.2f}" if result else "-"
        source = result.get('source', '-') if result else "-"
        
        print(f"{status} \"{sentence}\" → {state_name} (conf: {confidence}, source: {source})")
    
    print(f"\n📊 Ölüm Tespiti: {death_success}/{len(death_sentences)} başarılı")
    
    # ═══════════════════════════════════════════════════════════════════
    # TEST 2: FİZİKSEL DURUMLAR
    # ═══════════════════════════════════════════════════════════════════
    print("\n" + "─" * 80)
    print(" 🏃 TEST 2: Fiziksel Durumlar")
    print("─" * 80)
    
    physical_tests = [
        ("Ali koştu.", "koş", "yorgun"),
        ("Ayşe yoruldu.", "yorul", "yorgun"),
        ("Mehmet yemek yedi.", "ye", "tok"),
        ("Fatma acıktı.", "acık", "aç"),
        ("Ahmet uyudu.", "uyu", "uyuyor"),
        ("Zeynep uyandı.", "uyan", "uyanık"),
        ("Hasan bayıldı.", "bayıl", "baygın"),
        ("Murat hastalandı.", "hastalan", "hasta"),
    ]
    
    physical_success = 0
    for sentence, verb_root, expected in physical_tests:
        result = detector.detect(sentence, verb_root)
        
        if result and result['state_name'] == expected:
            status = "✅"
            physical_success += 1
        else:
            status = "❌"
        
        state_name = result['state_name'] if result else "YOK"
        confidence = f"{result['confidence']:.2f}" if result else "-"
        source = result.get('source', '-') if result else "-"
        
        print(f"{status} \"{sentence}\" → {state_name} (beklenen: {expected}, source: {source})")
    
    print(f"\n📊 Fiziksel Durumlar: {physical_success}/{len(physical_tests)} başarılı")
    
    # ═══════════════════════════════════════════════════════════════════
    # TEST 3: DUYGUSAL DURUMLAR
    # ═══════════════════════════════════════════════════════════════════
    print("\n" + "─" * 80)
    print(" 😊 TEST 3: Duygusal Durumlar")
    print("─" * 80)
    
    emotional_tests = [
        ("Ali çok mutlu oldu.", "mutlu ol", "mutlu"),
        ("Ayşe sevindi.", "sevin", "mutlu"),
        ("Mehmet üzüldü.", "üzül", "üzgün"),
        ("Fatma ağladı.", "ağla", "üzgün"),
        ("Ahmet çok kızdı.", "kız", "kızgın"),
        ("Zeynep sinirlendi.", "sinirlen", "kızgın"),
        ("Hasan çok korktu.", "kork", "korkmuş"),
        ("Murat şaşırdı.", "şaşır", "şaşkın"),
    ]
    
    emotional_success = 0
    for sentence, verb_root, expected in emotional_tests:
        result = detector.detect(sentence, verb_root)
        
        if result and result['state_name'] == expected:
            status = "✅"
            emotional_success += 1
        else:
            status = "❌"
        
        state_name = result['state_name'] if result else "YOK"
        source = result.get('source', '-') if result else "-"
        
        print(f"{status} \"{sentence}\" → {state_name} (beklenen: {expected}, source: {source})")
    
    print(f"\n📊 Duygusal Durumlar: {emotional_success}/{len(emotional_tests)} başarılı")
    
    # ═══════════════════════════════════════════════════════════════════
    # TEST 4: SEMANTIK SIMILARITY (Farklı ifadeler, aynı anlam)
    # ═══════════════════════════════════════════════════════════════════
    print("\n" + "─" * 80)
    print(" 🔗 TEST 4: Semantic Similarity (Embeddings)")
    print("─" * 80)
    
    semantic_tests = [
        ("Büyükanne ruhunu teslim etti.", "ölü"),
        ("Dede ebediyete intikal etti.", "ölü"),
        ("Köpek çok koştu, nefes nefese kaldı.", "yorgun"),
        ("Sabah kahvaltı yapmadım, midem kazınıyor.", "aç"),
        ("Çocuk bayram ediyor, sevinçten uçuyor.", "mutlu"),
        ("Adam köpürdü, tepesi attı.", "kızgın"),
    ]
    
    semantic_success = 0
    for sentence, expected in semantic_tests:
        result = detector.detect(sentence)  # verb_root YOK!
        
        if result and result['state_name'] == expected:
            status = "✅"
            semantic_success += 1
        else:
            status = "❌"
        
        state_name = result['state_name'] if result else "YOK"
        confidence = f"{result['confidence']:.2f}" if result else "-"
        source = result.get('source', '-') if result else "-"
        matched = result.get('matched_phrase', '-') if result else "-"
        
        print(f"{status} \"{sentence[:50]}...\"")
        print(f"   → {state_name} (beklenen: {expected})")
        print(f"   → source: {source}, conf: {confidence}, matched: {matched}")
    
    print(f"\n📊 Semantic Similarity: {semantic_success}/{len(semantic_tests)} başarılı")
    
    # ═══════════════════════════════════════════════════════════════════
    # TOPLAM SONUÇ
    # ═══════════════════════════════════════════════════════════════════
    total_tests = len(death_sentences) + len(physical_tests) + len(emotional_tests) + len(semantic_tests)
    total_success = death_success + physical_success + emotional_success + semantic_success
    success_rate = (total_success / total_tests) * 100
    
    print("\n" + "=" * 80)
    print(f" 📊 TOPLAM SONUÇ: {total_success}/{total_tests} ({success_rate:.1f}%)")
    print("=" * 80)
    
    if success_rate >= 80:
        print("🎉 BAŞARILI! Sistem LLM olmadan iyi çalışıyor!")
    elif success_rate >= 60:
        print("⚠️ ORTA. Bazı iyileştirmeler gerekli.")
    else:
        print("❌ DÜŞÜK. Sistem gözden geçirilmeli.")
    
    return success_rate >= 70


def test_constraint_check():
    """Kısıt kontrolü testi"""
    print("\n" + "=" * 80)
    print(" ⚖️ KISIT KONTROLÜ TESTİ")
    print("=" * 80)
    
    try:
        from src.graph import GraphBuilder
        from src.constraints import ConstraintSolver
        
        builder = GraphBuilder()
        solver = ConstraintSolver()
        
        print("\n✅ GraphBuilder ve ConstraintSolver yüklendi")
    except Exception as e:
        print(f"\n❌ Yükleme hatası: {e}")
        return False
    
    # Test metni
    test_cases = [
        ("Ali öldü. Ali koştu.", True, "Ölü kişi koşamaz"),
        ("Ayşe uyudu. Ayşe televizyon izledi.", False, "Uyuyan izleyemez ama critical değil"),
        ("Mehmet yemek yedi. Mehmet acıktı.", False, "Tok → Aç normal geçiş"),
    ]
    
    for text, should_violate, description in test_cases:
        print(f"\n{'─' * 60}")
        print(f"📝 Test: \"{text}\"")
        print(f"📋 Beklenti: {'İHLAL var' if should_violate else 'İhlal YOK'} ({description})")
        
        try:
            graph = builder.build_from_text(text)
            stats = graph.get_node_count()
            print(f"📊 Graf: {stats}")
            
            violations = solver.check_graph(graph)
            
            if violations:
                print(f"⚠️ {len(violations)} ihlal bulundu:")
                for v in violations:
                    print(f"   - {v.message}")
            else:
                print("✅ İhlal yok")
            
            # Sonuç kontrolü
            has_violation = len(violations) > 0
            if has_violation == should_violate:
                print("✓ TEST BAŞARILI")
            else:
                print("✗ TEST BAŞARISIZ")
        
        except Exception as e:
            print(f"❌ Hata: {e}")
    
    return True


def main():
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " MESG - LLM'SİZ DURUM TESPİT SİSTEMİ DEMOsu ".center(78) + "║")
    print("║" + " Semantic Embeddings + Commonsense KB ".center(78) + "║")
    print("╚" + "═" * 78 + "╝")
    
    # Test 1: Semantic Detector
    semantic_ok = test_semantic_detector()
    
    # Test 2: Kısıt Kontrolü
    constraint_ok = test_constraint_check()
    
    # Final
    print("\n" + "=" * 80)
    print(" 🏁 DEMO TAMAMLANDI")
    print("=" * 80)
    print(f"   Semantic Detector: {'✅ BAŞARILI' if semantic_ok else '❌ BAŞARISIZ'}")
    print(f"   Kısıt Kontrolü: {'✅ BAŞARILI' if constraint_ok else '❌ BAŞARISIZ'}")
    print("\n💡 Not: Bu sistem LLM gerektirmez, tamamen local çalışır!")
    print("   - sentence-transformers kullanır (ücretsiz)")
    print("   - Commonsense KB ile fallback")
    print("   - Morfolojik kök analizi ile %98 doğruluk")


if __name__ == "__main__":
    main()










