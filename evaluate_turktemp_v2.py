"""
TurkTemp v2 Dataset Evaluation Script
=====================================
Tests multiple approaches on the new 330-example dataset
"""

import json
import random
import os
import requests
from typing import Dict, List
from collections import defaultdict

# API setup
from dotenv import load_dotenv
load_dotenv()  # OPENROUTER_API_KEY .env dosyasından okunur
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")

def load_dataset(path: str = "data/datasets/turktemp_v2.json") -> List[Dict]:
    """Load TurkTemp v2 dataset"""
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data['test_cases']

# Expert prompt for Turkish temporal consistency
EXPERT_PROMPT = """Sen Türkçe zamansal tutarlılık (temporal consistency) uzmanısın. 

📚 TÜRKÇE ZAMAN VE KİP BİLGİSİ:

1️⃣ KALICI DURUMLAR (Geri dönüşü olmayan):
   - ÖLÜM: öldü, vefat etti, hayatını kaybetti, can verdi, toprağa verildi
   - EMEKLİLİK: emekli oldu → işyerinde terfi/zam alamaz (farklı iş yapabilir)
   - MEZUNİYET: mezun oldu → o okulda sınava giremez
   - BOŞANMA: boşandı → eski eşle evlilik içi eylem yapamaz

2️⃣ GEÇİCİ DURUMLAR (Değişebilir):
   - uyudu/uyandı, hastalandı/iyileşti, bayıldı/ayıldı, yoruldu/dinlendi
   - Bunlar geri dönüşlüdür, sonraki eylemler mümkün

3️⃣ DELİL KİPİ (Evidential):
   - -DI (kesin geçmiş): Ben gördüm, tanık oldum
   - -mIş (duyum/çıkarım): Duydum, anlattılar, görmeden öğrendim
   - 1. şahıs (ben/biz) + -mIş → TUTARSIZ (kendi yaşadığımı duyum olarak anlatamam)
   - Aynı olay hem -DI hem -mIş olamaz

4️⃣ PRO-DROP (Özne Düşürme):
   - "{isim1} ve {isim2} geldi. Gitti." → Kim gitti? BELİRSİZ
   - "{isim} geldi. Gitti." → Aynı kişi gitmiş, tutarlı

⚖️ KARAR VERİRKEN:
- CONSISTENT: Olaylar birbirleriyle uyumlu, mantıklı sıralama
- INCONSISTENT: Kesin imkansızlık var (ölü birinin eylemi gibi)
- AMBIGUOUS: Bağlama göre değişir, net karar verilemez

SADECE etiket yaz: CONSISTENT, INCONSISTENT, veya AMBIGUOUS"""

def call_llm_expert(text: str) -> str:
    """Call LLM with expert prompt"""
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "google/gemini-2.0-flash-001",
            "messages": [
                {"role": "system", "content": EXPERT_PROMPT},
                {"role": "user", "content": f"Metin: {text}\n\nBu metnin temporal tutarlılık etiketi nedir?"}
            ],
            "max_tokens": 50
        }
    )
    
    if response.status_code == 200:
        content = response.json()['choices'][0]['message']['content'].strip().upper()
        # Extract label
        for label in ['CONSISTENT', 'INCONSISTENT', 'AMBIGUOUS']:
            if label in content:
                return label
        return "CONSISTENT"  # default
    return "ERROR"

def call_llm_naive(text: str) -> str:
    """Call LLM without expert prompt (naive baseline)"""
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "google/gemini-2.0-flash-001",
            "messages": [
                {"role": "user", "content": f"""Analyze this Turkish text for temporal consistency.
                
Text: {text}

Is this text temporally CONSISTENT, INCONSISTENT, or AMBIGUOUS?
Reply with only one word."""}
            ],
            "max_tokens": 20
        }
    )
    
    if response.status_code == 200:
        content = response.json()['choices'][0]['message']['content'].strip().upper()
        for label in ['CONSISTENT', 'INCONSISTENT', 'AMBIGUOUS']:
            if label in content:
                return label
        return "CONSISTENT"
    return "ERROR"

