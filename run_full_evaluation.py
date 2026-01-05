"""
TurkTemp Full Evaluation Script
================================
Compares MESG system vs Gemini LLM on all 3 phenomena:
1. STATE (State Persistence) - 51 examples
2. PRODROP (Pro-drop Resolution) - 50 examples  
3. EVIDENTIAL (Evidential Ambiguity) - 51 examples

For paper: "Temporal Consistency in Turkish: A Morphological Perspective"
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
# LOAD DATASET
# ============================================================================

print("=" * 70)
print("TURKTEMP FULL EVALUATION")
print("=" * 70)
print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
print()

with open('data/datasets/turktemp_template.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

test_cases = data['test_cases']
print(f"[+] Loaded {len(test_cases)} test cases")

# Count by phenomenon
by_phenomenon = defaultdict(list)
for tc in test_cases:
    by_phenomenon[tc['phenomenon']].append(tc)

print(f"   - STATE: {len(by_phenomenon['state_persistence'])} examples")
print(f"   - PRODROP: {len(by_phenomenon['prodrop_resolution'])} examples")
print(f"   - EVIDENTIAL: {len(by_phenomenon['evidential_ambiguity'])} examples")
print()

# ============================================================================
# GEMINI EVALUATION (via OpenRouter)
# ============================================================================

GEMINI_PROMPT = """Sen bir Türkçe temporal tutarlılık uzmanısın.

Metin: "{text}"

GÖREVİN: Bu metnin zamansal tutarlılığını değerlendir.

KURALLAR:
1. Ölü/emekli/mezun biri sonraki cümlede eylem yapıyorsa → INCONSISTENT
2. Yeni doğmuş bebek konuşuyor/yürüyorsa → INCONSISTENT  
3. Özne belirsizse (kim yaptı belli değil) → AMBIGUOUS
4. -mIş (duyum) ve -DI (kesin) karışımı varsa → dikkatli ol
5. Birinci şahıs "gördüm" sonra "gelmiş" diyorsa → INCONSISTENT
6. Tutarlıysa → CONSISTENT

