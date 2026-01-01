"""
MESG Performans Benchmark Testi
Test sonuçlarından yola çıkarak performans metriklerini ölçer
"""

import sys
from pathlib import Path
import time
import statistics
from datetime import datetime

# Proje kökünü path'e ekle
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from loguru import logger
from src.morphology.analyzer import MorphologyAnalyzer
from src.graph.graph_builder import GraphBuilder
from src.constraints.constraint_solver import ConstraintSolver

# Logger'ı kapat (sadece sonuçlar görünsün)
logger.remove()


def benchmark_morphology():
    """Morfoloji performans testi"""
    print("\n" + "="*70)
    print("  📊 MORFOLOJI PERFORMANS BENCHMARK")
    print("="*70)
    
    analyzer = MorphologyAnalyzer()
    
    # Test kelimeleri (farklı zorluk seviyelerinde)
    test_words = [
        # Basit
        "gel", "gitti", "koştu", "yedi",
        # Orta
        "geldim", "koştular", "yiyeceksin", "gördüm",
        # Zor
        "gelmiştim", "koşturulmuş", "yedirilecekmiş", "görünmüştü",
        # Çok Zor
        "geldirilmiştim", "koşturulamamıştı", "yedirebilecekmiş"
    ]
    
    times = []
    cache_hits = 0
    
    # Isınma (cache doldurma)
    for word in test_words[:5]:
        analyzer.analyze_word(word)
    
    # Gerçek test
    for word in test_words:
        start = time.perf_counter()
        result = analyzer.analyze_word(word)
        elapsed = (time.perf_counter() - start) * 1000  # ms
        times.append(elapsed)
        
        if result and result[0].confidence > 0.9:
            cache_hits += 1
    
    # Cache stats
    cache_stats = analyzer.get_cache_stats()
    
    print(f"\n  Kelime Sayısı: {len(test_words)}")
    print(f"  Ortalama Süre: {statistics.mean(times):.2f} ms")
    print(f"  Median: {statistics.median(times):.2f} ms")
    print(f"  Min: {min(times):.2f} ms")
    print(f"  Max: {max(times):.2f} ms")
    print(f"  StdDev: {statistics.stdev(times):.2f} ms" if len(times) > 1 else "")
    
    if cache_stats:
        hit_rate = (cache_stats['hits'] / max(cache_stats['hits'] + cache_stats['misses'], 1)) * 100
        print(f"\n  Cache Stats:")
        print(f"    Hit Rate: {hit_rate:.1f}%")
        print(f"    Total Entries: {cache_stats['size']}")
    
    return {
        'mean': statistics.mean(times),
        'median': statistics.median(times),
        'min': min(times),
        'max': max(times)
    }


def benchmark_graph_construction():
    """Graf oluşturma performans testi"""
    print("\n" + "="*70)
    print("  📊 GRAF OLUŞTURMA PERFORMANS BENCHMARK")
    print("="*70)
    
    builder = GraphBuilder(use_stanza=True)
    
    # Farklı uzunlukta metinler
    test_texts = [
        # 1 cümle
        "Ali geldi.",
        # 2 cümle
        "Ali eve geldi. Yoruldu.",
        # 3 cümle
        "Ali dün eve geldi. Yorgundu. Uyudu.",
        # 5 cümle
        "Ali dün İstanbul'a gitti. Otelde kaldı. Sabah kahvaltı etti. Müze gezdi. Akşam döndü.",
        # 7 cümle (karmaşık)
        "Ali sabah erkenden kalktı. Kahvaltı yaptı. İşe gitti. Öğlen yemek yedi. Toplantıya katıldı. Akşam eve döndü. Yorgun düştü.",
    ]
    
    results = []
    
    for i, text in enumerate(test_texts, 1):
        sentence_count = text.count('.') 
        
        start = time.perf_counter()
        graph = builder.build_from_text(text)
        elapsed = (time.perf_counter() - start) * 1000
        
        results.append({
            'sentences': sentence_count,
            'time': elapsed,
            'entities': len(graph.entities),
            'events': len(graph.events),
            'states': len(graph.states),
            'edges': graph.graph.number_of_edges()
        })
        
        print(f"\n  Test {i} ({sentence_count} cümle):")
        print(f"    Süre: {elapsed:.2f} ms")
        print(f"    Entity: {len(graph.entities)}, Event: {len(graph.events)}, State: {len(graph.states)}")
        print(f"    Edges: {graph.graph.number_of_edges()}")
        print(f"    Throughput: {sentence_count / (elapsed/1000):.1f} cümle/sn")
    
    # Ortalama throughput
    avg_time_per_sentence = statistics.mean([r['time'] / r['sentences'] for r in results])
    print(f"\n  Ortalama (cümle başına): {avg_time_per_sentence:.2f} ms")
    
    return results


