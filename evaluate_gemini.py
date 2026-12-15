import json
import os
import google.generativeai as genai
import time
from collections import defaultdict

from dotenv import load_dotenv

# Configure Gemini API
load_dotenv()  # GEMINI_API_KEY .env dosyasından okunur
genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel("models/gemini-2.5-flash")

# Load dataset
print("📂 Loading TurkTemp dataset...")
with open('data/datasets/turktemp_template.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

test_cases = data['test_cases']
print(f"✅ Loaded {len(test_cases)} test cases\n")

# Prompt template
PROMPT_TEMPLATE = """Sen bir Türkçe temporal consistency uzmanısın.

Metin: "{text}"

GÖREVİN: Bu metnin temporal (zamansal) tutarlılığını değerlendir.

KURALLAR:
1. Özne belirsizse → AMBIGUOUS
2. Kalıcı durum (ölmek, emekli olmak) sonrası eylem yapılamaz → INCONSISTENT
3. Birinci şahıs 'gördüm' sonra 'görmüş' → INCONSISTENT (evidential çelişkisi)
4. Tüm cümleler tutarlıysa → CONSISTENT

CEVAP: Sadece şunlardan birini yaz: CONSISTENT, INCONSISTENT, AMBIGUOUS

CEVAP:"""

# Results storage
results = []
correct = 0
total = 0

# Confusion matrix
confusion = defaultdict(lambda: defaultdict(int))

print("🚀 Starting Gemini evaluation...\n")
print("=" * 70)

for i, case in enumerate(test_cases):
    case_id = case['id']
    text = case['text']
    expected = case['label']
    phenomenon = case['phenomenon']
    
    # Generate prompt
    prompt = PROMPT_TEMPLATE.format(text=text)
    
    try:
        # Call Gemini API
        response = model.generate_content(prompt)
        prediction = response.text.strip().upper()
        
        # Clean prediction (remove extra text)
        if 'CONSISTENT' in prediction and 'INCONSISTENT' not in prediction:
            prediction = 'CONSISTENT'
        elif 'INCONSISTENT' in prediction:
            prediction = 'INCONSISTENT'
        elif 'AMBIGUOUS' in prediction:
            prediction = 'AMBIGUOUS'
        else:
            prediction = 'UNKNOWN'
        
        # Check correctness
        is_correct = (prediction == expected)
        if is_correct:
            correct += 1
        total += 1
        
        # Update confusion matrix
        confusion[expected][prediction] += 1
        
        # Store result
        result = {
            'id': case_id,
            'text': text,
            'phenomenon': phenomenon,
            'expected': expected,
            'predicted': prediction,
            'correct': is_correct
        }
        results.append(result)
        
        # Print progress
        status = "✅" if is_correct else "❌"
        print(f"[{i+1:3}/{total}] {case_id:15} {status} Expected: {expected:12} | Predicted: {prediction:12}")
        
        # Rate limiting (60 req/min = 1 req/sec)
        if (i + 1) % 10 == 0:
            print(f"   Progress: {correct}/{total} correct ({100*correct/total:.1f}%)")
        
        time.sleep(1)  # 1 second delay
        
    except Exception as e:
        print(f"❌ ERROR on {case_id}: {str(e)}")
        results.append({
            'id': case_id,
            'text': text,
            'phenomenon': phenomenon,
            'expected': expected,
            'predicted': 'ERROR',
            'correct': False,
            'error': str(e)
        })
        time.sleep(5)  # Longer delay on error

print("=" * 70)
print(f"\n📊 FINAL RESULTS:")
print(f"   Total: {total}")
print(f"   Correct: {correct}")
print(f"   Accuracy: {100*correct/total:.2f}%\n")

# Per-phenomenon accuracy
print("📈 Per-Phenomenon Accuracy:")
for phenomenon in ['prodrop_resolution', 'state_persistence', 'evidential_ambiguity']:
    phen_results = [r for r in results if r['phenomenon'] == phenomenon]
    phen_correct = sum(1 for r in phen_results if r['correct'])
    phen_total = len(phen_results)
    phen_acc = 100 * phen_correct / phen_total if phen_total > 0 else 0
    print(f"   {phenomenon:25} {phen_correct:3}/{phen_total:3} = {phen_acc:.1f}%")

# Confusion matrix
print("\n📋 Confusion Matrix:")
print("                    Predicted:")
print("Expected:     CONSISTENT  INCONSISTENT  AMBIGUOUS")
for expected_label in ['CONSISTENT', 'INCONSISTENT', 'AMBIGUOUS']:
    row = [
        confusion[expected_label]['CONSISTENT'],
        confusion[expected_label]['INCONSISTENT'],
        confusion[expected_label]['AMBIGUOUS']
    ]
    print(f"{expected_label:12}  {row[0]:10}  {row[1]:12}  {row[2]:9}")

# Save results
output = {
    'model': 'gemini-2.5-flash',
    'dataset': 'TurkTemp v1.0',
    'total_samples': total,
    'correct': correct,
    'accuracy': correct / total,
    'per_phenomenon': {
        phenomenon: {
            'correct': sum(1 for r in results if r['phenomenon'] == phenomenon and r['correct']),
            'total': len([r for r in results if r['phenomenon'] == phenomenon]),
            'accuracy': sum(1 for r in results if r['phenomenon'] == phenomenon and r['correct']) / len([r for r in results if r['phenomenon'] == phenomenon])
        } for phenomenon in ['prodrop_resolution', 'state_persistence', 'evidential_ambiguity']
    },
    'confusion_matrix': {k: dict(v) for k, v in confusion.items()},
    'results': results
}

with open('results/gemini_evaluation.json', 'w', encoding='utf-8') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"\n💾 Results saved to: results/gemini_evaluation.json")
print("\n🎉 Evaluation complete!")
