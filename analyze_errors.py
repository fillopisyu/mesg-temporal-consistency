"""
SORUN ANALİZİ
=============
Debug sonuçlarından tespit edilen sorunlar:
"""

import json
import sys
sys.path.insert(0, '.')

from src.graph.graph_builder import GraphBuilder
from src.constraints.constraint_solver import ConstraintSolver

# Initialize
graph_builder = GraphBuilder(use_stanza=True)
constraint_solver = ConstraintSolver()

# Load dataset
with open('data/datasets/turktemp_template.json', 'r', encoding='utf-8') as f:
    dataset = json.load(f)

state_examples = [e for e in dataset['test_cases'] if e['phenomenon'] == 'state_persistence']

print("=" * 80)
print("HATA ANALİZİ RAPORU")
print("=" * 80)

# Kategorize errors
false_negatives = []  # INCONSISTENT -> CONSISTENT (missed violations)
false_positives = []  # CONSISTENT -> INCONSISTENT (false violations)

for ex in state_examples:
    try:
        graph = graph_builder.build_from_text(ex['text'])
        violations = constraint_solver.check_graph(graph)
        prediction = 'INCONSISTENT' if violations else 'CONSISTENT'
        
        if ex['label'] == 'INCONSISTENT' and prediction == 'CONSISTENT':
            false_negatives.append({
                'id': ex['id'],
                'text': ex['text'],
                'expected': ex['label'],
                'explanation': ex.get('explanation', 'N/A'),
                'violations_count': len(violations) if violations else 0
            })
        elif ex['label'] == 'CONSISTENT' and prediction == 'INCONSISTENT':
            false_positives.append({
                'id': ex['id'],
                'text': ex['text'],
                'expected': ex['label'],
                'violations': [str(v) for v in violations]
            })
    except Exception as e:
        pass

print(f"\n[1] FALSE NEGATIVES (Kaçırılan Tutarsızlıklar): {len(false_negatives)}")
print("    INCONSISTENT olması gereken ama CONSISTENT tahmin edilen örnekler")
print("-" * 80)
for i, fn in enumerate(false_negatives[:10], 1):
    print(f"\n  {i}. {fn['id']}")
    print(f"     Metin: {fn['text']}")
    print(f"     Açıklama: {fn['explanation']}")

print(f"\n\n[2] FALSE POSITIVES (Yanlış Tutarsızlık Tespiti): {len(false_positives)}")
print("    CONSISTENT olması gereken ama INCONSISTENT tahmin edilen örnekler")
print("-" * 80)
for i, fp in enumerate(false_positives[:10], 1):
    print(f"\n  {i}. {fp['id']}")
    print(f"     Metin: {fp['text']}")
    print(f"     Yanlış violations:")
    for v in fp['violations'][:3]:
        print(f"       - {v[:100]}")

# Analyze patterns in false negatives
print("\n\n[3] FALSE NEGATIVE PATTERN ANALİZİ")
print("-" * 80)

keywords_fn = {}
for fn in false_negatives:
    text = fn['text'].lower()
    # Check for specific patterns
    for kw in ['öldü', 'doğdu', 'emekli', 'mezun', 'ayrıldı', 'bitti', 'evlendi', 'boşandı']:
        if kw in text:
            keywords_fn[kw] = keywords_fn.get(kw, 0) + 1

print("False negative örneklerde bulunan state-changing keywords:")
for kw, count in sorted(keywords_fn.items(), key=lambda x: -x[1]):
    print(f"  '{kw}': {count} örnek")

# Check specific problematic cases
print("\n\n[4] SPESİFİK SORUNLU ÖRNEK ANALİZİ")
print("-" * 80)

problem_texts = [
    "Mehmet doğdu. Konuştu.",  # Yeni doğan konuşamaz
    "Ali mezun oldu. Ertesi gün sınava girdi.",  # Mezun olduktan sonra sınava giremez
]

for text in problem_texts:
    print(f"\nMetin: '{text}'")
    graph = graph_builder.build_from_text(text)
    
    # Show graph structure
    print(f"  Entities: {len(graph.entities)}")
    for e in graph.entities.values():
        print(f"    - {e.name} (type: {e.entity_type})")
    
    print(f"  Events: {len(graph.events)}")
    for ev in graph.events.values():
        print(f"    - {ev.action} @t={ev.timestamp}")
    
    print(f"  States: {len(graph.states)}")
    for st in graph.states.values():
        print(f"    - {st.state_type} @t={st.timestamp}")
    
    violations = constraint_solver.check_graph(graph)
    print(f"  Violations: {len(violations) if violations else 0}")
    if violations:
        for v in violations:
            print(f"    - {v}")

print("\n\n[5] CONSTRAINT RULES ANALİZİ")
print("-" * 80)

# Check what rules exist
print("Aktif kurallar:")
for rule_name in constraint_solver.get_enabled_rules():
    print(f"  - {rule_name}")

print("\n" + "=" * 80)
print("SONUÇ VE ÖNERİLER")
print("=" * 80)

print(f"""
SORUNLAR:
1. {len(false_negatives)} INCONSISTENT örnek tespit edilemedi (False Negative)
2. {len(false_positives)} CONSISTENT örnek yanlış INCONSISTENT olarak işaretlendi (False Positive)

TEMEL NEDENLER:
1. 'doğdu' sonrası 'konuştu' gibi semantic impossibility tespit edilemiyor
2. 'mezun oldu' sonrası 'sınava girdi' gibi domain-specific rules eksik
3. Bazı state-changing verbs (emekli, mezun) için kurallar yetersiz

ÖNERİLEN ÇÖZÜMLER:
1. Commonsense KB'ye yeni kurallar ekle (doğum → konuşamaz, yürüyemez)
2. 'mezun oldu' → 'sınava giremez' gibi domain rules ekle
3. Temporal reasoning geliştir (ölüm = permanent, yorgunluk = temporary)
""")
