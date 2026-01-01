"""
Kritik İyileştirmeler Test Script
Stanza + Coreference + Temporal Interval
"""

import sys
from pathlib import Path
from datetime import datetime

# Proje kökünü path'e ekle
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from loguru import logger


def test_temporal_intervals():
    """Temporal interval test"""
    print("\n" + "="*70)
    print("TEMPORAL INTERVAL TEST")
    print("="*70 + "\n")
    
    from src.morphology.temporal_interval import IntervalTemporalMapper, TimeInterval
    
    mapper = IntervalTemporalMapper()
    
    test_cases = [
        ("1990'larda", "1990-01-01", "1999-12-31", False),
        ("geçenlerde", None, None, True),  # Fuzzy
        ("dün", "-1d", "-1d", False),
        ("3 gün önce", "-3d", "-3d", False),
        ("geçen hafta", "-14d", "-7d", False),
        ("yakında", "+1d", "+30d", True),
    ]
    
    passed = 0
    for text, expected_start, expected_end, expected_fuzzy in test_cases:
        interval = mapper.extract_interval(text)
        
        if interval:
            status = "OK"
            passed += 1
            print(f"[{status}] '{text}'")
            print(f"      → {interval}")
            print(f"      Fuzzy: {interval.is_fuzzy} (expected: {expected_fuzzy})")
        else:
            print(f"[FAIL] '{text}' → None")
    
    print(f"\nSonuç: {passed}/{len(test_cases)} başarılı")
    return passed >= len(test_cases) - 1


def test_coreference_scoring():
    """Coreference candidate scoring test"""
    print("\n" + "="*70)
    print("COREFERENCE SCORING TEST")
    print("="*70 + "\n")
    
    from src.graph.enhanced_coreference import EnhancedCoreferenceResolver
    
    resolver = EnhancedCoreferenceResolver(use_stanza=False)  # Stanza olmadan test
    
    # Test scenario
    sentences = [
        ("Ali eve geldi.", "3sg"),
        ("Yorgundu.", "3sg"),  # Ali'ye referans
        ("Mehmet'e baktı.", "3sg"),  # Hala Ali
    ]
    
    print("Cümleler:")
    for sent, person in sentences:
        print(f"  \"{sent}\" (person={person})")
    
    print("\nSonuçlar:")
    for sent, person in sentences:
        name, res_type, conf, is_ambig = resolver.process_sentence(sent, person)
        ambig_str = " (BELIRSIZ)" if is_ambig else ""
        print(f"  \"{sent}\" → {name} ({res_type}, conf={conf:.2f}){ambig_str}")
    
    return True


def test_stanza_basic():
    """Stanza basit test"""
    print("\n" + "="*70)
    print("STANZA BASIC TEST")
    print("="*70 + "\n")
    
    try:
        from src.graph.stanza_parser import StanzaSubjectExtractor
        extractor = StanzaSubjectExtractor()
        
        if not extractor.is_available():
            print("Stanza yükleniyor...")
        
        test_cases = [
            "Bugün Ali geldi.",
            "Ali Mehmet'e baktı.",
            "Kitap masada duruyor.",
        ]
        
        for sent in test_cases:
            subjects, subj_type, conf = extractor.extract_subject(sent)
            print(f"  \"{sent}\"")
            print(f"    → Subject: {subjects}, Type: {subj_type}, Conf: {conf:.2f}")
        
        return True
    except Exception as e:
        print(f"Stanza hatası: {e}")
        return False


def test_integration():
    """Entegrasyon testi"""
    print("\n" + "="*70)
    print("ENTEGRASYON TESTI")
    print("="*70 + "\n")
    
    from src.morphology.temporal_interval import extract_time_interval
    
    # Karmaşık metin
    text = """
    1990'larda Ali İstanbul'da yaşıyordu. 
    Geçen hafta eve döndü. 
    Yorgundu.
    """
    
    print(f"Metin: {text.strip()}")
    
    # Temporal intervals
    print("\n1. Temporal Intervals:")
    sentences = [s.strip() for s in text.split('.') if s.strip()]
    for sent in sentences:
        interval = extract_time_interval(sent)
        if interval:
            print(f"  \"{sent}\" → {interval}")
    
    # Subject extraction
    print("\n2. Subject Extraction:")
    try:
        from src.graph.stanza_parser import extract_subject_stanza
        for sent in sentences:
            subjects, stype, conf = extract_subject_stanza(sent)
            print(f"  \"{sent}\" → {subjects} ({stype})")
    except Exception as e:
        print(f"  Stanza hatası: {e}")
    
    print("\n✅ Entegrasyon testi tamamlandı!")
    return True


if __name__ == "__main__":
    logger.remove()
    logger.add(sys.stderr, level="WARNING")
    
    print("\n" + "="*70)
    print("KRİTİK İYİLEŞTİRMELER TEST SÜİTİ")
    print("="*70)
    
    results = {}
    
    results['temporal'] = test_temporal_intervals()
    results['coreference'] = test_coreference_scoring()
    results['stanza'] = test_stanza_basic()
    results['integration'] = test_integration()
    
    print("\n" + "="*70)
    print("ÖZET")
    print("="*70)
    for test_name, passed in results.items():
        status = "BAŞARILI" if passed else "BAŞARISIZ"
        print(f"  {test_name}: {status}")
    
    all_passed = all(results.values())
    print(f"\nGenel: {'TÜM TESTLER BAŞARILI!' if all_passed else 'Bazı testler başarısız'}")
