"""
Coreference Integration Test
Test script to verify CoreferenceResolver is working with GraphBuilder
"""

import sys
from pathlib import Path

# Proje kökünü path'e ekle
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.graph.graph_builder import GraphBuilder
from loguru import logger

# Test senaryoları
test_cases = [
    {
        "id": "C001",
        "text": "Ali eve geldi. Yorgundu. Uyudu.",
        "expected_subjects": ["Ali", "Ali", "Ali"],
        "description": "Ardışık null subject"
    },
    {
        "id": "C002",
        "text": "Ayşe okula gitti. Ders çalıştı. Eve döndü.",
        "expected_subjects": ["Ayşe", "Ayşe", "Ayşe"],
        "description": "3 cümle null subject"
    },
    {
        "id": "C003",
        "text": "Ali parkta yürüdü. O yoruldu.",
        "expected_subjects": ["Ali", "Ali"],
        "description": "Zamir çözümleme"
    },
    {
        "id": "C004",
        "text": "Mehmet dün öldü. Bugün koştu.",
        "expected_subjects": ["Mehmet", "Mehmet"],
        "description": "Çelişki senaryosu (özne doğru tespit edilmeli)"
    },
]

def test_coreference_integration():
    """Coreference integration testleri"""
    builder = GraphBuilder()
    
    results = {
        'total': 0,
        'passed': 0,
        'failed': 0,
        'details': []
    }
    
    print("\n" + "="*70)
    print("COREFERENCE INTEGRATION TEST")
    print("="*70 + "\n")
    
    for test_case in test_cases:
        print(f"[{test_case['id']}] {test_case['description']}")
        print(f"Metin: \"{test_case['text']}\"")
        
        try:
            # Graf oluştur
            graph = builder.build_from_text(test_case['text'])
            
            # Entity'leri al
            entities = list(graph.entities.values())
            found_subjects = [e.name for e in entities]
            
            # Beklenen özne sayısı
            expected_count = len(set(test_case['expected_subjects']))
            found_count = len(found_subjects)
            
            # Doğrulama
            success = found_count == expected_count
            
            # Detaylar
            detail = {
                'id': test_case['id'],
                'success': success,
                'expected': test_case['expected_subjects'],
                'found': found_subjects,
                'entity_count': found_count
            }
            results['details'].append(detail)
            results['total'] += 1
            
            if success:
                results['passed'] += 1
                print(f"  ✅ BAŞARILI - Entity sayısı: {found_count}")
                print(f"  Bulunan özneler: {found_subjects}")
            else:
                results['failed'] += 1
                print(f"  ❌ BAŞARISIZ")
                print(f"  Beklenen entity sayısı: {expected_count}")
                print(f"  Bulunan entity sayısı: {found_count}")
                print(f"  Bulunan özneler: {found_subjects}")
            
        except Exception as e:
            results['failed'] += 1
            results['total'] += 1
            print(f"  ❌ HATA: {e}")
            detail = {
                'id': test_case['id'],
                'success': False,
                'error': str(e)
            }
            results['details'].append(detail)
        
        print()
    
    # Özet
    print("="*70)
    print("ÖZET")
    print("="*70)
    success_rate = (results['passed'] / results['total'] * 100) if results['total'] > 0 else 0
    print(f"Toplam: {results['total']}")
    print(f"Başarılı: {results['passed']}")
    print(f"Başarısız: {results['failed']}")
    print(f"Başarı Oranı: {success_rate:.1f}%")
    print("="*70)
    
    return results

if __name__ == "__main__":
    # Logger ayarları
    logger.remove()
    logger.add(sys.stderr, level="INFO")
    
    # Test çalıştır
    results = test_coreference_integration()
    
    # Exit code
    sys.exit(0 if results['failed'] == 0 else 1)
