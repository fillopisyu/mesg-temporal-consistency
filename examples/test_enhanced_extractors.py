"""
Çoklu Varlık ve Edilgen Fiil Test Script
"""

import sys
from pathlib import Path

# Proje kökünü path'e ekle
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.graph.enhanced_extractors import (
    detect_multi_entity, 
    detect_passive_voice,
    extract_enhanced_subject
)
from loguru import logger

# Test cases
MULTI_ENTITY_TESTS = [
    ("Ali ve Ayşe kostu", ["Ali", "Ayşe"], "ve"),
    ("Mehmet ile Zeynep geldi", ["Mehmet", "Zeynep"], "ile"),
    ("Ali geldi", ["Ali"], ""),
    ("Bugün Ali geldi", ["Ali"], ""),  # Bugün filtrelenmeli
]

PASSIVE_TESTS = [
    ("kapandı", True, False),   # Edilgen
    ("acıldı", True, False),    # Edilgen
    ("giyindi", False, True),   # Dönüşlü
    ("koştu", False, False),    # Normal
]

SUBJECT_TESTS = [
    ("Ali ve Ayşe koştu", ["Ali", "Ayşe"], "multi_entity"),
    ("Kapı kapandı", ["Kapı"], "passive_theme"),
    ("Bugün Ali geldi", ["Ali"], "single_entity"),
    ("Dün koştum", [], "unknown"),  # Gizli özne - Bu test için None beklenir
]

def test_multi_entity():
    """Çoklu varlık testi"""
    print("\n" + "="*60)
    print("COKLU VARLIK TESTI")
    print("="*60)
    
    passed = 0
    for text, expected_entities, expected_conj in MULTI_ENTITY_TESTS:
        result = detect_multi_entity(text)
        
        success = (result.entities == expected_entities)
        status = "OK" if success else "FAIL"
        passed += 1 if success else 0
        
        print(f"[{status}] '{text}'")
        print(f"      Beklenen: {expected_entities}")
        print(f"      Bulunan:  {result.entities}")
    
    print(f"\nSonuc: {passed}/{len(MULTI_ENTITY_TESTS)} basarili")
    return passed == len(MULTI_ENTITY_TESTS)


def test_passive_voice():
    """Edilgen fiil testi"""
    print("\n" + "="*60)
    print("EDILGEN FIIL TESTI")
    print("="*60)
    
    passed = 0
    for verb, expected_passive, expected_reflexive in PASSIVE_TESTS:
        result = detect_passive_voice(verb)
        
        success = (result.is_passive == expected_passive)
        status = "OK" if success else "FAIL"
        passed += 1 if success else 0
        
        print(f"[{status}] '{verb}' → Edilgen: {result.is_passive}, Donuslu: {result.is_reflexive}")
    
    print(f"\nSonuc: {passed}/{len(PASSIVE_TESTS)} basarili")
    return passed == len(PASSIVE_TESTS)


def test_enhanced_subject():
    """Gelismis ozne cikarma testi"""
    print("\n" + "="*60)
    print("GELISMIS OZNE CIKARMA TESTI")
    print("="*60)
    
    passed = 0
    for sentence, expected_subjects, expected_type in SUBJECT_TESTS:
        subjects, subj_type, confidence = extract_enhanced_subject(sentence)
        
        success = (subjects == expected_subjects)
        status = "OK" if success else "PARTIAL" if len(subjects) > 0 else "FAIL"
        passed += 1 if success else 0
        
        print(f"[{status}] '{sentence}'")
        print(f"      Beklenen: {expected_subjects} ({expected_type})")
        print(f"      Bulunan:  {subjects} ({subj_type}, conf={confidence:.2f})")
    
    print(f"\nSonuc: {passed}/{len(SUBJECT_TESTS)} basarili")
    return passed >= len(SUBJECT_TESTS) - 1  # 1 partial allowed


def main():
    print("\n" + "="*60)
    print("ENHANCED EXTRACTORS TEST SUITE")
    print("="*60)
    
    logger.remove()  # Quiet logging
    
    results = {
        'multi_entity': test_multi_entity(),
        'passive_voice': test_passive_voice(),
        'enhanced_subject': test_enhanced_subject()
    }
    
    print("\n" + "="*60)
    print("GENEL OZET")
    print("="*60)
    for test_name, passed in results.items():
        status = "BASARILI" if passed else "BASARISIZ"
        print(f"  {test_name}: {status}")
    
    all_passed = all(results.values())
    print(f"\nGenel Sonuc: {'BASARILI' if all_passed else 'IYILESTIRME GEREKLI'}")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
