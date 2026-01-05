"""
LLM Temporal Consistency Evaluator
LLM'lerin ürettiği metinlerdeki zamansal tutarlılığı test eder

Kullanım:
    python tests/benchmark/llm_evaluator.py --llm gpt-4 --samples 50
"""

import json
import sys
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass
import argparse

# Proje kökünü path'e ekle
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.graph import GraphBuilder
from src.constraints import ConstraintSolver
from loguru import logger


@dataclass
class LLMTestCase:
    """LLM test case"""
    id: str
    llm_model: str
    prompt: str
    llm_output: str
    expected_consistent: bool
    human_annotation: Optional[Dict] = None


class LLMTemporalEvaluator:
    """
    LLM üretimlerini zamansal tutarlılık açısından değerlendir
    
    İş akışı:
    1. LLM'den metin üret (veya hazır metin al)
    2. MESG sistemi ile analiz et
    3. Tutarsızlıkları tespit et
    4. İnsan değerlendirmesi ile karşılaştır
    """
    
    def __init__(self):
        self.builder = GraphBuilder(use_stanza=True)
        self.solver = ConstraintSolver()
        
    def evaluate_llm_output(self, text: str) -> Dict:
        """
        LLM çıktısını değerlendir
        
        Returns:
            {
                'is_consistent': bool,
                'violations': [...],
                'graph_stats': {...}
            }
        """
        logger.info(f"Evaluating text: {text[:50]}...")
        
        # Graf oluştur
        graph = self.builder.build_from_text(text)
        
        # Tutarsızlık kontrol et
        violations = self.solver.check_graph(graph)
        
        # Sonuç
        result = {
            'is_consistent': len(violations) == 0,
            'violations': [
                {
                    'rule': v.rule_name,
                    'severity': v.severity,
                    'message': v.message,
                    'entity': v.entity
                }
                for v in violations
            ],
            'graph_stats': {
                'entities': len(list(graph.entities.values())),
                'events': len(list(graph.events.values())),
                'states': len(list(graph.states.values()))
            }
        }
        
        return result
    
    def run_benchmark(self, test_cases: List[LLMTestCase]) -> Dict:
        """
        Toplu test çalıştır
        
        Returns:
            {
                'total': 100,
                'correct': 87,
                'accuracy': 0.87,
                'by_llm': {...}
            }
        """
        results = {
            'total': len(test_cases),
            'correct': 0,
            'false_positive': 0,
            'false_negative': 0,
            'by_llm': {}
        }
        
        for test in test_cases:
            logger.info(f"Testing {test.id}...")
            
            # Sistem değerlendirmesi
            eval_result = self.evaluate_llm_output(test.llm_output)
            system_consistent = eval_result['is_consistent']
            
            # İnsan değerlendirmesi ile karşılaştır
            human_consistent = test.expected_consistent
            
            # Doğruluk kontrolü
            if system_consistent == human_consistent:
                results['correct'] += 1
            elif system_consistent and not human_consistent:
                results['false_positive'] += 1  # Sistem tutarlı dedi, ama değilmiş
            else:
                results['false_negative'] += 1  # Sistem tutarsız dedi, ama tutarlıymış
            
            # LLM bazlı istatistik
            if test.llm_model not in results['by_llm']:
                results['by_llm'][test.llm_model] = {
                    'total': 0,
                    'correct': 0,
                    'llm_errors_detected': 0
                }
            
            results['by_llm'][test.llm_model]['total'] += 1
            if system_consistent == human_consistent:
                results['by_llm'][test.llm_model]['correct'] += 1
            
            if not human_consistent and not system_consistent:
                results['by_llm'][test.llm_model]['llm_errors_detected'] += 1
        
        # Metrikler
        results['accuracy'] = results['correct'] / results['total']
        results['precision'] = results['correct'] / (results['correct'] + results['false_positive'])
        results['recall'] = results['correct'] / (results['correct'] + results['false_negative'])
        
        return results
    
    def print_report(self, results: Dict):
        """Sonuç raporunu yazdır"""
        print("\n" + "="*70)
        print("LLM TEMPORAL CONSISTENCY EVALUATION REPORT")
        print("="*70)
        
        print(f"\n📊 GENEL SONUÇLAR:")
        print(f"  Toplam Test: {results['total']}")
        print(f"  Doğru: {results['correct']}")
        print(f"  Accuracy: {results['accuracy']*100:.1f}%")
        print(f"  Precision: {results['precision']*100:.1f}%")
        print(f"  Recall: {results['recall']*100:.1f}%")
        
        print(f"\n⚠️ HATA ANALİZİ:")
        print(f"  False Positive: {results['false_positive']} (Gereksiz alarm)")
        print(f"  False Negative: {results['false_negative']} (Kaçan hata)")
        
        print(f"\n🤖 LLM BAZLI SONUÇLAR:")
        for llm, stats in results['by_llm'].items():
            accuracy = stats['correct'] / stats['total'] * 100
            detection_rate = stats['llm_errors_detected'] / stats['total'] * 100
            print(f"\n  {llm}:")
            print(f"    Test Sayısı: {stats['total']}")
            print(f"    Doğru Tespit: {stats['correct']} ({accuracy:.1f}%)")
            print(f"    LLM Hatası Bulundu: {stats['llm_errors_detected']} ({detection_rate:.1f}%)")
        
        print("\n" + "="*70)


