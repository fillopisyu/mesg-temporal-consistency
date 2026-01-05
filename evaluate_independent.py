"""
Independent Test Set Evaluation
================================
TurkTemp'ten tamamen bağımsız örnekler üzerinde test
"""

import json
import os
from collections import Counter

os.environ['OPENROUTER_API_KEY'] = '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'

print("="*70)
print("INDEPENDENT TEST SET EVALUATION")
print("="*70)

# Load independent test set
with open('data/datasets/independent_test.json', 'r', encoding='utf-8') as f:
    test_data = json.load(f)

examples = test_data['examples']
print(f"Total examples: {len(examples)}")

# Import checkers
print("\nLoading models...")
from src.constraints.semantic_checker import SemanticCompatibilityChecker
from src.constraints.evidential_checker import EvidentialChecker, check_evidential

state_checker = SemanticCompatibilityChecker(use_llm_coref=False)
evidential_checker = EvidentialChecker()
print("Models loaded!")

def predict_mesg(text: str, phenomenon: str) -> str:
    """MESG prediction"""
    if phenomenon == 'state_persistence':
        violations = state_checker.check_text(text)
        if violations:
            return 'INCONSISTENT'
        return 'CONSISTENT'
    
    elif phenomenon == 'evidential':
        result = check_evidential(text)
        return result.label
    
    elif phenomenon == 'prodrop':
        # Simple heuristic for prodrop
        words = text.lower().split()
        # Check for multiple subjects
        subjects = ['ali', 'ayşe', 'mehmet', 'ahmet', 'zeynep', 'anne', 'baba', 
                   'doktor', 'hemşire', 'öğretmen', 'müdür', 'mühendis', 'patron',
                   'sekreter']
        found_subjects = [s for s in subjects if s in text.lower()]
        
        # Check for "ve" (and) indicating multiple subjects
        if ' ve ' in text.lower() and len(found_subjects) >= 2:
            # Check if second sentence has explicit subject
            sentences = text.split('.')
            if len(sentences) >= 2:
                second = sentences[1].strip().lower()
                if not any(s in second for s in found_subjects):
                    return 'AMBIGUOUS'
        
        return 'CONSISTENT'
    
    return 'CONSISTENT'

# Evaluate
print("\n" + "-"*50)
print("Evaluating MESG on Independent Test Set...")
print("-"*50)

results = []
for ex in examples:
    text = ex['text']
    expected = ex['label']
    phenomenon = ex['phenomenon']
    
    predicted = predict_mesg(text, phenomenon)
    correct = (predicted == expected)
    
    results.append({
        'id': ex['id'],
        'text': text,
        'phenomenon': phenomenon,
        'expected': expected,
        'predicted': predicted,
        'correct': correct,
        'reason': ex.get('reason', '')
    })

# Calculate accuracy
correct_count = sum(r['correct'] for r in results)
total_count = len(results)
accuracy = correct_count / total_count * 100

print(f"\n>>> OVERALL ACCURACY: {accuracy:.1f}% ({correct_count}/{total_count})")

# Per-phenomenon breakdown
print("\nPer-phenomenon results:")
for phenom in ['state_persistence', 'evidential', 'prodrop']:
    phenom_results = [r for r in results if r['phenomenon'] == phenom]
    if phenom_results:
        phenom_correct = sum(r['correct'] for r in phenom_results)
        phenom_total = len(phenom_results)
        phenom_acc = phenom_correct / phenom_total * 100
        print(f"  {phenom:20}: {phenom_acc:5.1f}% ({phenom_correct}/{phenom_total})")

# Per-label breakdown
print("\nPer-label results:")
for label in ['CONSISTENT', 'INCONSISTENT', 'AMBIGUOUS']:
    label_results = [r for r in results if r['expected'] == label]
    if label_results:
        label_correct = sum(r['correct'] for r in label_results)
        label_total = len(label_results)
        label_acc = label_correct / label_total * 100
        print(f"  {label:15}: {label_acc:5.1f}% ({label_correct}/{label_total})")

# Show errors
errors = [r for r in results if not r['correct']]
print(f"\n{'-'*50}")
print(f"ERRORS ({len(errors)} total):")
print(f"{'-'*50}")

for e in errors:
    print(f"\n[{e['id']}] {e['phenomenon']}")
    print(f"  Text: {e['text']}")
    print(f"  Expected: {e['expected']} | Predicted: {e['predicted']}")
    print(f"  Reason: {e['reason']}")

# Confusion matrix
print(f"\n{'='*50}")
print("CONFUSION MATRIX")
print(f"{'='*50}")

labels = ['CONSISTENT', 'INCONSISTENT', 'AMBIGUOUS']
print(f"{'':15} | {'CONSISTENT':^12} | {'INCONSISTENT':^12} | {'AMBIGUOUS':^12}")
print("-"*60)

for true_label in labels:
    row = f"{true_label:15} |"
    for pred_label in labels:
        count = sum(1 for r in results if r['expected'] == true_label and r['predicted'] == pred_label)
        row += f" {count:^12} |"
    print(row)

# Save results
output = {
    'summary': {
        'total': total_count,
        'correct': correct_count,
        'accuracy': accuracy
    },
    'detailed_results': results
}

with open('results/independent_test_results.json', 'w', encoding='utf-8') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"\nResults saved to results/independent_test_results.json")

# Final comparison
print(f"\n{'='*70}")
print("FINAL COMPARISON: TurkTemp vs Independent Test")
print(f"{'='*70}")
print(f"""
+----------------------------+------------------+
|        Dataset             |    Accuracy      |
+----------------------------+------------------+
| TurkTemp (5-fold CV)       |     87.3%        |
| Independent Test Set       |     {accuracy:.1f}%        |
+----------------------------+------------------+

Interpretation:
- If Independent >= TurkTemp: Good generalization
- If Independent < TurkTemp: Possible overfitting
""")
