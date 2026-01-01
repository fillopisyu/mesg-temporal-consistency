#!/usr/bin/env python
"""
Benchmark Runner Script - Otomatik test ve metrik toplama

Usage:
    python run_benchmark.py                    # Normal run
    python run_benchmark.py --save-baseline    # Baseline olarak kaydet
    python run_benchmark.py --compare          # Baseline ile karşılaştır
"""

import sys
import json
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

# Proje kökünü path'e ekle
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from tests.benchmark.test_temporal_consistency import BenchmarkRunner

RESULTS_DIR = Path(__file__).parent / "results"
BASELINE_FILE = Path(__file__).parent / "baseline_results.json"


def run_benchmark() -> Dict[str, Any]:
    """Benchmark testlerini çalıştır"""
    print("\n" + "="*70)
    print("MESG TEMPORAL CONSISTENCY BENCHMARK")
    print("="*70)
    
    runner = BenchmarkRunner()
    summary = runner.run_all()
    
    # Timestamp ekle
    results = {
        'timestamp': datetime.now().isoformat(),
        'summary': summary,
        'details': runner.results
    }
    
    return results


def save_results(results: Dict[str, Any], filename: str):
    """Sonuçları kaydet"""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    filepath = RESULTS_DIR / filename
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ Sonuçlar kaydedildi: {filepath}")
    return filepath


def save_baseline(results: Dict[str, Any]):
    """Baseline olarak kaydet"""
    with open(BASELINE_FILE, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ Baseline kaydedildi: {BASELINE_FILE}")


def load_baseline() -> Dict[str, Any]:
    """Baseline'ı yükle"""
    if not BASELINE_FILE.exists():
        print(f"\n⚠️ Baseline bulunamadı: {BASELINE_FILE}")
        return None
    
    with open(BASELINE_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def compare_with_baseline(current: Dict[str, Any], baseline: Dict[str, Any]):
    """Baseline ile karşılaştır"""
    print("\n" + "="*70)
    print("BASELINE KARŞILAŞTIRMA")
    print("="*70)
    
    current_summary = current['summary']
    baseline_summary = baseline['summary']
    
    for category in ['temporal', 'state', 'violation', 'coreference']:
        if category in current_summary and category in baseline_summary:
            current_pct = current_summary[category]['percentage']
            baseline_pct = baseline_summary[category]['percentage']
            diff = current_pct - baseline_pct
            
            # İkon belirle
            if diff > 0:
                icon = "✅"
                sign = "+"
            elif diff < 0:
                icon = "⚠️"
                sign = ""
            else:
                icon = "➖"
                sign = " "
            
            print(f"\n{category.upper()}:")
            print(f"  Şimdi: {current_pct:.1f}%")
            print(f"  Baseline: {baseline_pct:.1f}%")
            print(f"  Fark: {icon} {sign}{diff:.1f}%")
    
    # Genel karşılaştırma
    if 'overall' in current_summary and 'overall' in baseline_summary:
        current_overall = current_summary['overall']['percentage']
        baseline_overall = baseline_summary['overall']['percentage']
        diff = current_overall - baseline_overall
        
        print(f"\n{'='*70}")
        print(f"GENEL:")
        print(f"  Şimdi: {current_overall:.1f}%")
        print(f"  Baseline: {baseline_overall:.1f}%")
        print(f"  Fark: {'+' if diff > 0 else ''}{diff:.1f}%")
        
        if diff >= 0:
            print(f"\n{'='*70}")
            print("🎉 İyileşme var veya aynı seviyede!")
        else:
            print(f"\n{'='*70}")
            print("⚠️ REGRESSION - Performans düştü!")
        print(f"{'='*70}")


def main():
    parser = argparse.ArgumentParser(description="MESG Benchmark Runner")
    parser.add_argument(
        '--save-baseline',
        action='store_true',
        help='Sonuçları baseline olarak kaydet'
    )
    parser.add_argument(
        '--compare',
        action='store_true',
        help='Baseline ile karşılaştır'
    )
    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='Çıktı dosya adı (varsayılan: timestamp)'
    )
    
    args = parser.parse_args()
    
    # Benchmark çalıştır
    results = run_benchmark()
    
    # Dosya adı belirle
    if args.output:
        filename = args.output
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"benchmark_{timestamp}.json"
    
    # Kaydet
    save_results(results, filename)
    
    # Baseline işlemleri
    if args.save_baseline:
        save_baseline(results)
    
    if args.compare:
        baseline = load_baseline()
        if baseline:
            compare_with_baseline(results, baseline)
        else:
            print("\n⚠️ Baseline bulunamadı. Önce --save-baseline ile baseline oluşturun.")
    
    # Exit code
    overall_pct = results['summary'].get('overall', {}).get('percentage', 0)
    if overall_pct >= 80:
        sys.exit(0)  # Başarılı
    else:
        sys.exit(1)  # Başarısız


if __name__ == "__main__":
    main()
