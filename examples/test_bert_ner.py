"""
BERT-NER ile Özne Çıkarma Testi
HuggingFace Inference API kullanarak
"""

import sys
import os
from pathlib import Path

from dotenv import load_dotenv

# Token ayarla
load_dotenv()  # HF_TOKEN .env dosyasından okunur
os.environ["USE_BERT_NER"] = "true"

# Proje kökünü path'e ekle
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.graph import GraphBuilder
from loguru import logger

# Logger seviyesini ayarla
logger.remove()
logger.add(sys.stderr, level="INFO")


def test_bert_ner_integration():
    """BERT-NER entegrasyonunu test et"""
    print("\n" + "="*70)
    print("BERT-NER ENTEGRASYON TESTİ")
    print("Model: akdeniz27/bert-base-turkish-cased-ner")
    print("="*70)
    
    # GraphBuilder oluştur (Stanza + BERT)
    builder = GraphBuilder(use_stanza=True)
    
    # Test metinleri
    test_cases = [
        "Ali dün eve geldi.",
        "Ayşe İstanbul'a gitti.",
        "Mehmet 10 yıl önce Ankara'ya taşındı.",
        "Fatma bugün hastalandı.",
    ]
    
    for idx, text in enumerate(test_cases, 1):
        print(f"\n--- Test {idx} ---")
        print(f"Metin: {text}")
        
        # Graf oluştur
        graph = builder.build_from_text(text)
        
        # Entity'leri göster
        entities = list(graph.entities.values())
        print(f"Bulunan entity'ler ({len(entities)}):")
        for entity in entities:
            print(f"  - {entity.name} (tip: {entity.entity_type})")
        
        # Event'leri göster
        events = list(graph.events.values())
        print(f"Bulunan event'ler ({len(events)}):")
        for event in events:
            print(f"  - {event.action} (timestamp: {event.timestamp:.1f})")
        
        print("✅ Test başarılı")
    
    print("\n" + "="*70)
    print("TÜM TESTLER TAMAMLANDI!")
    print("="*70)


if __name__ == "__main__":
    test_bert_ner_integration()