def benchmark_constraint_checking():
    """Kısıt kontrolü performans testi"""
    print("\n" + "="*70)
    print("  📊 KISIT KONTROLÜ PERFORMANS BENCHMARK")
    print("="*70)
    
    builder = GraphBuilder(use_stanza=True)
    solver = ConstraintSolver()
    
    test_cases = [
        # Tutarlı
        ("Ali geldi. Ali uyudu.", False),
        # Çelişkili
        ("Ali öldü. Ali koştu.", True),
        # Karmaşık tutarlı
        ("Ali koştu. Yoruldu. Dinlendi. Tekrar koştu.", False),
        # Karmaşık çelişkili
        ("Ali uyudu. Ali aynı anda konuştu.", True),
    ]
    
    times = []
    
    for text, expected_violation in test_cases:
        # Graf oluştur
        start_graph = time.perf_counter()
        graph = builder.build_from_text(text)
        graph_time = (time.perf_counter() - start_graph) * 1000
        
        # Kısıt kontrolü
        start_constraint = time.perf_counter()
        violations = solver.check_graph(graph)
        constraint_time = (time.perf_counter() - start_constraint) * 1000
        
        times.append(constraint_time)
        
        has_violation = len(violations) > 0
        status = "✅" if has_violation == expected_violation else "❌"
        
        print(f"\n  {status} \"{text[:50]}...\"")
        print(f"    Graf: {graph_time:.2f} ms, Kısıt: {constraint_time:.2f} ms")
        print(f"    İhlal: {len(violations)}, Beklenen: {expected_violation}")
    
    print(f"\n  Ortalama Kısıt Kontrolü: {statistics.mean(times):.2f} ms")
    
    return {
        'mean': statistics.mean(times),
        'median': statistics.median(times)
    }


def benchmark_end_to_end():
    """Uçtan uca performans testi"""
    print("\n" + "="*70)
    print("  📊 UÇTAN UCA SİSTEM BENCHMARK")
    print("="*70)
    
    builder = GraphBuilder(use_stanza=True)
    solver = ConstraintSolver()
    
    # Gerçekçi test senaryoları
    scenarios = [
        {
            'name': 'Basit Çelişki',
            'text': 'Ali dün öldü. Ali bugün koştu.',
            'expected_violations': 1
        },
        {
            'name': 'Karmaşık Tutarlı Hikaye',
            'text': 'Ali sabah kalktı. Kahvaltı etti. İşe gitti. Akşam eve döndü. Yoruldu. Uyudu.',
            'expected_violations': 0
        },
        {
            'name': 'Çoklu Çelişki',
            'text': 'Ali öldü. Ali konuştu. Ali yemek yedi. Ali koştu.',
            'expected_violations': 3  # Ölü iken 3 eylem
        }
    ]
    
    for scenario in scenarios:
        print(f"\n  📝 Senaryo: {scenario['name']}")
        print(f"     Metin: \"{scenario['text']}\"")
        
        # Toplam süre ölç
        start = time.perf_counter()
        
        # Graf oluştur
        graph = builder.build_from_text(scenario['text'])
        
        # Kısıt kontrolü
        violations = solver.check_graph(graph)
        
        total_time = (time.perf_counter() - start) * 1000
        
        # Sonuç
        correct = len(violations) == scenario['expected_violations']
        status = "✅ DOĞRU" if correct else "❌ YANLIŞ"
        
        print(f"     {status}")
        print(f"     Toplam Süre: {total_time:.2f} ms")
        print(f"     Tespit: {len(violations)} ihlal (Beklenen: {scenario['expected_violations']})")
        
        if violations:
            for v in violations:
                print(f"       - {v.message}")


