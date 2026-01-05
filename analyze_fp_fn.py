"""Analyze false positives and negatives"""
import json

# Load results
with open('results/mesg_evaluation.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

results = data['results']

print("="*70)
print("FALSE POSITIVES (Expected CONSISTENT but predicted INCONSISTENT)")
print("="*70)
fp_count = 0
for r in results:
    if r['expected'] == 'CONSISTENT' and r.get('predicted') == 'INCONSISTENT':
        fp_count += 1
        print(f"\n{r['id']}:")
        print(f"  Text: {r['text']}")
        if r.get('violations'):
            print(f"  Violations: {r['violations']}")
        print("-"*70)

print(f"\nTotal False Positives: {fp_count}")

print("\n\n")
print("="*70)
print("FALSE NEGATIVES (Expected INCONSISTENT but predicted CONSISTENT)")
print("="*70)
fn_count = 0
for r in results:
    if r['expected'] == 'INCONSISTENT' and r.get('predicted') == 'CONSISTENT':
        fn_count += 1
        print(f"\n{r['id']}:")
        print(f"  Text: {r['text']}")
        print("-"*70)

print(f"\nTotal False Negatives: {fn_count}")
