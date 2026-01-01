"""
Stanza Dependency Parser Test Script
"""

import sys
from pathlib import Path

# Proje kökünü path'e ekle
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from loguru import logger

# Test senaryoları
TEST_CASES = [
    # (cümle, beklenen_özne, açıklama)
    ("Bugün Ali geldi.", "Ali", "Temporal filtering: Bugün ≠ özne"),
    ("Ali dün İstanbul'a gitti.", "Ali", "Proper noun detection"),
    ("Ayşe yoruldu.", "Ayşe", "Simple subject"),
    ("Kitap masada duruyor.", "Kitap", "Common noun subject"),
    ("Geldim.", None, "Null subject (gizli özne)"),
    ("O koştu.", "O", "Pronoun subject"),
    ("Ali Mehmet'e baktı.", "Ali", "Subject vs object distinction"),
]


def test_stanza_parser():
    """Stanza parser test"""
    
    print("\n" + "="*70)
    print("STANZA DEPENDENCY PARSER TEST")
    print("="*70 + "\n")
    
    try:
        from src.graph.stanza_parser import StanzaSubjectExtractor
        extractor = StanzaSubjectExtractor()
        
        if not extractor.is_available():
            print("Stanza modeli yükleniyor (ilk seferde ~1-2 dk sürebilir)...")
        
        print(f"Stanza kullanilabilir: {extractor.is_available()}\n")
        
    except Exception as e:
        print(f"Stanza yüklenemedi: {e}")
        print("\nStanza kurmak için: pip install stanza")
        return
    
    # Her test case için
    results = {'passed': 0, 'failed': 0}
    
    for sentence, expected, description in TEST_CASES:
        print(f"[Test] {description}")
        print(f"  Cümle: \"{sentence}\"")
        print(f"  Beklenen: {expected}")
        
        # Parse et
        subjects, subj_type, conf = extractor.extract_subject(sentence)
        found = subjects[0] if subjects else None
        
        print(f"  Bulunan: {found} (type={subj_type}, conf={conf:.2f})")
        
        # Karşılaştır
        if expected is None:
            # Gizli özne test
            success = (found is None or subj_type == 'null_subject')
        else:
            success = (found == expected)
        
        if success:
            print(f"  ✅ BAŞARILI\n")
            results['passed'] += 1
        else:
            print(f"  ❌ BAŞARISIZ\n")
            results['failed'] += 1
    
    # Özet
    total = results['passed'] + results['failed']
    rate = (results['passed'] / total * 100) if total > 0 else 0
    
    print("="*70)
    print("ÖZET")
    print("="*70)
    print(f"Toplam: {total}")
    print(f"Başarılı: {results['passed']}")
    print(f"Başarısız: {results['failed']}")
    print(f"Başarı Oranı: {rate:.1f}%")
    print("="*70)
    
    # Detaylı parse örneği
    print("\n\nDETAYLI PARSE ÖRNEĞİ:")
    print("-"*50)
    
    sample = "Bugün Ali eve geldi."
    relations = extractor.get_grammatical_relations(sample)
    
    print(f"Cümle: \"{sample}\"")
    print(f"Subject: {relations['subject']}")
    print(f"Object: {relations['object']}")
    print(f"Verb: {relations['verb']}")
    print(f"Temporal: {relations['temporal']}")
    print("\nTokenlar:")
    for text, upos, deprel in relations['tokens']:
        print(f"  {text:15} {upos:10} {deprel}")


def test_graph_builder_stanza():
    """GraphBuilder Stanza entegrasyonu test"""
    
    print("\n\n" + "="*70)
    print("GRAPHBUILDER + STANZA TEST")
    print("="*70 + "\n")
    
    try:
        from src.graph.graph_builder import GraphBuilder
        
        # Stanza ile GraphBuilder
        builder = GraphBuilder(use_stanza=True)
        print(f"Stanza aktif: {builder.use_stanza}")
        
        # Test
        text = "Bugün Ali eve geldi. Yorgundu."
        print(f"\nMetin: \"{text}\"")
        
        graph = builder.build_from_text(text)
        
        print(f"\nGraf oluşturuldu:")
        print(f"  Entity sayısı: {len(graph.entities)}")
        print(f"  Event sayısı: {len(graph.events)}")
        print(f"  State sayısı: {len(graph.states)}")
        
        print("\nEntity'ler:")
        for entity in graph.entities.values():
            print(f"  - {entity.name} (type={entity.entity_type})")
        
        print("\n✅ GraphBuilder + Stanza çalışıyor!")
        
    except Exception as e:
        import traceback
        print(f"❌ Hata: {e}")
        traceback.print_exc()


if __name__ == "__main__":
    # Logger ayarları
    logger.remove()
    logger.add(sys.stderr, level="WARNING")
    
    test_stanza_parser()
    test_graph_builder_stanza()
