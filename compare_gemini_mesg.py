"""
TurkTemp v2 - Gemini vs MESG Comparison
========================================
Tests both Gemini LLM and MESG system on TurkTemp v2 dataset (330 examples)

Compares:
1. Gemini 2.0 Flash (via OpenRouter)
2. MESG System (rule-based + embeddings)
"""

import json
import os
import time
from collections import defaultdict
from datetime import datetime

# API Key
os.environ["OPENROUTER_API_KEY"] = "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"

from openai import OpenAI

# OpenRouter client
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"]
)

# ============================================================================
# LOAD TURKTEMP V2 DATASET
# ============================================================================

print("=" * 70)
print("TURKTEMP v2 - GEMINI vs MESG KARŞILAŞTIRMASI")
print("=" * 70)
print(f"Tarih: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
print()

with open('data/datasets/turktemp_v2.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

test_cases = data['test_cases']
print(f"[+] {len(test_cases)} test case yüklendi")

# Fenomen bazında sayım
by_phenomenon = defaultdict(list)
for tc in test_cases:
    # Normalize phenomenon to uppercase
    phen = tc['phenomenon'].upper() if tc['phenomenon'] else 'UNKNOWN'
    if phen == 'EVIDENTIAL':
        phen = 'EVIDENTIAL'
    elif phen == 'STATE_PERSISTENCE' or phen == 'STATE':
        phen = 'STATE'
    elif phen == 'PRODROP_RESOLUTION' or phen == 'PRODROP':
        phen = 'PRODROP'
    tc['phenomenon_normalized'] = phen
    by_phenomenon[phen].append(tc)

print(f"   - STATE: {len(by_phenomenon['STATE'])} örnek")
print(f"   - EVIDENTIAL: {len(by_phenomenon['EVIDENTIAL'])} örnek")
print(f"   - PRODROP: {len(by_phenomenon['PRODROP'])} örnek")
print()

# ============================================================================
# GEMINI PROMPTS (Phenomenon-specific)
# ============================================================================

GEMINI_PROMPT_STATE = """Sen bir Türkçe zamansal tutarlılık uzmanısın. STATE (Durum Kalıcılığı) kontrolü yapıyorsun.

Metin: "{text}"

KURALLAR:
1. Ölü biri eylem yapıyorsa (öldü, vefat etti, can verdi, yaşamını yitirdi, hayatını kaybetti, bitkisel hayata girdi) → INCONSISTENT
2. Yeni doğmuş bebek yürüyorsa/konuşuyorsa → INCONSISTENT
3. Emekli biri işe gidiyorsa/mesai yapıyorsa → INCONSISTENT
4. Mezun olan biri aynı okulda sınava giriyorsa → INCONSISTENT
5. Boşanmış biri eşiyle tatile çıkıyorsa → dikkat, bağlama göre AMBIGUOUS olabilir
6. Sakatlık/engel + başarı kombinasyonu belirsiz olabilir → AMBIGUOUS
7. Durumlar tutarlıysa → CONSISTENT

SADECE şu 3 kelimeden birini yaz: CONSISTENT, INCONSISTENT, AMBIGUOUS"""

GEMINI_PROMPT_EVIDENTIAL = """Sen bir Türkçe zamansal tutarlılık uzmanısın. EVIDENTIAL (Kanıtsallık) kontrolü yapıyorsun.

Metin: "{text}"

KURALLAR:
1. -mIş (duyum/dolaylı) ve -DI (kesin/görülen) aynı olay için karışık kullanılırsa → INCONSISTENT
2. "Ben gördüm" + "-mIş" eki birlikte → INCONSISTENT (1. şahıs tanıklık + duyum çelişir)
3. Tüm cümleler -mIş ile bitiyorsa → CONSISTENT (tutarlı duyum)
4. Tüm cümleler -DI ile bitiyorsa → CONSISTENT (tutarlı kesin geçmiş)
5. Farklı özneler farklı kip kullanıyorsa → AMBIGUOUS olabilir

SADECE şu 3 kelimeden birini yaz: CONSISTENT, INCONSISTENT, AMBIGUOUS"""

GEMINI_PROMPT_PRODROP = """Sen bir Türkçe zamansal tutarlılık uzmanısın. PRODROP (Özne Düşümü) kontrolü yapıyorsun.

Metin: "{text}"

KURALLAR:
1. Çoklu özne var ve sonraki cümlede özne atlanmışsa, kim olduğu belirsiz → AMBIGUOUS
   Örnek: "Ali ve Ayşe geldi. Gitti." → Kim gitti belirsiz → AMBIGUOUS
2. Tek özne varsa ve atlanmışsa sorun yok → CONSISTENT
   Örnek: "Ali geldi. Gitti." → Ali gitti, tutarlı → CONSISTENT
3. Özne tutarsızlığı varsa → INCONSISTENT

SADECE şu 3 kelimeden birini yaz: CONSISTENT, INCONSISTENT, AMBIGUOUS"""

def get_prompt_for_phenomenon(phenomenon: str) -> str:
    if phenomenon == 'STATE':
        return GEMINI_PROMPT_STATE
    elif phenomenon == 'EVIDENTIAL':
        return GEMINI_PROMPT_EVIDENTIAL
    elif phenomenon == 'PRODROP':
        return GEMINI_PROMPT_PRODROP
    return GEMINI_PROMPT_STATE

# ============================================================================
# GEMINI EVALUATION
# ============================================================================

def evaluate_with_gemini(text: str, phenomenon: str, model: str = "google/gemini-2.0-flash-001") -> str:
    """Evaluate with Gemini via OpenRouter"""
    prompt = get_prompt_for_phenomenon(phenomenon)
    
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "user", "content": prompt.format(text=text)}
            ],
            temperature=0,
            max_tokens=50
        )
        prediction = response.choices[0].message.content.strip().upper()
        
        # Clean
        if 'INCONSISTENT' in prediction:
            return 'INCONSISTENT'
        elif 'AMBIGUOUS' in prediction:
            return 'AMBIGUOUS'
        elif 'CONSISTENT' in prediction:
            return 'CONSISTENT'
        return 'UNKNOWN'
    except Exception as e:
        print(f"   GEMINI ERROR: {e}")
        return 'ERROR'

