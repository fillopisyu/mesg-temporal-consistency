"""
spaCy Subject Extractor Test Script
SpacySubjectExtractor'ı test et
"""

import sys
from pathlib import Path

# Proje kökünü path'e ekle
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.graph.graphbuilder import GraphBuilder
from loguru import logger

# Test senaryoları
test_cases = [
    {
        "text": "Bugün Ali eve geldi.",
        "expected_subject": "Ali",
        "description": "Temporal expression filtering (Bugün ≠ özne)"
    },
    {
        "text": "Ali dün İstanbul'a gitti.",
        "expected_subject": "Ali",
        "description": "Proper noun detection"
    },
    {
        "text": "Ayşe yoruldu.",
        "expected_subject": "Ayşe",
        "description": "Simple subject extraction"
    },
    {
        "text": "Mehmet ve Ali koştu.",
        "expected_subject": "Mehmet",  # İlk varlık
        "description": "Multiple entities (ilk varlık alınır)"
    },
    {
        "text": "Dün kitap okudum.",
        "expected_subject": "kitap",  # veya None
        "description": "Temporal + object (zor case)"
    }
]

def test_spacy_extractor():
    """spaCy extractor'ı test et"""
    
    print("\n" + "="*70)
    print("SPACY SUBJECT EXTRACTOR TEST")
    print("="*70 + "\n")
    
    # GraphBuilder oluştur (spaCy enabled)
    try:
        builder = GraphBuilder(use_spacy=True)
        print("✅ GraphBuilder oluşturuldu (spaCy enabled)\n")
    except Exception as e:
        print(f"❌ GraphBuilder oluşturulamadı: {e}")
        print("\nspaCy model yüklemek için:")
        print("  python -m spacy download tr_core_news_lg")
        return
    
    # Test cases
    results = {'passed': 0, 'failed': 0}
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"[Test {i}] {test_case['description']}")
        print(f"  Metin: \"{test_case['text']}\"")
        print(f"  Beklenen: {test_case['expected_subject']}")
        
        try:
            # Graf oluştur
            graph = builder.build_from_text(test_case['text'])
            
            # Entity'leri al
            entities = list(graph.entities.values())
            
            if entities:
                found_subject = entities[0].name
                print(f"  Bulunan: {found_subject}")
                
                if found_subject == test_case['expected_subject']:
                    print(f"  ✅ BAŞARILI\n")
                    results['passed'] += 1
                else:
                    print(f"  ⚠️ Farklı entity bulundu\n")
                    results['failed'] += 1
            else:
                print(f"  ❌ Entity bulunamadı\n")
                results['failed'] += 1
        
        except Exception as e:
            print(f"  ❌ Hata: {e}\n")
            results['failed'] += 1
    
    # Özet
    total = results['passed'] + results['failed']
    success_rate = (results['passed'] / total * 100) if total > 0 else 0
    
    print("="*70)
    print("ÖZET")
    print("="*70)
    print(f"Toplam: {total}")
    print(f"Başarılı: {results['passed']}")
    print(f"Başarısız: {results['failed']}")
    print(f"Başarı Oranı: {success_rate:.1f}%")
    print("="*70)

if __name__ == "__main__":
    # Logger ayarları
    logger.remove()
    logger.add(sys.stderr, level="WARNING")  # Sadece warning
    
    test_spacy_extractor()
