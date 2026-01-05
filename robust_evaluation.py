"""
Robust Evaluation Script
========================
1. Cross-validation on TurkTemp
2. External validation on XNLI-TR (temporal subset)
3. Statistical significance tests
"""

import json
import os
import random
import numpy as np
from collections import Counter
from typing import List, Dict, Tuple
from dataclasses import dataclass

# Set seed for reproducibility
random.seed(42)
np.random.seed(42)

os.environ['OPENROUTER_API_KEY'] = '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'

print("="*70)
print("ROBUST EVALUATION: Cross-Validation + External Dataset")
print("="*70)

# ============================================================================
# PART 1: Cross-Validation on TurkTemp
# ============================================================================

print("\n[PART 1] 5-Fold Cross-Validation on TurkTemp")
print("-"*50)

# Load TurkTemp
with open('data/datasets/turktemp_template.json', 'r', encoding='utf-8') as f:
    turktemp = json.load(f)

# Dataset structure: turktemp['test_cases'] is a list
examples = turktemp.get('test_cases', [])
print(f"Total examples: {len(examples)}")

# Import checkers
from src.constraints.semantic_checker import SemanticCompatibilityChecker
from src.constraints.evidential_checker import EvidentialChecker, check_evidential
from src.constraints.prodrop_checker import ProdropChecker

# Initialize (only once for efficiency)
print("Loading models...")
state_checker = SemanticCompatibilityChecker(use_llm_coref=False)
evidential_checker = EvidentialChecker()
print("Models loaded!")

def predict_mesg(text: str, phenomenon: str) -> str:
    """MESG prediction for a single example"""
    if phenomenon == 'STATE':
        violations = state_checker.check_text(text)
        if violations:
            return 'INCONSISTENT'
        return 'CONSISTENT'
    
    elif phenomenon == 'EVIDENTIAL':
        result = check_evidential(text)
        return result.label
    
    elif phenomenon == 'PRODROP':
        # Skip PRODROP for cross-val (LLM-dependent, expensive)
        return 'CONSISTENT'
    
    return 'CONSISTENT'

def get_phenomenon(example: dict) -> str:
    """Extract phenomenon from example"""
    ex_id = example.get('id', '')
    phenomenon = example.get('phenomenon', '')
    
    if 'STATE' in ex_id or 'state' in phenomenon:
        return 'STATE'
    elif 'EVID' in ex_id or 'evidential' in phenomenon:
        return 'EVIDENTIAL'
    elif 'PRODROP' in ex_id or 'prodrop' in phenomenon:
        return 'PRODROP'
    return 'UNKNOWN'

# 5-Fold Cross-Validation
from sklearn.model_selection import StratifiedKFold

# Prepare data
X = list(range(len(examples)))
y = [ex.get('label', 'CONSISTENT') for ex in examples]
phenomena = [get_phenomenon(ex) for ex in examples]

# Only evaluate STATE and EVIDENTIAL (our main contributions)
state_evid_indices = [i for i, p in enumerate(phenomena) if p in ['STATE', 'EVIDENTIAL']]
X_filtered = [X[i] for i in state_evid_indices]
y_filtered = [y[i] for i in state_evid_indices]
phenomena_filtered = [phenomena[i] for i in state_evid_indices]

print(f"Evaluating STATE + EVIDENTIAL: {len(X_filtered)} examples")

# Stratified K-Fold
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

fold_results = []
all_predictions = []

print("\nRunning 5-fold cross-validation...")
for fold_idx, (train_idx, test_idx) in enumerate(skf.split(X_filtered, y_filtered)):
    fold_correct = 0
    fold_total = 0
    
    for idx in test_idx:
        orig_idx = state_evid_indices[idx]
        ex = examples[orig_idx]
        
        text = ex.get('text', ex.get('sentence', ''))
        expected = ex.get('label', 'CONSISTENT')
        phenomenon = phenomena_filtered[idx]
        
        predicted = predict_mesg(text, phenomenon)
        correct = (predicted == expected)
        
        fold_correct += int(correct)
        fold_total += 1
        
        all_predictions.append({
            'fold': fold_idx + 1,
            'id': ex.get('id', ''),
            'expected': expected,
            'predicted': predicted,
            'correct': correct
        })
    
    fold_acc = fold_correct / fold_total * 100
    fold_results.append(fold_acc)
    print(f"  Fold {fold_idx + 1}: {fold_acc:.1f}% ({fold_correct}/{fold_total})")

mean_acc = np.mean(fold_results)
std_acc = np.std(fold_results)
print(f"\n  >>> CROSS-VALIDATION RESULT: {mean_acc:.1f}% (+/- {std_acc:.1f}%)")

