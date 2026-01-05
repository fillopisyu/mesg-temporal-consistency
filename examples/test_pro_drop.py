"""
Stanza PRO-DROP Özne Çözümlemesi Test
Akademik Belge Bölüm 5.3: "Türkçe'de Zımni Özne Çözümleme"

Test Senaryoları:
1. Açık özne → Gizli özne (Eve geldi. Uyudu.)
2. Özel isim → Zamir (Ahmet koştu. O yoruldu.)
3. Çoklu cümle zinciri (3+ cümle)
4. Özne değişimi (Ali geldi. Ayşe çıktı.)
5. Temporal expression'lar (Dün geldi. Bugün uyudu.)
"""

import sys
from pathlib import Path

# Proje kökünü path'e ekle
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.graph.stanza_parser import get_stanza_extractor, reset_stanza_history
from loguru import logger

# Logger seviyesini ayarla
logger.remove()
logger.add(sys.stderr, level="DEBUG")


def test_basic_pro_drop():
    """Test 1: Basit PRO-DROP (Eve geldi. Uyudu.)"""
    print("\n" + "="*70)
    print("TEST 1: Basit PRO-DROP")
    print("="*70)
    
    extractor = get_stanza_extractor()
    
    if not extractor.is_available():
        print("⚠️ Stanza yüklü değil - test atlanıyor")
        return
    
    # Reset
    reset_stanza_history()
    
    # Cümle 1: Açık özne
    sentence1 = "Ali eve geldi."
    subjects1, type1, conf1 = extractor.extract_subject(sentence1, update_history=True)
    
    print(f"\nCümle 1: '{sentence1}'")
    print(f"  Özne: {subjects1}")
    print(f"  Tip: {type1}")
    print(f"  Güven: {conf1:.2f}")
    
    assert subjects1 == ['Ali'], f"Beklenmeyen özne: {subjects1}"
    assert type1 in ['ner_person', 'nsubj_propn'], f"Tip yanlış: {type1}"
    print("  ✅ Açık özne doğru bulundu")
    
    # Cümle 2: Gizli özne (PRO-DROP)
    sentence2 = "Uyudu."
    subjects2, type2, conf2 = extractor.extract_subject(sentence2, update_history=True)
    
    print(f"\nCümle 2: '{sentence2}'")
    print(f"  Özne: {subjects2}")
    print(f"  Tip: {type2}")
    print(f"  Güven: {conf2:.2f}")
    
    assert subjects2 == ['Ali'], f"PRO-DROP başarısız: {subjects2}"
    assert type2 == 'pro_drop', f"Tip yanlış: {type2}"
    print("  ✅ PRO-DROP başarılı - Ali çözümlendi!")
    
    print("\n✅ TEST 1 BAŞARILI")


def test_multi_sentence_chain():
    """Test 2: Çoklu Cümle Zinciri (3+ cümle)"""
    print("\n" + "="*70)
    print("TEST 2: Çoklu Cümle Zinciri")
    print("="*70)
    
    extractor = get_stanza_extractor()
    
    if not extractor.is_available():
        print("⚠️ Stanza yüklü değil - test atlanıyor")
        return
    
    # Reset
    reset_stanza_history()
    
    sentences = [
        "Ayşe sabah kalktı.",
        "Kahvaltı yaptı.",
        "İşe gitti.",
        "Toplantıya katıldı.",
    ]
    
    expected_subjects = ['Ayşe', 'Ayşe', 'Ayşe', 'Ayşe']
    
    for idx, (sentence, expected) in enumerate(zip(sentences, expected_subjects), 1):
        subjects, stype, conf = extractor.extract_subject(sentence, update_history=True)
        
        print(f"\nCümle {idx}: '{sentence}'")
        print(f"  Özne: {subjects} (tip={stype}, güven={conf:.2f})")
        
        assert subjects[0] == expected, f"Cümle {idx} başarısız: {subjects[0]} != {expected}"
        
        if idx == 1:
            assert stype in ['ner_person', 'nsubj_propn'], f"İlk cümle tip yanlış: {stype}"
            print("  ✅ Açık özne doğru")
        else:
            assert stype == 'pro_drop', f"PRO-DROP tip yanlış: {stype}"
            print("  ✅ PRO-DROP başarılı")
    
    print("\n✅ TEST 2 BAŞARILI - 4 cümle doğru çözümlendi")


def test_subject_change():
    """Test 3: Özne Değişimi"""
    print("\n" + "="*70)
    print("TEST 3: Özne Değişimi")
    print("="*70)
    
    extractor = get_stanza_extractor()
    
    if not extractor.is_available():
        print("⚠️ Stanza yüklü değil - test atlanıyor")
        return
    
    # Reset
    reset_stanza_history()
    
    # Cümle 1: Ali
    sentence1 = "Ali eve geldi."
    subjects1, _, _ = extractor.extract_subject(sentence1, update_history=True)
    print(f"\nCümle 1: '{sentence1}' → {subjects1}")
    assert subjects1 == ['Ali']
    
    # Cümle 2: Uyudu (Ali)
    sentence2 = "Uyudu."
    subjects2, type2, _ = extractor.extract_subject(sentence2, update_history=True)
    print(f"Cümle 2: '{sentence2}' → {subjects2} (tip={type2})")
    assert subjects2 == ['Ali'] and type2 == 'pro_drop'
    
    # Cümle 3: Ayşe geldi (YENİ ÖZNE!)
    sentence3 = "Ayşe çıktı."
    subjects3, type3, _ = extractor.extract_subject(sentence3, update_history=True)
    print(f"Cümle 3: '{sentence3}' → {subjects3} (tip={type3})")
    assert subjects3 == ['Ayşe']
    assert type3 in ['ner_person', 'nsubj_propn'], "Yeni özne açık olmalı"
    
    # Cümle 4: Koştu (Ayşe - YENİ ÖZNE devam)
    sentence4 = "Koştu."
    subjects4, type4, _ = extractor.extract_subject(sentence4, update_history=True)
    print(f"Cümle 4: '{sentence4}' → {subjects4} (tip={type4})")
    assert subjects4 == ['Ayşe'], f"Özne değişimi sonrası PRO-DROP: {subjects4}"
    assert type4 == 'pro_drop'
    
    print("\n✅ TEST 3 BAŞARILI - Özne değişimi doğru işlendi")