def benchmark_accuracy_tests():
    """Doğruluk testleri"""
    print("\n" + "="*70)
    print("  📊 DOĞRULUK TESTLERİ")
    print("="*70)
    
    builder = GraphBuilder(use_stanza=True)
    solver = ConstraintSolver()
    
    # Kritik test vakaları
    test_cases = [
        # Ölüm tespiti varyasyonları
        {
            'text': 'Ali öldü. Ali koştu.',
            'should_detect': True,
            'category': 'Doğrudan ölüm ifadesi'
        },
        {
            'text': 'Ali can verdi. Ali konuştu.',
            'should_detect': True,
            'category': 'Dolaylı ölüm ifadesi'
        },
        {
            'text': 'Ali gözlerini hayata yumdu. Ali yürüdü.',
            'should_detect': True,
            'category': 'Edebi ölüm ifadesi'
        },
        # Tutarlı durumlar
        {
            'text': 'Ali koştu. Ali yoruldu.',
            'should_detect': False,
            'category': 'Nedensel tutarlılık'
        },
        {
            'text': 'Ali yemek yedi. Ali tok oldu.',
            'should_detect': False,
            'category': 'Commonsense tutarlılık'
        },
        # Karmaşık senaryolar
        {
            'text': 'Ali uyudu. Dinlendi. Uyandı. Koştu.',
            'should_detect': False,
            'category': 'Durum değişimi'
        }
    ]
    
    correct = 0
    total = len(test_cases)
    
    for tc in test_cases:
        graph = builder.build_from_text(tc['text'])
        violations = solver.check_graph(graph)
        
        detected = len(violations) > 0
        is_correct = detected == tc['should_detect']
        
        if is_correct:
            correct += 1
        
        status = "✅" if is_correct else "❌"
        print(f"\n  {status} [{tc['category']}]")
        print(f"     \"{tc['text']}\"")
        print(f"     Tespit: {detected}, Beklenen: {tc['should_detect']}")
        
        if violations and detected:
            print(f"     İhlal: {violations[0].message}")
    
    accuracy = (correct / total) * 100
    print(f"\n  Doğruluk: {correct}/{total} ({accuracy:.1f}%)")
    
    return accuracy


def main():
    """Ana benchmark fonksiyonu"""
    print("\n" + "="*70)
    print("  🚀 MESG PERFORMANS VE DOĞRULUK BENCHMARK'I")
    print("  " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("="*70)
    
    # Performans testleri
    morph_results = benchmark_morphology()
    graph_results = benchmark_graph_construction()
    constraint_results = benchmark_constraint_checking()
    
    # Uçtan uca testler
    benchmark_end_to_end()
    
    # Doğruluk testleri
    accuracy = benchmark_accuracy_tests()
    
    # Özet
    print("\n" + "="*70)
    print("  📈 GENEL ÖZET")
    print("="*70)
    print(f"\n  Performans:")
    print(f"    Morfoloji (ortalama): {morph_results['mean']:.2f} ms")
    print(f"    Kısıt Kontrolü: {constraint_results['mean']:.2f} ms")
    
    print(f"\n  Doğruluk:")
    print(f"    Sistem Doğruluğu: {accuracy:.1f}%")
    
    print(f"\n  💡 Öneriler:")
    if morph_results['mean'] > 10:
        print(f"    ⚠️ Morfoloji yavaş (>{morph_results['mean']:.0f}ms) - Cache optimize et")
    if constraint_results['mean'] > 20:
        print(f"    ⚠️ Kısıt kontrolü yavaş - Rule engine optimize et")
    if accuracy < 90:
        print(f"    ⚠️ Doğruluk düşük (%{accuracy:.0f}) - State detection iyileştir")
    else:
        print(f"    ✅ Sistem performansı iyi!")
    
    print("="*70)


if __name__ == "__main__":
    main()
