"""
MESG Benchmark Runner
Akademik Belge Bölüm 7: Değerlendirme Sistemi

Kullanım:
    python tests/benchmark/benchmark_runner.py
    python tests/benchmark/benchmark_runner.py --category temporal_extraction
    python tests/benchmark/benchmark_runner.py --output latex
"""

import json
import sys
from pathlib import Path
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass, field
from collections import defaultdict
import argparse

# Proje kökünü path'e ekle
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.graph import GraphBuilder
from src.constraints import ConstraintSolver
from loguru import logger


@dataclass
class TestResult:
    """Tek bir test sonucu"""
    test_id: str
    category: str
    success: bool
    expected: Any
    actual: Any
    error: str = ""
    execution_time: float = 0.0


@dataclass
class CategoryMetrics:
    """Kategori bazlı metrikler"""
    category: str
    total: int = 0
    correct: int = 0
    tp: int = 0  # True Positive
    fp: int = 0  # False Positive
    tn: int = 0  # True Negative
    fn: int = 0  # False Negative
    errors: List[str] = field(default_factory=list)
    
    @property
    def accuracy(self) -> float:
        """Doğruluk oranı"""
        if self.total == 0:
            return 0.0
        return self.correct / self.total
    
    @property
    def precision(self) -> float:
        """Kesinlik (Precision)"""
        denominator = self.tp + self.fp
        if denominator == 0:
            return 0.0
        return self.tp / denominator
    
    @property
    def recall(self) -> float:
        """Kapsama (Recall)"""
        denominator = self.tp + self.fn
        if denominator == 0:
            return 0.0
        return self.tp / denominator
    
    @property
    def f1_score(self) -> float:
        """F1 Skoru"""
        p = self.precision
        r = self.recall
        if p + r == 0:
            return 0.0
        return 2 * (p * r) / (p + r)


