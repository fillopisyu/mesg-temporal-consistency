"""
LLM-Based Temporal Consistency Checker
======================================
Gemini ile detaylı prompt engineering
"""

import json
import os
import time
import requests
from typing import Optional

os.environ['OPENROUTER_API_KEY'] = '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'

OPENROUTER_API_KEY = os.environ.get('OPENROUTER_API_KEY')

def call_gemini(prompt: str, max_retries: int = 3) -> Optional[str]:
    """Call Gemini via OpenRouter"""
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "google/gemini-2.0-flash-001",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0,
        "max_tokens": 100
    }
    
    for attempt in range(max_retries):
        try:
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content'].strip()
            else:
                time.sleep(1)
        except Exception as e:
            time.sleep(1)
    
    return None

# Expert prompt for temporal consistency
EXPERT_PROMPT = """Sen Türkçe dilbilgisi ve zamansal tutarlılık uzmanısın.

Verilen metinde ZAMANSAL TUTARLILIK kontrolü yap. Şu kurallara dikkat et:

1. KALICI DURUMLAR (ölüm, vefat, hayatını kaybetme):
   - Ölen biri sonradan eylem YAPAMAZ
   - AMA: Ölmeden önce yaptığı eserler postmortem yayınlanabilir (albüm, kitap)
   - AMA: Başkaları onun adına bir şey yapabilir

2. GEÇİCİ DURUMLAR (satma, kırılma, bozulma, yanma):
   - Satılan şey artık sahibine ait değil
   - Kırılan/bozulan şey tamir edilmeden çalışmaz
   - Yanan şey yeniden inşa edilmeden kullanılamaz

3. EVIDENTIAL (Türkçe kip):
   - "-mIş" (duyum kipi): Dolaylı bilgi
   - "-DI" (kesin geçmiş): Doğrudan tanıklık
   - 1. şahıs "gördüm/hissettim" + "-mIş" birlikte = ÇELİŞKİ

4. ÖZNE BELİRSİZLİĞİ:
   - "Ali ve Ayşe geldi. Gitti." = Kim gitti? BELİRSİZ

SINIFLANDIRMA:
- CONSISTENT: Zamansal tutarlı, çelişki yok
- INCONSISTENT: Kesin çelişki var
- AMBIGUOUS: Belirsiz, birden fazla yorum mümkün

Metin: "{text}"

SADECE şu formatla cevap ver (açıklama ekleme):
LABEL: [CONSISTENT/INCONSISTENT/AMBIGUOUS]"""

print("="*70)
print("LLM-BASED (Expert Prompt) EVALUATION")
print("="*70)

# Load real world test
from real_world_test import REAL_WORLD_TEST

print(f"\nTotal examples: {len(REAL_WORLD_TEST)}")
print("\nRunning LLM evaluation...")
print("-"*50)

results = []
correct = 0

for i, ex in enumerate(REAL_WORLD_TEST):
    text = ex['text']
    expected = ex['label']
    
    prompt = EXPERT_PROMPT.format(text=text)
    response = call_gemini(prompt)
    
    # Parse response
    predicted = 'CONSISTENT'  # default
    if response:
        response_upper = response.upper()
        if 'INCONSISTENT' in response_upper:
            predicted = 'INCONSISTENT'
        elif 'AMBIGUOUS' in response_upper:
            predicted = 'AMBIGUOUS'
        elif 'CONSISTENT' in response_upper:
            predicted = 'CONSISTENT'
    
    is_correct = (predicted == expected)
    correct += int(is_correct)
    
    status = "OK" if is_correct else "FAIL"
    print(f"[{status:4}] {ex['id']}: {expected:12} -> {predicted:12} | {text[:40]}...")
    
    results.append({
        'id': ex['id'],
        'text': text,
        'expected': expected,
        'predicted': predicted,
        'correct': is_correct,
        'response': response
    })
    
    time.sleep(0.3)  # Rate limiting

accuracy = correct / len(REAL_WORLD_TEST) * 100

print("\n" + "="*70)
print(f"LLM (Expert Prompt) Accuracy: {accuracy:.1f}% ({correct}/{len(REAL_WORLD_TEST)})")
print("="*70)

# Per-label
print("\nPer-label results:")
for label in ['CONSISTENT', 'INCONSISTENT', 'AMBIGUOUS']:
    label_results = [r for r in results if r['expected'] == label]
    if label_results:
        lc = sum(r['correct'] for r in label_results)
        lt = len(label_results)
        print(f"  {label:15}: {lc}/{lt} = {lc/lt*100:.1f}%")

# Errors
errors = [r for r in results if not r['correct']]
print(f"\nErrors ({len(errors)}):")
print("-"*50)
for e in errors:
    print(f"{e['id']}: {e['text'][:60]}...")
    print(f"  Expected: {e['expected']} | Predicted: {e['predicted']}")
    print(f"  LLM Response: {e['response'][:100] if e['response'] else 'None'}...")
    print()

# Final comparison
print("\n" + "="*70)
print("FINAL COMPARISON: All Approaches")
print("="*70)
print(f"""
+-----------------------------+------------------+
|          Approach           |   Real World     |
+-----------------------------+------------------+
| Rule-Based (MESG)           |     48.0%        |
| ML (Embeddings)             |     36.0%        |
| LLM (Expert Prompt)         |     {accuracy:.1f}%        |
+-----------------------------+------------------+
""")

# Save results
with open('results/llm_expert_results.json', 'w', encoding='utf-8') as f:
    json.dump({
        'accuracy': accuracy,
        'results': results
    }, f, ensure_ascii=False, indent=2)

print("Results saved to results/llm_expert_results.json")