# ============================================================================
# MESG EVALUATION
# ============================================================================

print("[*] MESG sistemi başlatılıyor...")

import importlib.util
import sys

def load_module_directly(module_name, file_path):
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module

base_path = os.path.dirname(os.path.abspath(__file__))

# Load checkers
semantic_checker_mod = load_module_directly(
    "semantic_checker_cmp",
    os.path.join(base_path, "src", "constraints", "semantic_checker.py")
)
SemanticCompatibilityChecker = semantic_checker_mod.SemanticCompatibilityChecker

prodrop_checker_mod = load_module_directly(
    "prodrop_checker_cmp",
    os.path.join(base_path, "src", "constraints", "prodrop_checker.py")
)
ProdropChecker = prodrop_checker_mod.ProdropChecker

evidential_checker_mod = load_module_directly(
    "evidential_checker_cmp",
    os.path.join(base_path, "src", "constraints", "evidential_checker.py")
)
EvidentialChecker = evidential_checker_mod.EvidentialChecker

# Initialize
state_checker = SemanticCompatibilityChecker(use_llm_coref=False)  # No LLM for fair comparison
prodrop_checker = ProdropChecker(llm_provider="openrouter")
evidential_checker = EvidentialChecker()

print("[OK] MESG hazır")
print()

# AMBIGUOUS detection patterns (from evaluate_mesg.py)
def check_ambiguous_patterns(text: str) -> bool:
    """Check for AMBIGUOUS patterns"""
    text_lower = text.lower()
    
    # Multi-subject prodrop
    multi_subject_markers = [' ve ', ' ile ', 'ikisi', 'üçü', 'hepsi']
    if any(m in text_lower for m in multi_subject_markers):
        sentences = [s.strip() for s in text.replace('!', '.').replace('?', '.').split('.') if s.strip()]
        if len(sentences) >= 2:
            first_has_multi = any(m in sentences[0].lower() for m in multi_subject_markers)
            if first_has_multi:
                return True
    
    # Limitation + achievement
    limitation_keywords = ['sakatlık', 'engelli', 'terminal', 'depresyon', 'yatağa mahkum',
                          'sağır', 'kör', 'görme engelli', 'yaşlandı', 'akli denge',
                          'işsiz', 'battı', 'kapandı', 'ağır hasta', 'sakat']
    achievement_keywords = ['kazandı', 'başardı', 'aldı', 'kurdu', 'sınava girdi',
                           'koştu', 'maraton', 'çalıştı', 'imzaladı']
    if any(lk in text_lower for lk in limitation_keywords) and any(ak in text_lower for ak in achievement_keywords):
        return True
    
    # Divorce + family activity
    divorce_keywords = ['boşandı', 'ayrıldı', 'evlilik bitti']
    family_keywords = ['eşiyle', 'ailece', 'birlikte yaşa', 'çocuklarıyla']
    if any(dk in text_lower for dk in divorce_keywords) and any(fk in text_lower for fk in family_keywords):
        return True
    
    # Retirement + work
    if ('emekli' in text_lower) and any(w in text_lower for w in ['çalıştı', 'iş kurdu', 'danışman']):
        return True
    
    return False