class BenchmarkRunner:
    """Ana benchmark çalıştırıcı"""
    
    def __init__(self, use_stanza: bool = True):
        """
        Args:
            use_stanza: Stanza kullan (PRO-DROP için gerekli)
        """
        self.builder = GraphBuilder(use_stanza=use_stanza)
        self.solver = ConstraintSolver()
        self.results: List[TestResult] = []
        
    def load_dataset(self, json_path: Path) -> List[Dict]:
        """JSON veri setini yükle"""
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data.get('test_cases', [])
    
    def run_temporal_extraction_test(self, test_case: Dict) -> TestResult:
        """Temporal extraction testini çalıştır"""
        test_id = test_case['id']
        text = test_case['text']
        expected = test_case['expected']
        
        try:
            # Graf oluştur
            graph = self.builder.build_from_text(text)
            
            # Event node'ları al
            events = list(graph.events.values())
            
            if not events:
                return TestResult(
                    test_id=test_id,
                    category='temporal_extraction',
                    success=False,
                    expected=expected,
                    actual=None,
                    error="Event bulunamadı"
                )
            
            # İlk event'in timestamp'ini kontrol et
            event = events[0]
            actual_offset = event.timestamp
            expected_offset = expected['offset_days']
            
            # Tolerans: ±0.1 gün
            success = abs(actual_offset - expected_offset) < 0.1
            
            return TestResult(
                test_id=test_id,
                category='temporal_extraction',
                success=success,
                expected=expected_offset,
                actual=actual_offset
            )
            
        except Exception as e:
            return TestResult(
                test_id=test_id,
                category='temporal_extraction',
                success=False,
                expected=expected,
                actual=None,
                error=str(e)
            )
    
    def run_state_detection_test(self, test_case: Dict) -> TestResult:
        """State detection testini çalıştır"""
        test_id = test_case['id']
        text = test_case['text']
        expected = test_case['expected']
        
        try:
            # Graf oluştur
            graph = self.builder.build_from_text(text)
            
            # State node'ları al
            expected_states = set(expected['states'])
            actual_states = {state.state_name for state in graph.states.values()}
            
            # İstenilen state'ler bulundu mu?
            found_states = expected_states & actual_states
            success = len(found_states) == len(expected_states)
            
            return TestResult(
                test_id=test_id,
                category='state_detection',
                success=success,
                expected=list(expected_states),
                actual=list(actual_states)
            )
            
        except Exception as e:
            return TestResult(
                test_id=test_id,
                category='state_detection',
                success=False,
                expected=expected,
                actual=None,
                error=str(e)
            )
    
    def run_temporal_consistency_test(self, test_case: Dict) -> TestResult:
        """Temporal consistency testini çalıştır"""
        test_id = test_case['id']
        text = test_case['text']
        expected = test_case['expected']
        
        try:
            # Graf oluştur
            graph = self.builder.build_from_text(text)
            
            # Constraint solver ile çelişki kontrol et
            violations = self.solver.check_graph(graph)
            
            # Çelişki var mı?
            has_violation = len(violations) > 0
            expected_inconsistent = not expected['is_consistent']
            
            # Beklenen sonuç ile gerçek sonuç eşleşiyor mu?
            success = has_violation == expected_inconsistent
            
            return TestResult(
                test_id=test_id,
                category='temporal_consistency',
                success=success,
                expected=expected['is_consistent'],
                actual=not has_violation,  # violation varsa inconsistent
                error="" if not violations else str(violations[0])
            )
            
        except Exception as e:
            return TestResult(
                test_id=test_id,
                category='temporal_consistency',
                success=False,
                expected=expected,
                actual=None,
                error=str(e)
            )
    
    def run_entity_tracking_test(self, test_case: Dict) -> TestResult:
        """Entity tracking (PRO-DROP) testini çalıştır"""
        test_id = test_case['id']
        text = test_case['text']
        expected = test_case['expected']
        
        try:
            # Graf oluştur
            graph = self.builder.build_from_text(text)
            
            # Cümle başına entity kontrolü
            expected_sentences = expected['sentences']
            
            # Event'leri sırayla al
            events = sorted(graph.events.values(), key=lambda e: e.timestamp)
            
            if len(events) < len(expected_sentences):
                return TestResult(
                    test_id=test_id,
                    category='entity_tracking',
                    success=False,
                    expected=expected_sentences,
                    actual=events,
                    error=f"Event sayısı yetersiz: {len(events)} < {len(expected_sentences)}"
                )
            
            # Her event için entity kontrolü
            correct_count = 0
            for event, expected_sent in zip(events, expected_sentences):
                # Event'in entity'sini bul
                entity_edges = [
                    e for e in graph.edges 
                    if e.target_id == event.id and e.edge_type.name == 'PERFORMS'
                ]
                
                if entity_edges:
                    entity_id = entity_edges[0].source_id
                    entity = graph.entities.get(entity_id)
                    if entity and entity.name == expected_sent['subject']:
                        correct_count += 1
            
            success = correct_count == len(expected_sentences)
            
            return TestResult(
                test_id=test_id,
                category='entity_tracking',
                success=success,
                expected=len(expected_sentences),
                actual=correct_count
            )
            
        except Exception as e:
            return TestResult(
                test_id=test_id,
                category='entity_tracking',
                success=False,
                expected=expected,
                actual=None,
                error=str(e)
            )
    
    def run_test(self, test_case: Dict) -> TestResult:
        """Tek bir testi çalıştır (kategori otomatik algıla)"""
        category = test_case['category']
        
        if category == 'temporal_extraction':
            return self.run_temporal_extraction_test(test_case)
        elif category == 'state_detection':
            return self.run_state_detection_test(test_case)
        elif category == 'temporal_consistency':
            return self.run_temporal_consistency_test(test_case)
        elif category == 'entity_tracking':
            return self.run_entity_tracking_test(test_case)
        else:
            raise ValueError(f"Bilinmeyen kategori: {category}")
    
    def run_all_tests(self, dataset_path: Path, category_filter: str = None) -> Dict[str, CategoryMetrics]:
        """Tüm testleri çalıştır"""
        # Veri setini yükle
        test_cases = self.load_dataset(dataset_path)
        
        # Kategori filtrele
        if category_filter:
            test_cases = [tc for tc in test_cases if tc['category'] == category_filter]
        
        logger.info(f"Toplam {len(test_cases)} test çalıştırılacak")
        
        # Testleri çalıştır
        for idx, test_case in enumerate(test_cases, 1):
            logger.info(f"Test {idx}/{len(test_cases)}: {test_case['id']}")
            result = self.run_test(test_case)
            self.results.append(result)
            
            # Sonucu logla
            status = "✅" if result.success else "❌"
            logger.info(f"  {status} {result.test_id}: {result.success}")
            if not result.success and result.error:
                logger.debug(f"    Hata: {result.error}")
        
        # Metrikleri hesapla
        return self.calculate_metrics()
    
    def calculate_metrics(self) -> Dict[str, CategoryMetrics]:
        """Kategori bazlı metrikleri hesapla"""
        metrics_by_category = defaultdict(CategoryMetrics)
        
        for result in self.results:
            cat = result.category
            
            if cat not in metrics_by_category:
                metrics_by_category[cat] = CategoryMetrics(category=cat)
            
            m = metrics_by_category[cat]
            m.total += 1
            
            if result.success:
                m.correct += 1
                m.tp += 1  # Başarılı test = True Positive
            else:
                m.fn += 1  # Başarısız test = False Negative
                if result.error:
                    m.errors.append(f"{result.test_id}: {result.error}")
        
        return dict(metrics_by_category)
    
    def print_report(self, metrics: Dict[str, CategoryMetrics]):
        """Sonuç raporunu yazdır"""
        print("\n" + "="*70)
        print("BENCHMARK SONUÇLARI")
        print("="*70)
        
        for category, m in metrics.items():
            print(f"\n📊 {category.upper()}")
            print(f"  Toplam Test: {m.total}")
            print(f"  Başarılı: {m.correct}")
            print(f"  Başarısız: {m.total - m.correct}")
            print(f"  Accuracy: {m.accuracy*100:.1f}%")
            print(f"  Precision: {m.precision*100:.1f}%")
            print(f"  Recall: {m.recall*100:.1f}%")
            print(f"  F1-Score: {m.f1_score*100:.1f}%")
            
            if m.errors:
                print(f"\n  ⚠️ Hatalar ({len(m.errors)}):")
                for error in m.errors[:3]:  # İlk 3 hatayı göster
                    print(f"    - {error}")
        
        # Genel özet
        total_tests = sum(m.total for m in metrics.values())
        total_correct = sum(m.correct for m in metrics.values())
        overall_accuracy = total_correct / total_tests if total_tests > 0 else 0
        
        print("\n" + "="*70)
        print(f"GENEL BAŞARI: {total_correct}/{total_tests} ({overall_accuracy*100:.1f}%)")
        print("="*70)
    
    def export_latex_table(self, metrics: Dict[str, CategoryMetrics], output_path: Path):
        """LaTeX tablo formatında export et"""
        latex_lines = [
            "\\begin{table}[h]",
            "\\centering",
            "\\caption{MESG Benchmark Sonuçları}",
            "\\label{tab:mesg_benchmark}",
            "\\begin{tabular}{lcccc}",
            "\\hline",
            "Kategori & Accuracy & Precision & Recall & F1-Score \\\\",
            "\\hline"
        ]
        
        for category, m in metrics.items():
            latex_lines.append(
                f"{category.replace('_', ' ').title()} & "
                f"{m.accuracy*100:.1f}\\% & "
                f"{m.precision*100:.1f}\\% & "
                f"{m.recall*100:.1f}\\% & "
                f"{m.f1_score*100:.1f}\\% \\\\"
            )
        
        latex_lines.extend([
            "\\hline",
            "\\end{tabular}",
            "\\end{table}"
        ])
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(latex_lines))
        
        logger.info(f"LaTeX tablo yazıldı: {output_path}")


