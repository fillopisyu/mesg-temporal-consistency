"""
FAIR EVALUATION SCRIPT
======================
Daha adil bir karsilastirma icin:
1. Gemini'ye daha detayli prompt verilir
2. Annotation tartismalari not edilir
3. Her iki sistem ayni kurallara gore test edilir

Academic paper icin daha guvenilir sonuclar.
"""

import json
import os
import time
from collections import defaultdict
from datetime import datetime

# Set API key
os.environ["OPENROUTER_API_KEY"] = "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"

from openai import OpenAI

# Initialize OpenRouter client
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"]
)

# ============================================================================
# IMPROVED GEMINI PROMPT - More detailed and fair
# ============================================================================

GEMINI_PROMPT_V2 = """Sen bir Turkce zamansal tutarlilik uzmanisin.

Metin: "{text}"

GOREV: Bu metnin zamansal tutarliligini degerlendir.

=== FENOMEN 1: STATE (Durum Kaliciligi) ===
- KALICI DURUMLAR (degisemez): olum, emeklilik, mezuniyet, bosanma, dogum
- GECICI DURUMLAR (degisebilir): uyku, yorgunluk, ofke, aclik, hastalik

KURALLAR:
- "Ali oldu. Kostu." -> INCONSISTENT (olu biri kosemaz)
- "Ali uyudu. Uyandi." -> CONSISTENT (uyku gecici)
- "Ali hastalandı. Kostu." -> AMBIGUOUS (hastalik belirsiz)
- "Bebek dogdu. Konustu." -> INCONSISTENT (yeni dogan konusamaz)

=== FENOMEN 2: PRODROP (Ozne Dusumu) ===
Turkcede ozne atlanabilir. Ikinci cumlede ozne belli degilse:

KURALLAR:
- "Ali geldi. Gitti." -> CONSISTENT (Ali gitti belli)
- "Ali ve Ayse geldi. Gitti." -> AMBIGUOUS (kim gitti belirsiz)
- "Ali geldi. Ayse gitti." -> CONSISTENT (farkli ozneler acik)
- Coklu ozne + tek fiil -> AMBIGUOUS

=== FENOMEN 3: EVIDENTIAL (-mIs vs -DI) ===
- "-DI" (geldi, gordu): Konusan bizzat gormus, KESIN bilgi
- "-mIs" (gelmis, gormus): Konusan gormemis, DUYUM/RIVAYET

KURALLAR:
- "Ali gelmis. Ayse de gelmis." -> CONSISTENT (tutarli duyum)
- "Ali geldi. Ayse geldi." -> CONSISTENT (tutarli kesin)
- "Ben gordum. Ali gelmis." -> INCONSISTENT (1. sahis kesin + duyum celisir)
- "Ali geldi. Gelmis." -> INCONSISTENT (ayni olay icin farkli kip = celiskili)
- "Ali geldi. Ayse gelmis." -> AMBIGUOUS (farkli bilgi kaynaklari karisik)

ONEMLI:
- "X yaptı. Yapmış." (aynı fiil) -> INCONSISTENT
- "X yaptı. Y yapmış." (farklı özneler) -> AMBIGUOUS

SADECE su 3 kelimeden birini yaz: CONSISTENT, INCONSISTENT, AMBIGUOUS"""

def evaluate_with_gemini_v2(text: str, model: str = "google/gemini-2.0-flash-001") -> str:
    """Evaluate with improved prompt"""
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "user", "content": GEMINI_PROMPT_V2.format(text=text)}
            ],
            temperature=0,
            max_tokens=50
        )
        prediction = response.choices[0].message.content.strip().upper()
        
        if 'INCONSISTENT' in prediction:
            return 'INCONSISTENT'
        elif 'AMBIGUOUS' in prediction:
            return 'AMBIGUOUS'
        elif 'CONSISTENT' in prediction:
            return 'CONSISTENT'
        else:
            return 'UNKNOWN'
    except Exception as e:
        print(f"   ERROR: {e}")
        return 'ERROR'

# ============================================================================
# LOAD AND RUN
# ============================================================================

print("=" * 70)
print("FAIR EVALUATION - Improved Gemini Prompt")
print("=" * 70)
print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
print()

with open('data/datasets/turktemp_template.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

test_cases = data['test_cases']
print(f"[+] Loaded {len(test_cases)} test cases")

# Count
by_phenomenon = defaultdict(list)
for tc in test_cases:
    by_phenomenon[tc['phenomenon']].append(tc)

print(f"   - STATE: {len(by_phenomenon['state_persistence'])} examples")
print(f"   - PRODROP: {len(by_phenomenon['prodrop_resolution'])} examples")
print(f"   - EVIDENTIAL: {len(by_phenomenon['evidential_ambiguity'])} examples")
print()

print("[>] Running with improved Gemini prompt...")
print("=" * 70)

# Counters
correct = defaultdict(int)
total = defaultdict(int)
confusion = defaultdict(lambda: defaultdict(int))

results = []

for i, case in enumerate(test_cases):
    text = case['text']
    expected = case['label']
    phenomenon = case['phenomenon']
    
    pred = evaluate_with_gemini_v2(text)
    is_correct = (pred == expected)
    
    total[phenomenon] += 1
    if is_correct:
        correct[phenomenon] += 1
    confusion[phenomenon][(expected, pred)] += 1
    
    results.append({
        'id': case['id'],
        'text': text,
        'phenomenon': phenomenon,
        'expected': expected,
        'predicted': pred,
        'correct': is_correct
    })
    
    if (i + 1) % 25 == 0:
        print(f"   Processed {i+1}/{len(test_cases)}...")
    
    time.sleep(0.5)

# ============================================================================
# RESULTS
# ============================================================================

print("\n" + "=" * 70)
print("RESULTS: GEMINI WITH IMPROVED PROMPT")
print("=" * 70)

total_all = sum(total.values())
correct_all = sum(correct.values())

print(f"\nOVERALL: {correct_all}/{total_all} = {100*correct_all/total_all:.1f}%")

print(f"\nPER-PHENOMENON:")
print("-" * 50)
phenomena_names = {
    'state_persistence': 'STATE',
    'prodrop_resolution': 'PRODROP',
    'evidential_ambiguity': 'EVIDENTIAL'
}

for phen, name in phenomena_names.items():
    acc = 100 * correct[phen] / total[phen] if total[phen] > 0 else 0
    print(f"   {name}: {correct[phen]}/{total[phen]} ({acc:.1f}%)")

# Compare with previous
print("\n" + "=" * 70)
print("COMPARISON: Old vs New Prompt")
print("=" * 70)

# Load old results
with open('results/full_evaluation.json', 'r', encoding='utf-8') as f:
    old_data = json.load(f)

old_acc = old_data['models']['gemini']['overall_accuracy'] * 100

print(f"\nGemini (Old Prompt):      {old_acc:.1f}%")
print(f"Gemini (Improved Prompt): {100*correct_all/total_all:.1f}%")

# Save new results
output = {
    'evaluation_date': datetime.now().isoformat(),
    'prompt_version': 'v2_improved',
    'overall_accuracy': correct_all / total_all,
    'per_phenomenon': {
        phen: {
            'correct': correct[phen],
            'total': total[phen],
            'accuracy': correct[phen] / total[phen] if total[phen] > 0 else 0
        } for phen in phenomena_names.keys()
    },
    'detailed_results': results
}

with open('results/fair_evaluation.json', 'w', encoding='utf-8') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"\n[*] Results saved to: results/fair_evaluation.json")
print("=" * 70)
print("DONE!")
print("=" * 70)