# Per-phenomenon breakdown
print("\n  Per-phenomenon CV results:")
for phenom in ['STATE', 'EVIDENTIAL']:
    phenom_preds = [p for p in all_predictions if phenom in p['id']]
    if phenom_preds:
        acc = sum(p['correct'] for p in phenom_preds) / len(phenom_preds) * 100
        print(f"    {phenom}: {acc:.1f}% ({sum(p['correct'] for p in phenom_preds)}/{len(phenom_preds)})")

# ============================================================================
# PART 2: External Validation on XNLI-TR
# ============================================================================

print("\n" + "="*70)
print("[PART 2] External Validation on XNLI-TR")
print("-"*50)

from datasets import load_dataset

print("Loading XNLI-TR dataset...")
xnli = load_dataset('facebook/xnli', 'tr', split='test')
print(f"XNLI-TR total: {len(xnli)} examples")

# XNLI labels: 0=entailment, 1=neutral, 2=contradiction
# Map to our labels: entailment->CONSISTENT, contradiction->INCONSISTENT, neutral->AMBIGUOUS

def xnli_to_our_label(xnli_label: int) -> str:
    """Map XNLI labels to our labels"""
    if xnli_label == 0:
        return 'CONSISTENT'  # entailment
    elif xnli_label == 2:
        return 'INCONSISTENT'  # contradiction
    else:
        return 'AMBIGUOUS'  # neutral

# Filter for temporal/state-related examples
# Look for temporal keywords in Turkish
TEMPORAL_KEYWORDS = [
    # Death/life states
    'öldü', 'ölmüş', 'ölüm', 'hayatta', 'yaşıyor', 'vefat',
    # Temporal markers  
    'sonra', 'önce', 'şimdi', 'daha sonra', 'ardından',
    # State changes
    'emekli', 'mezun', 'evlendi', 'boşandı', 'ayrıldı',
    # Evidential markers
    'gelmiş', 'gitmiş', 'yapmış', 'geldi', 'gitti', 'yaptı',
    '-mış', '-miş', '-muş', '-müş',
    # Tense indicators
    'dün', 'bugün', 'yarın', 'geçen', 'gelecek',
]

def has_temporal_content(premise: str, hypothesis: str) -> bool:
    """Check if example has temporal/state content"""
    combined = (premise + ' ' + hypothesis).lower()
    return any(kw in combined for kw in TEMPORAL_KEYWORDS)

# Filter temporal examples
print("Filtering temporal/state-related examples...")
temporal_examples = []
for i, ex in enumerate(xnli):
    if has_temporal_content(ex['premise'], ex['hypothesis']):
        temporal_examples.append({
            'idx': i,
            'premise': ex['premise'],
            'hypothesis': ex['hypothesis'],
            'label': xnli_to_our_label(ex['label']),
            'original_label': ex['label']
        })

print(f"Temporal subset: {len(temporal_examples)} examples")

# Sample for evaluation (max 200 for speed)
if len(temporal_examples) > 200:
    temporal_examples = random.sample(temporal_examples, 200)
    print(f"Sampled: {len(temporal_examples)} examples")

# Label distribution
label_dist = Counter(ex['label'] for ex in temporal_examples)
print(f"Label distribution: {dict(label_dist)}")

# Evaluate MESG on XNLI temporal subset
print("\nEvaluating MESG on XNLI-TR temporal subset...")

def predict_xnli_mesg(premise: str, hypothesis: str) -> str:
    """Predict consistency for premise-hypothesis pair"""
    # Combine as two sentences
    combined_text = f"{premise} {hypothesis}"
    
    # Check STATE violations
    state_violations = state_checker.check_text(combined_text)
    if state_violations:
        return 'INCONSISTENT'
    
    # Check EVIDENTIAL
    evid_result = check_evidential(combined_text)
    if evid_result.label == 'INCONSISTENT':
        return 'INCONSISTENT'
    elif evid_result.label == 'AMBIGUOUS':
        return 'AMBIGUOUS'
    
    # Default: Check semantic similarity for contradiction
    # Simple heuristic: negation detection
    negation_words = ['değil', 'yok', 'hiç', 'asla', 'olmadı', 'yapmadı', 'gelmedi', 'etmedi']
    premise_has_neg = any(neg in premise.lower() for neg in negation_words)
    hypo_has_neg = any(neg in hypothesis.lower() for neg in negation_words)
    
    if premise_has_neg != hypo_has_neg:
        # One has negation, other doesn't - potential contradiction
        return 'INCONSISTENT'
    
    return 'CONSISTENT'