def evaluate_with_mesg(text: str, phenomenon: str) -> str:
    """Evaluate with MESG system"""
    
    # Check AMBIGUOUS patterns first
    if check_ambiguous_patterns(text):
        return 'AMBIGUOUS'
    
    if phenomenon == 'STATE':
        violations = state_checker.check_text(text, use_coref=False)
        return 'INCONSISTENT' if violations else 'CONSISTENT'
    
    elif phenomenon == 'PRODROP':
        result = prodrop_checker.check_text(text)
        return result.label
    
    elif phenomenon == 'EVIDENTIAL':
        result = evidential_checker.check_text(text)
        return result.label
    
    return 'CONSISTENT'

# ============================================================================
# RUN EVALUATION
# ============================================================================

print("[>] Değerlendirme başlıyor...")
print("=" * 70)

results = {
    'gemini': [],
    'mesg': []
}

# Counters
gemini_correct = defaultdict(int)
gemini_total = defaultdict(int)
mesg_correct = defaultdict(int)
mesg_total = defaultdict(int)

# Confusion matrices
gemini_confusion = defaultdict(lambda: defaultdict(int))
mesg_confusion = defaultdict(lambda: defaultdict(int))

# Rate limiting
request_count = 0
start_time = time.time()

for i, case in enumerate(test_cases):
    case_id = case['id']
    text = case['text']
    expected = case['label']  # TurkTemp v2 uses 'label' not 'expected_label'
    phenomenon = case.get('phenomenon_normalized', case['phenomenon'].upper())
    
    # Progress
    if (i + 1) % 20 == 0:
        elapsed = time.time() - start_time
        print(f"   [{i+1}/{len(test_cases)}] - {elapsed:.1f}s geçti")
    
    # Rate limit: 60 requests/minute for free tier
    request_count += 1
    if request_count % 50 == 0:
        time.sleep(2)  # Pause every 50 requests
    
    # Gemini evaluation
    gemini_pred = evaluate_with_gemini(text, phenomenon)
    gemini_total[phenomenon] += 1
    if gemini_pred == expected:
        gemini_correct[phenomenon] += 1
    gemini_confusion[phenomenon][(expected, gemini_pred)] += 1
    
    results['gemini'].append({
        'id': case_id,
        'text': text,
        'expected': expected,
        'predicted': gemini_pred,
        'correct': gemini_pred == expected,
        'phenomenon': phenomenon
    })
    
    # MESG evaluation
    mesg_pred = evaluate_with_mesg(text, phenomenon)
    mesg_total[phenomenon] += 1
    if mesg_pred == expected:
        mesg_correct[phenomenon] += 1
    mesg_confusion[phenomenon][(expected, mesg_pred)] += 1
    
    results['mesg'].append({
        'id': case_id,
        'text': text,
        'expected': expected,
        'predicted': mesg_pred,
        'correct': mesg_pred == expected,
        'phenomenon': phenomenon
    })
    
    # Small delay
    time.sleep(0.1)

print()
print("=" * 70)
print("SONUÇLAR")
print("=" * 70)

# Calculate accuracies
print("\n### FENOMEN BAZINDA ACCURACY ###\n")
print(f"{'Fenomen':<15} {'Gemini':<15} {'MESG':<15} {'Fark':<10}")
print("-" * 55)

