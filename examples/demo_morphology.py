"""Morfolojik Analiz Modülü Demo"""

import sys
sys.path.append('.')

from src.morphology import MorphologyAnalyzer
from src.utils import setup_logging

# Loglama başlat
setup_logging(level="INFO")

def main():
    print("=" * 70)
    print(" MESG - MORFOLOJİK ANALİZ DEMO")
    print("=" * 70)
    print()
    
    # Analyzer oluştur
    analyzer = MorphologyAnalyzer(use_cache=True)
    
    # Test cümleleri
    test_sentences = [
        "Ali dün sabah koşmuştu ve çok yorulmuştu.",
        "Ayşe bugün markete gidiyor.",
        "Mehmet yarın İstanbul'a gidecek.",
        "Çocuklar parkta oynuyordu.",
        "Kitabı okumamıştım.",
    ]
    
    for i, sentence in enumerate(test_sentences, 1):
        print(f"\n{'─' * 70}")
        print(f"📝 Cümle {i}: {sentence}")
        print(f"{'─' * 70}")
        
        # Analiz et
        analysis = analyzer.analyze_sentence(sentence)
        
        # Fiilleri göster
        verbs = analysis.get_verbs()
        print(f"\n🔍 Bulunan Fiiller: {len(verbs)}")
        
        for verb in verbs:
            print(f"\n  📌 {verb.word}")
            print(f"     ├─ Kök: {verb.root}")
            print(f"     ├─ Zaman: {verb.tense.value}")
            print(f"     ├─ Görünüş: {verb.aspect.value}")
            print(f"     ├─ Kip: {verb.mood.value}")
            print(f"     ├─ Çatı: {verb.voice.value}")
            print(f"     ├─ Olumlu/Olumsuz: {verb.polarity.value}")
            print(f"     ├─ Şahıs: {verb.person.value}")
            print(f"     ├─ Zamansal Değer: {verb.temporal_value}")
            print(f"     ├─ Tahmini Süre: {verb.duration} saat")
            print(f"     ├─ Durum Fiili: {'Evet' if verb.is_stative else 'Hayır'}")
            print(f"     └─ Güven: {verb.confidence:.2f}")
        
        # Zamansal sıralama
        sequence = analysis.get_temporal_sequence()
        if len(sequence) > 1:
            print(f"\n⏱️  Zamansal Sıralama:")
            for verb in sequence:
                from src.morphology import TemporalMapper
                label = TemporalMapper.get_timeline_label(verb.temporal_value)
                print(f"     {verb.word} ({verb.temporal_value}) - {label}")
    
    # Cache istatistikleri
    print(f"\n\n{'=' * 70}")
    print(" 📊 CACHE İSTATİSTİKLERİ")
    print(f"{'=' * 70}")
    
    stats = analyzer.get_cache_stats()
    if stats:
        print(f"  • Toplam Boyut: {stats['size']} / {stats['max_size']}")
        print(f"  • Cache Hit: {stats['hits']}")
        print(f"  • Cache Miss: {stats['misses']}")
        print(f"  • Hit Rate: {stats['hit_rate']:.2f}%")
    
    print(f"\n{'=' * 70}")
    print(" ✅ DEMO TAMAMLANDI")
    print(f"{'=' * 70}\n")


if __name__ == "__main__":
    main()