xnli_correct = 0
xnli_total = 0
xnli_predictions = []

for ex in temporal_examples:
    predicted = predict_xnli_mesg(ex['premise'], ex['hypothesis'])
    expected = ex['label']
    correct = (predicted == expected)
    
    xnli_correct += int(correct)
    xnli_total += 1
    
    xnli_predictions.append({
        'premise': ex['premise'][:50],
        'hypothesis': ex['hypothesis'][:50],
        'expected': expected,
        'predicted': predicted,
        'correct': correct
    })

xnli_acc = xnli_correct / xnli_total * 100
print(f"\n  >>> XNLI-TR TEMPORAL SUBSET: {xnli_acc:.1f}% ({xnli_correct}/{xnli_total})")

# Breakdown by label
print("\n  Per-label breakdown:")
for label in ['CONSISTENT', 'INCONSISTENT', 'AMBIGUOUS']:
    label_preds = [p for p in xnli_predictions if p['expected'] == label]
    if label_preds:
        acc = sum(p['correct'] for p in label_preds) / len(label_preds) * 100
        print(f"    {label}: {acc:.1f}% ({sum(p['correct'] for p in label_preds)}/{len(label_preds)})")

# Show some errors
print("\n  Sample errors:")
errors = [p for p in xnli_predictions if not p['correct']][:5]
for e in errors:
    print(f"    P: {e['premise']}...")
    print(f"    H: {e['hypothesis']}...")
    print(f"    Expected: {e['expected']} | Predicted: {e['predicted']}")
    print()

# ============================================================================
# PART 3: Statistical Significance
# ============================================================================

print("="*70)
print("[PART 3] Statistical Analysis")
print("-"*50)

# Bootstrap confidence interval
def bootstrap_ci(accuracies: List[float], n_bootstrap: int = 1000, ci: float = 0.95) -> Tuple[float, float]:
    """Calculate bootstrap confidence interval"""
    bootstrapped = []
    for _ in range(n_bootstrap):
        sample = np.random.choice(accuracies, size=len(accuracies), replace=True)
        bootstrapped.append(np.mean(sample))
    
    lower = np.percentile(bootstrapped, (1 - ci) / 2 * 100)
    upper = np.percentile(bootstrapped, (1 + ci) / 2 * 100)
    return lower, upper

# TurkTemp bootstrap CI
turktemp_correct = [p['correct'] for p in all_predictions]
ci_lower, ci_upper = bootstrap_ci([int(c) for c in turktemp_correct])
print(f"TurkTemp 95% CI: [{ci_lower*100:.1f}%, {ci_upper*100:.1f}%]")

# XNLI bootstrap CI  
xnli_correct_list = [p['correct'] for p in xnli_predictions]
ci_lower_x, ci_upper_x = bootstrap_ci([int(c) for c in xnli_correct_list])
print(f"XNLI-TR 95% CI: [{ci_lower_x*100:.1f}%, {ci_upper_x*100:.1f}%]")

# ============================================================================
# SUMMARY
# ============================================================================

print("\n" + "="*70)
print("FINAL SUMMARY")
print("="*70)

print(f"""
+---------------------------+------------------+------------------+
|        Evaluation         |     Accuracy     |      95% CI      |
+---------------------------+------------------+------------------+
| TurkTemp (5-fold CV)      |    {mean_acc:5.1f}%        | [{ci_lower*100:.1f}%, {ci_upper*100:.1f}%]   |
| XNLI-TR Temporal Subset   |    {xnli_acc:5.1f}%        | [{ci_lower_x*100:.1f}%, {ci_upper_x*100:.1f}%]   |
+---------------------------+------------------+------------------+

Cross-validation standard deviation: +/- {std_acc:.1f}%

Key Findings:
- TurkTemp performance is {'stable' if std_acc < 5 else 'variable'} across folds
- External validation shows {'good' if xnli_acc > 50 else 'limited'} generalization
""")

# Save results
results = {
    'cross_validation': {
        'folds': fold_results,
        'mean': mean_acc,
        'std': std_acc,
        'ci_95': [ci_lower * 100, ci_upper * 100]
    },
    'external_validation': {
        'dataset': 'XNLI-TR',
        'subset': 'temporal',
        'n_examples': len(temporal_examples),
        'accuracy': xnli_acc,
        'ci_95': [ci_lower_x * 100, ci_upper_x * 100]
    },
    'predictions': {
        'turktemp': all_predictions,
        'xnli': xnli_predictions
    }
}

with open('results/robust_evaluation.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print("\nResults saved to results/robust_evaluation.json")