def test_temporal_expressions():
    """Test 4: Temporal Expression'lar (özne olarak algılanmamalı)"""
    print("\n" + "="*70)
    print("TEST 4: Temporal Expression Filtreleme")
    print("="*70)
    
    extractor = get_stanza_extractor()
    
    if not extractor.is_available():
        print("⚠️ Stanza yüklü değil - test atlanıyor")
        return
    
    # Reset
    reset_stanza_history()
    
    # Cümle 1: Mehmet
    sentence1 = "Mehmet geldi."
    subjects1, _, _ = extractor.extract_subject(sentence1, update_history=True)
    print(f"\nCümle 1: '{sentence1}' → {subjects1}")
    assert subjects1 == ['Mehmet']
    
    # Cümle 2: "Dün uyudu" - "Dün" özne değil!
    sentence2 = "Dün uyudu."
    subjects2, type2, _ = extractor.extract_subject(sentence2, update_history=True)
    print(f"Cümle 2: '{sentence2}' → {subjects2} (tip={type2})")
    
    # "Dün" özne olarak algılanmamalı, Mehmet devam etmeli
    assert subjects2 == ['Mehmet'], f"Temporal 'dün' özne oldu: {subjects2}"
    assert type2 == 'pro_drop', f"PRO-DROP yerine: {type2}"
    
    print("  ✅ 'Dün' temporal expression olarak filtrelendi")
    
    # Cümle 3: "Sabah kalktı"
    sentence3 = "Sabah kalktı."
    subjects3, type3, _ = extractor.extract_subject(sentence3, update_history=True)
    print(f"Cümle 3: '{sentence3}' → {subjects3} (tip={type3})")
    assert subjects3 == ['Mehmet']
    
    print("\n✅ TEST 4 BAŞARILI - Temporal filtering çalışıyor")


def test_null_subject_person():
    """Test 5: NULL-SUBJECT (fiil şahıs eki ile)"""
    print("\n" + "="*70)
    print("TEST 5: NULL-SUBJECT (Fiil Şahıs Eki)")
    print("="*70)
    
    extractor = get_stanza_extractor()
    
    if not extractor.is_available():
        print("⚠️ Stanza yüklü değil - test atlanıyor")
        return
    
    # Reset
    reset_stanza_history()
    
    # Geçmiş yok, ama fiil şahıs eki var
    sentence = "Koştum."  # 1. tekil şahıs
    verb_info = {'person': '1sg'}
    
    subjects, stype, conf = extractor.extract_subject(
        sentence, 
        verb_info=verb_info,
        update_history=False  # Geçmişe ekleme
    )
    
    print(f"\nCümle: '{sentence}'")
    print(f"  Fiil Bilgisi: {verb_info}")
    print(f"  Özne: {subjects}")
    print(f"  Tip: {stype}")
    print(f"  Güven: {conf:.2f}")
    
    assert subjects == ['Ben'], f"NULL-SUBJECT başarısız: {subjects}"
    assert stype == 'null_subject', f"Tip yanlış: {stype}"
    
    print("\n✅ TEST 5 BAŞARILI - NULL-SUBJECT çalışıyor")


def run_all_tests():
    """Tüm testleri çalıştır"""
    print("\n" + "="*70)
    print("STANZA PRO-DROP ÖZNE ÇÖZÜMLEMESİ - KAPSAMLI TEST")
    print("Akademik Belge Bölüm 5.3: Türkçe'de Zımni Özne")
    print("="*70)
    
    extractor = get_stanza_extractor()
    
    if not extractor.is_available():
        print("\n⚠️ UYARI: Stanza yüklü değil!")
        print("Kurulum: pip install stanza")
        print("Model: python -c 'import stanza; stanza.download(\"tr\")'")
        return
    
    print(f"\n✅ Stanza modeli yüklü ve hazır\n")
    
    try:
        test_basic_pro_drop()
        test_multi_sentence_chain()
        test_subject_change()
        test_temporal_expressions()
        test_null_subject_person()
        
        print("\n" + "="*70)
        print("🎉 TÜM TESTLER BAŞARILI!")
        print("="*70)
        print("\n📊 ÖZET:")
        print("  ✅ Basit PRO-DROP (2 cümle)")
        print("  ✅ Çoklu cümle zinciri (4 cümle)")
        print("  ✅ Özne değişimi")
        print("  ✅ Temporal expression filtreleme")
        print("  ✅ NULL-SUBJECT (fiil eki)")
        print("\n📚 Akademik Uyum: Belge Bölüm 5.3 ✅")
        print("="*70)
        
    except AssertionError as e:
        print(f"\n❌ TEST HATASI: {e}")
        raise
    except Exception as e:
        print(f"\n❌ BEKLENMEYEN HATA: {e}")
        raise


if __name__ == "__main__":
    run_all_tests()