SADECE şu 3 kelimeden birini yaz: CONSISTENT, INCONSISTENT, AMBIGUOUS"""

def evaluate_with_gemini(text: str, model: str = "google/gemini-2.0-flash-001") -> str:
    """Evaluate temporal consistency with Gemini via OpenRouter"""
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "user", "content": GEMINI_PROMPT.format(text=text)}
            ],
            temperature=0,
            max_tokens=50
        )
        prediction = response.choices[0].message.content.strip().upper()
        
        # Clean prediction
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
# MESG EVALUATION - Uses appropriate checker for each phenomenon
# ============================================================================

print("[*] Initializing MESG system...")

# Direct import checkers - bypass src/__init__.py to avoid heavy deps
import importlib.util
import sys

def load_module_directly(module_name, file_path):
    """Load a module directly from file, bypassing package __init__.py"""
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module  # Cache it
    spec.loader.exec_module(module)
    return module

# Load checkers directly
base_path = os.path.dirname(os.path.abspath(__file__))

# Semantic checker
semantic_checker_mod = load_module_directly(
    "semantic_checker",
    os.path.join(base_path, "src", "constraints", "semantic_checker.py")
)
SemanticCompatibilityChecker = semantic_checker_mod.SemanticCompatibilityChecker

# Prodrop checker
prodrop_checker_mod = load_module_directly(
    "prodrop_checker", 
    os.path.join(base_path, "src", "constraints", "prodrop_checker.py")
)
ProdropChecker = prodrop_checker_mod.ProdropChecker

# Evidential checker
evidential_checker_mod = load_module_directly(
    "evidential_checker",
    os.path.join(base_path, "src", "constraints", "evidential_checker.py")
)
EvidentialChecker = evidential_checker_mod.EvidentialChecker

# Initialize checkers
state_checker = SemanticCompatibilityChecker(use_llm_coref=True, llm_provider="openrouter")
prodrop_checker = ProdropChecker(llm_provider="openrouter")
evidential_checker = EvidentialChecker()

print("[OK] MESG initialized:")
print("   - STATE: SemanticCompatibilityChecker (embeddings + LLM coref)")
print("   - PRODROP: ProdropChecker (LLM coref + verb analysis)")
print("   - EVIDENTIAL: EvidentialChecker (-mIs/-DI suffix analysis)")
print()

def evaluate_with_mesg(text: str, phenomenon: str) -> str:
    """Evaluate with MESG system - uses appropriate checker"""
    
    if phenomenon == 'state_persistence':
        # STATE: Semantic embedding checker
        violations = state_checker.check_text(text, use_coref=True)
        return 'INCONSISTENT' if violations else 'CONSISTENT'
    
    elif phenomenon == 'prodrop_resolution':
        # PRODROP: Pro-drop checker
        result = prodrop_checker.check_text(text)
        return result.label
    
    elif phenomenon == 'evidential_ambiguity':
        # EVIDENTIAL: Evidential checker
        result = evidential_checker.check_text(text)
        return result.label
    
    return 'CONSISTENT'

# ============================================================================
# RUN EVALUATION
# ============================================================================

print("[>] Starting evaluation...")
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

for i, case in enumerate(test_cases):
    case_id = case['id']
    text = case['text']
    expected = case['label']
    phenomenon = case['phenomenon']
    
    print(f"\n[{i+1:3}/{len(test_cases)}] {case_id}")
    print(f"   Text: {text[:60]}...")
    print(f"   Expected: {expected}")
    
    # Gemini evaluation
    gemini_pred = evaluate_with_gemini(text)
    gemini_correct_flag = (gemini_pred == expected)
    gemini_total[phenomenon] += 1
    if gemini_correct_flag:
        gemini_correct[phenomenon] += 1
    gemini_confusion[phenomenon][(expected, gemini_pred)] += 1
    
    print(f"   Gemini: {gemini_pred} {'[OK]' if gemini_correct_flag else '[X]'}")
    
    # MESG evaluation
    mesg_pred = evaluate_with_mesg(text, phenomenon)
    mesg_correct_flag = (mesg_pred == expected)
    mesg_total[phenomenon] += 1
    if mesg_correct_flag:
        mesg_correct[phenomenon] += 1
    mesg_confusion[phenomenon][(expected, mesg_pred)] += 1
    
    print(f"   MESG:   {mesg_pred} {'[OK]' if mesg_correct_flag else '[X]'}")
    
    # Store results
    results['gemini'].append({
        'id': case_id,
        'text': text,
        'phenomenon': phenomenon,
        'expected': expected,
        'predicted': gemini_pred,
        'correct': gemini_correct_flag
    })
    results['mesg'].append({
        'id': case_id,
        'text': text,
        'phenomenon': phenomenon,
        'expected': expected,
        'predicted': mesg_pred,
        'correct': mesg_correct_flag
    })
    
    # Rate limiting
    time.sleep(0.5)

# ============================================================================
# RESULTS SUMMARY
# ============================================================================

print("\n" + "=" * 70)
print("FINAL RESULTS")
print("=" * 70)

# Overall accuracy
total_gemini = sum(gemini_total.values())
correct_gemini = sum(gemini_correct.values())
total_mesg = sum(mesg_total.values())
correct_mesg = sum(mesg_correct.values())

print(f"\nOVERALL ACCURACY:")
print(f"   Gemini 2.0 Flash: {correct_gemini}/{total_gemini} = {100*correct_gemini/total_gemini:.1f}%")
print(f"   MESG System:      {correct_mesg}/{total_mesg} = {100*correct_mesg/total_mesg:.1f}%")

# Per-phenomenon accuracy
print(f"\nPER-PHENOMENON ACCURACY:")
print("-" * 70)
print(f"{'Phenomenon':<25} {'Gemini':<20} {'MESG':<20}")
print("-" * 70)

phenomena_names = {
    'state_persistence': 'STATE (State Persist.)',
    'prodrop_resolution': 'PRODROP (Pro-drop)',
    'evidential_ambiguity': 'EVIDENTIAL (-mIş/-DI)'
}

for phen, name in phenomena_names.items():
    g_acc = 100 * gemini_correct[phen] / gemini_total[phen] if gemini_total[phen] > 0 else 0
    m_acc = 100 * mesg_correct[phen] / mesg_total[phen] if mesg_total[phen] > 0 else 0
    g_str = f"{gemini_correct[phen]}/{gemini_total[phen]} ({g_acc:.1f}%)"
    m_str = f"{mesg_correct[phen]}/{mesg_total[phen]} ({m_acc:.1f}%)"
    print(f"{name:<25} {g_str:<20} {m_str:<20}")

print("-" * 70)

# Confusion matrices
print(f"\nCONFUSION MATRICES:")

for phen, name in phenomena_names.items():
    print(f"\n{name}:")
    print("  GEMINI:")
    print("                      Predicted:")
    print("  Expected:     CONS    INCONS    AMBIG")
    for exp in ['CONSISTENT', 'INCONSISTENT', 'AMBIGUOUS']:
        row = [
            gemini_confusion[phen][(exp, 'CONSISTENT')],
            gemini_confusion[phen][(exp, 'INCONSISTENT')],
            gemini_confusion[phen][(exp, 'AMBIGUOUS')]
        ]
        print(f"  {exp[:8]:<12} {row[0]:>5}  {row[1]:>8}  {row[2]:>6}")
    
    print("  MESG:")
    print("                      Predicted:")
    print("  Expected:     CONS    INCONS    AMBIG")
    for exp in ['CONSISTENT', 'INCONSISTENT', 'AMBIGUOUS']:
        row = [
            mesg_confusion[phen][(exp, 'CONSISTENT')],
            mesg_confusion[phen][(exp, 'INCONSISTENT')],
            mesg_confusion[phen][(exp, 'AMBIGUOUS')]
        ]
        print(f"  {exp[:8]:<12} {row[0]:>5}  {row[1]:>8}  {row[2]:>6}")

# Save results
output = {
    'evaluation_date': datetime.now().isoformat(),
    'dataset': 'TurkTemp v1.0',
    'total_examples': len(test_cases),
    'models': {
        'gemini': {
            'name': 'Gemini 2.0 Flash',
            'provider': 'OpenRouter',
            'overall_accuracy': correct_gemini / total_gemini,
            'per_phenomenon': {
                phen: {
                    'correct': gemini_correct[phen],
                    'total': gemini_total[phen],
                    'accuracy': gemini_correct[phen] / gemini_total[phen] if gemini_total[phen] > 0 else 0
                } for phen in phenomena_names.keys()
            }
        },
        'mesg': {
            'name': 'MESG (Morphology-Enhanced Semantic Graph)',
            'overall_accuracy': correct_mesg / total_mesg,
            'per_phenomenon': {
                phen: {
                    'correct': mesg_correct[phen],
                    'total': mesg_total[phen],
                    'accuracy': mesg_correct[phen] / mesg_total[phen] if mesg_total[phen] > 0 else 0
                } for phen in phenomena_names.keys()
            }
        }
    },
    'detailed_results': {
        'gemini': results['gemini'],
        'mesg': results['mesg']
    }
}

os.makedirs('results', exist_ok=True)
with open('results/full_evaluation.json', 'w', encoding='utf-8') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"\n[*] Results saved to: results/full_evaluation.json")

# Generate LaTeX table for paper
print(f"\nLATEX TABLE FOR PAPER:")
print("-" * 70)
latex = r"""
\begin{table}[h]
\centering
\caption{Per-Phenomenon Accuracy on TurkTemp Benchmark}
\label{tab:results}
\begin{tabular}{lccc}
\toprule
\textbf{System} & \textbf{STATE} & \textbf{PRODROP} & \textbf{EVID} & \textbf{Avg} \\
\midrule
"""

g_state = 100 * gemini_correct['state_persistence'] / gemini_total['state_persistence']
g_prodrop = 100 * gemini_correct['prodrop_resolution'] / gemini_total['prodrop_resolution']
g_evid = 100 * gemini_correct['evidential_ambiguity'] / gemini_total['evidential_ambiguity']
g_avg = 100 * correct_gemini / total_gemini

m_state = 100 * mesg_correct['state_persistence'] / mesg_total['state_persistence']
m_prodrop = 100 * mesg_correct['prodrop_resolution'] / mesg_total['prodrop_resolution']
m_evid = 100 * mesg_correct['evidential_ambiguity'] / mesg_total['evidential_ambiguity']
m_avg = 100 * correct_mesg / total_mesg

latex += f"Gemini 2.0 Flash & {g_state:.1f}\\% & {g_prodrop:.1f}\\% & {g_evid:.1f}\\% & {g_avg:.1f}\\% \\\\\n"
latex += f"MESG (Ours) & {m_state:.1f}\\% & {m_prodrop:.1f}\\% & {m_evid:.1f}\\% & {m_avg:.1f}\\% \\\\\n"
latex += r"""
\bottomrule
\end{tabular}
\end{table}
"""

print(latex)

print("\n" + "=" * 70)
print("EVALUATION COMPLETE!")
print("=" * 70)
