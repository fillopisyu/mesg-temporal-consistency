"""
TimeBench Temporal NLI Test
Test MESG sisteminin temporal contradiction detection kabiliyetini
"""
import json
import sys
from pathlib import Path
from loguru import logger

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.graph.graph_builder import GraphBuilder
from src.constraints.constraint_solver import ConstraintSolver


def load_timebench_dataset(filepath: Path):
    """TimeBench dataset yükle"""
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data['test_cases']


def test_temporal_nli(test_case: dict, builder: GraphBuilder, solver: ConstraintSolver):
    """Tek bir TimeBench test case'ini test et"""
    # Premise + Hypothesis birleştir
    combined_text = f"{test_case['premise']} {test_case['hypothesis']}"
    
    # Graf oluştur
    mesg = builder.build_from_text(combined_text)
    
    # Kısıt kontrolü
    violations = solver.check_graph(mesg)
    
    # Sonuç
    has_violations = len(violations) > 0
    expected_label = test_case['label']
    expected_consistent = test_case['expected']['is_consistent']
    
    # Beklenen: Contradiction → ihlal olmalı
    # Entailment/Neutral → ihlal olmamalı
    
    if expected_label == "Contradiction":
        # Çelişki var, ihlal bulmalıyız
        is_correct = has_violations
    else:
        # Entailment/Neutral, ihlal bulmamalıyız
        is_correct = not has_violations
    
    return {
        'test_id': test_case['id'],
        'label': expected_label,
        'violations_found': len(violations),
        'expected_consistent': expected_consistent,
        'is_correct': is_correct,
        'violations': [{'rule': v.rule_id, 'message': v.message} for v in violations]
    }


def run_timebench_test(dataset_path: str, max_tests: int = 50):
    """TimeBench test suite çalıştır"""
    logger.info(f"📊 TimeBench Temporal NLI Test Başlıyor...")
    logger.info(f"Dataset: {dataset_path}")
    
    # Dataset yükle
    test_cases = load_timebench_dataset(Path(dataset_path))
    test_cases = test_cases[:max_tests]  # İlk N test
    logger.info(f"✅ {len(test_cases)} test case yüklendi")
    
    # MESG hazırla
    builder = GraphBuilder()
    solver = ConstraintSolver()
    
    # Test et
    results = []
    for test_case in test_cases:
        try:
            result = test_temporal_nli(test_case, builder, solver)
            results.append(result)
            
            status = "✅" if result['is_correct'] else "❌"
            logger.info(f"{status} {result['test_id']} ({result['label']}) - " +
                       f"Violations: {result['violations_found']}")
        except Exception as e:
            logger.error(f"❌ {test_case['id']} HATA: {e}")
            results.append({
                'test_id': test_case['id'],
                'label': test_case['label'],
                'is_correct': False,
                'error': str(e)
            })
    
    # Analiz
    print("\n" + "="*70)
    print("TIMEBENCH TEMPORAL NLI TEST RESULTS")
    print("="*70)
    
    total = len(results)
    correct = sum(1 for r in results if r['is_correct'])
    accuracy = (correct / total) * 100 if total > 0 else 0
    
    # Label bazında analiz
    contradiction_tests = [r for r in results if r['label'] == 'Contradiction']
    entailment_tests = [r for r in results if r['label'] == 'Entailment']
    neutral_tests = [r for r in results if r['label'] == 'Neutral']
    
    contradiction_acc = (sum(1 for r in contradiction_tests if r['is_correct']) / len(contradiction_tests) * 100) if contradiction_tests else 0
    entailment_acc = (sum(1 for r in entailment_tests if r['is_correct']) / len(entailment_tests) * 100) if entailment_tests else 0
    neutral_acc = (sum(1 for r in neutral_tests if r['is_correct']) / len(neutral_tests) * 100) if neutral_tests else 0
    
    print(f"\n📊 GENEL SONUÇLAR:")
    print(f"  Toplam Test: {total}")
    print(f"  Doğru: {correct}")
    print(f"  Hatalı: {total - correct}")
    print(f"  Accuracy: {accuracy:.1f}%")
    
    print(f"\n📋 LABEL BAZINDA ACCURACY:")
    print(f"  Contradiction (Çelişki): {len(contradiction_tests)} test, {contradiction_acc:.1f}% accuracy")
    print(f"    → MESG bu çelişkileri tespit edebildi mi?")
    print(f"  Entailment (Gerektirme): {len(entailment_tests)} test, {entailment_acc:.1f}% accuracy")
    print(f"  Neutral (Nötr): {len(neutral_tests)} test, {neutral_acc:.1f}% accuracy")
    
    print("\n" + "="*70)
    
    # Hata analizi
    errors = [r for r in results if not r['is_correct']]
    if errors:
        print(f"\n⚠️ HATA ANALİZİ ({len(errors)} hata):")
        for err in errors[:5]:  # İlk 5 hata
            print(f"  - {err['test_id']}: {err['label']}")
            if 'error' in err:
                print(f"    Hata: {err['error']}")
    
    return results


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="TimeBench Temporal NLI Test")
    parser.add_argument(
        '--dataset',
        type=str,
        default='tests/benchmark/datasets/timebench_turkish.json',
        help='TimeBench dataset path'
    )
    parser.add_argument(
        '--max-tests',
        type=int,
        default=50,
        help='Maximum number of tests to run'
    )
    
    args = parser.parse_args()
    
    # Logger
    logger.remove()
    logger.add(sys.stderr, level="INFO")
    
    # Test çalıştır
    results = run_timebench_test(args.dataset, args.max_tests)