total_gemini_correct = 0
total_mesg_correct = 0
total_count = 0

for phenomenon in ['STATE', 'EVIDENTIAL', 'PRODROP']:
    g_acc = gemini_correct[phenomenon] / gemini_total[phenomenon] * 100 if gemini_total[phenomenon] > 0 else 0
    m_acc = mesg_correct[phenomenon] / mesg_total[phenomenon] * 100 if mesg_total[phenomenon] > 0 else 0
    diff = m_acc - g_acc
    diff_str = f"+{diff:.1f}%" if diff > 0 else f"{diff:.1f}%"
    
    print(f"{phenomenon:<15} {g_acc:>6.1f}% ({gemini_correct[phenomenon]}/{gemini_total[phenomenon]})  {m_acc:>6.1f}% ({mesg_correct[phenomenon]}/{mesg_total[phenomenon]})  {diff_str}")
    
    total_gemini_correct += gemini_correct[phenomenon]
    total_mesg_correct += mesg_correct[phenomenon]
    total_count += gemini_total[phenomenon]

print("-" * 55)
total_g_acc = total_gemini_correct / total_count * 100
total_m_acc = total_mesg_correct / total_count * 100
total_diff = total_m_acc - total_g_acc
total_diff_str = f"+{total_diff:.1f}%" if total_diff > 0 else f"{total_diff:.1f}%"
print(f"{'TOPLAM':<15} {total_g_acc:>6.1f}% ({total_gemini_correct}/{total_count})  {total_m_acc:>6.1f}% ({total_mesg_correct}/{total_count})  {total_diff_str}")

# Confusion matrix printer
def print_confusion_matrix(confusion, phenomenon):
    labels = ['CONSISTENT', 'INCONSISTENT', 'AMBIGUOUS']
    print(f"\n{' '*15} {'CONSISTENT':>12} {'INCONSISTENT':>12} {'AMBIGUOUS':>12}")
    for true_label in labels:
        row = f"{true_label:<15}"
        for pred_label in labels:
            count = confusion[phenomenon].get((true_label, pred_label), 0)
            row += f" {count:>12}"
        print(row)

# Print confusion matrices
print("\n\n### GEMINI CONFUSION MATRIX (STATE) ###")
print_confusion_matrix(gemini_confusion, 'STATE')

print("\n### MESG CONFUSION MATRIX (STATE) ###")
print_confusion_matrix(mesg_confusion, 'STATE')

# Error analysis
print("\n\n### GEMINI HATA ANALİZİ (STATE - İlk 10) ###")
gemini_state_errors = [r for r in results['gemini'] if r['phenomenon'] == 'STATE' and not r['correct']]
for e in gemini_state_errors[:10]:
    print(f"\n{e['id']}: {e['text'][:60]}...")
    print(f"   Expected: {e['expected']} | Gemini: {e['predicted']}")

print("\n\n### MESG HATA ANALİZİ (STATE - İlk 10) ###")
mesg_state_errors = [r for r in results['mesg'] if r['phenomenon'] == 'STATE' and not r['correct']]
for e in mesg_state_errors[:10]:
    print(f"\n{e['id']}: {e['text'][:60]}...")
    print(f"   Expected: {e['expected']} | MESG: {e['predicted']}")

# Save results
output = {
    'metadata': {
        'date': datetime.now().isoformat(),
        'dataset': 'turktemp_v2',
        'total_examples': len(test_cases),
        'gemini_model': 'google/gemini-2.0-flash-001'
    },
    'summary': {
        'gemini': {
            'total_accuracy': total_g_acc,
            'by_phenomenon': {p: gemini_correct[p]/gemini_total[p]*100 for p in ['STATE', 'EVIDENTIAL', 'PRODROP']}
        },
        'mesg': {
            'total_accuracy': total_m_acc,
            'by_phenomenon': {p: mesg_correct[p]/mesg_total[p]*100 for p in ['STATE', 'EVIDENTIAL', 'PRODROP']}
        }
    },
    'detailed_results': results
}

os.makedirs('results', exist_ok=True)
with open('results/gemini_vs_mesg_v2.json', 'w', encoding='utf-8') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print("\n\n[OK] Sonuçlar 'results/gemini_vs_mesg_v2.json' dosyasına kaydedildi")
print("=" * 70)