def evaluate_sample(examples: List[Dict], sample_size: int = 50, use_expert: bool = True) -> Dict:
    """Evaluate on a random sample"""
    sample = random.sample(examples, min(sample_size, len(examples)))
    
    results = {
        'correct': 0,
        'total': len(sample),
        'by_phenomenon': defaultdict(lambda: {'correct': 0, 'total': 0}),
        'by_label': defaultdict(lambda: {'correct': 0, 'total': 0}),
        'confusion': defaultdict(int),
        'errors': []
    }
    
    for i, ex in enumerate(sample):
        print(f"  [{i+1}/{len(sample)}] {ex['id']}...", end=" ")
        
        if use_expert:
            pred = call_llm_expert(ex['text'])
        else:
            pred = call_llm_naive(ex['text'])
        
        true_label = ex['label']
        
        if pred == true_label:
            results['correct'] += 1
            print("✓")
        else:
            print(f"✗ (pred={pred}, true={true_label})")
            results['errors'].append({
                'id': ex['id'],
                'text': ex['text'],
                'predicted': pred,
                'actual': true_label,
                'phenomenon': ex['phenomenon']
            })
        
        results['by_phenomenon'][ex['phenomenon']]['total'] += 1
        results['by_label'][true_label]['total'] += 1
        results['confusion'][(true_label, pred)] += 1
        
        if pred == true_label:
            results['by_phenomenon'][ex['phenomenon']]['correct'] += 1
            results['by_label'][true_label]['correct'] += 1
    
    results['accuracy'] = results['correct'] / results['total'] * 100
    return results

def run_full_evaluation():
    """Run complete evaluation"""
    print("=" * 70)
    print("TurkTemp v2 Evaluation")
    print("=" * 70)
    
    # Load dataset
    examples = load_dataset()
    print(f"\nLoaded {len(examples)} examples")
    
    # Sample size for testing
    SAMPLE_SIZE = 60  # Use subset for cost efficiency
    
    # Test 1: LLM with Expert Prompt
    print("\n" + "=" * 70)
    print("TEST 1: LLM with Expert Turkish Prompt (Gemini)")
    print("=" * 70)
    
    expert_results = evaluate_sample(examples, SAMPLE_SIZE, use_expert=True)
    
    print(f"\n📊 Expert Prompt Results:")
    print(f"   Overall Accuracy: {expert_results['accuracy']:.1f}%")
    print(f"\n   By Phenomenon:")
    for phenom, stats in expert_results['by_phenomenon'].items():
        acc = stats['correct'] / stats['total'] * 100 if stats['total'] > 0 else 0
        print(f"     {phenom}: {acc:.1f}% ({stats['correct']}/{stats['total']})")
    
    print(f"\n   By Label:")
    for label, stats in expert_results['by_label'].items():
        acc = stats['correct'] / stats['total'] * 100 if stats['total'] > 0 else 0
        print(f"     {label}: {acc:.1f}% ({stats['correct']}/{stats['total']})")
    
    # Test 2: LLM Naive (no expert prompt)
    print("\n" + "=" * 70)
    print("TEST 2: LLM Naive (No Expert Prompt)")
    print("=" * 70)
    
    naive_results = evaluate_sample(examples, SAMPLE_SIZE, use_expert=False)
    
    print(f"\n📊 Naive LLM Results:")
    print(f"   Overall Accuracy: {naive_results['accuracy']:.1f}%")
    print(f"\n   By Phenomenon:")
    for phenom, stats in naive_results['by_phenomenon'].items():
        acc = stats['correct'] / stats['total'] * 100 if stats['total'] > 0 else 0
        print(f"     {phenom}: {acc:.1f}% ({stats['correct']}/{stats['total']})")
    
    # Summary comparison
    print("\n" + "=" * 70)
    print("COMPARISON SUMMARY")
    print("=" * 70)
    print(f"\n   Expert Prompt: {expert_results['accuracy']:.1f}%")
    print(f"   Naive LLM:     {naive_results['accuracy']:.1f}%")
    print(f"   Improvement:   {expert_results['accuracy'] - naive_results['accuracy']:.1f}%")
    
    # Save results
    results_data = {
        'dataset_version': '2.0',
        'sample_size': SAMPLE_SIZE,
        'expert_prompt': {
            'accuracy': expert_results['accuracy'],
            'by_phenomenon': dict(expert_results['by_phenomenon']),
            'by_label': dict(expert_results['by_label']),
            'errors': expert_results['errors']
        },
        'naive_llm': {
            'accuracy': naive_results['accuracy'],
            'by_phenomenon': dict(naive_results['by_phenomenon']),
            'by_label': dict(naive_results['by_label']),
            'errors': naive_results['errors']
        }
    }
    
    with open('evaluation_results_v2.json', 'w', encoding='utf-8') as f:
        json.dump(results_data, f, ensure_ascii=False, indent=2)
    
    print("\n✅ Results saved to evaluation_results_v2.json")
    
    return expert_results, naive_results

if __name__ == "__main__":
    run_full_evaluation()