def main():
    """Ana fonksiyon"""
    parser = argparse.ArgumentParser(description="MESG Benchmark Runner")
    parser.add_argument(
        '--dataset',
        type=str,
        default='tests/benchmark/datasets/example_dataset.json',
        help='Veri seti JSON dosyası'
    )
    parser.add_argument(
        '--category',
        type=str,
        default=None,
        help='Sadece belirli kategoriyi test et'
    )
    parser.add_argument(
        '--output',
        type=str,
        default='console',
        choices=['console', 'latex', 'both'],
        help='Çıktı formatı'
    )
    parser.add_argument(
        '--no-stanza',
        action='store_true',
        help='Stanza kullanma'
    )
    
    args = parser.parse_args()
    
    # Logger ayarla
    logger.remove()
    logger.add(sys.stderr, level="INFO")
    
    # Dataset path
    dataset_path = Path(args.dataset)
    if not dataset_path.exists():
        logger.error(f"Veri seti bulunamadı: {dataset_path}")
        return
    
    # Runner oluştur
    runner = BenchmarkRunner(use_stanza=not args.no_stanza)
    
    # Testleri çalıştır
    metrics = runner.run_all_tests(dataset_path, category_filter=args.category)
    
    # Sonuçları göster
    if args.output in ['console', 'both']:
        runner.print_report(metrics)
    
    if args.output in ['latex', 'both']:
        output_path = Path('tests/benchmark/results/benchmark_results.tex')
        output_path.parent.mkdir(parents=True, exist_ok=True)
        runner.export_latex_table(metrics, output_path)


if __name__ == "__main__":
    main()