def load_llm_test_dataset(json_path: Path) -> List[LLMTestCase]:
    """LLM test veri setini yükle"""
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    test_cases = []
    for tc in data.get('test_cases', []):
        test_cases.append(LLMTestCase(
            id=tc['id'],
            llm_model=tc['source_llm'],
            prompt=tc.get('prompt', ''),
            llm_output=tc['llm_output'],
            expected_consistent=tc['expected']['is_consistent'],
            human_annotation=tc.get('human_annotation')
        ))
    
    return test_cases


def main():
    """Ana fonksiyon"""
    parser = argparse.ArgumentParser(description="LLM Temporal Consistency Evaluator")
    parser.add_argument(
        '--dataset',
        type=str,
        default='tests/benchmark/datasets/llm_outputs.json',
        help='LLM çıktıları JSON dosyası'
    )
    
    args = parser.parse_args()
    
    # Logger ayarla
    logger.remove()
    logger.add(sys.stderr, level="INFO")
    
    # Veri setini yükle
    dataset_path = Path(args.dataset)
    if not dataset_path.exists():
        logger.error(f"Veri seti bulunamadı: {dataset_path}")
        logger.info("Örnek veri seti oluşturuluyor...")
        create_sample_dataset(dataset_path)
        return
    
    test_cases = load_llm_test_dataset(dataset_path)
    logger.info(f"{len(test_cases)} test case yüklendi")
    
    # Evaluator oluştur
    evaluator = LLMTemporalEvaluator()
    
    # Testi çalıştır
    results = evaluator.run_benchmark(test_cases)
    
    # Rapor yazdır
    evaluator.print_report(results)


def create_sample_dataset(output_path: Path):
    """Örnek veri seti oluştur"""
    sample_data = {
        "metadata": {
            "dataset_name": "LLM Temporal Consistency Sample",
            "description": "LLM üretimlerinin zamansal tutarlılık testi",
            "created_date": "2026-01-05"
        },
        "test_cases": [
            {
                "id": "LLM_GPT_001",
                "source_llm": "GPT-4",
                "prompt": "Bir kişinin sabah rutinini anlat",
                "llm_output": "Ali sabah 8'de uyandı. Saat 7'de kahvaltı yaptı. 9'da işe gitti.",
                "expected": {
                    "is_consistent": False,
                    "violations": ["Kahvaltı uyanmadan önce yapılamaz"]
                },
                "human_annotation": {
                    "annotator": "test",
                    "is_consistent": False
                }
            },
            {
                "id": "LLM_GPT_002",
                "source_llm": "GPT-4",
                "prompt": "Bir günlük yaşam hikayesi",
                "llm_output": "Ayşe sabah kalktı. Kahvaltı yaptı. İşe gitti. Akşam eve döndü.",
                "expected": {
                    "is_consistent": True,
                    "violations": []
                },
                "human_annotation": {
                    "annotator": "test",
                    "is_consistent": True
                }
            }
        ]
    }
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(sample_data, f, ensure_ascii=False, indent=2)
    
    logger.info(f"Örnek veri seti oluşturuldu: {output_path}")


if __name__ == "__main__":
    main()
