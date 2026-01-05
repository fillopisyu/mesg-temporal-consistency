"""
Sistematik Debug Script
=======================
1. Mimari doğru mu? (GraphBuilder, ConstraintSolver)
2. Test verileri doğru mu? (STATE örnekleri)
3. Doğru test ediyor muyuz? (violations detection)
"""

import json
import sys
sys.path.insert(0, '.')

print("=" * 70)
print("DEBUG 1: Mimari Testi")
print("=" * 70)

# 1. GraphBuilder'i test et
print("\n[1.1] GraphBuilder import ve init...")
try:
    from src.graph.graph_builder import GraphBuilder
    graph_builder = GraphBuilder(use_stanza=True)
    print("    OK - GraphBuilder yuklendi")
except Exception as e:
    print(f"    HATA: {e}")
    sys.exit(1)

# 2. ConstraintSolver'i test et
print("\n[1.2] ConstraintSolver import ve init...")
try:
    from src.constraints.constraint_solver import ConstraintSolver
    constraint_solver = ConstraintSolver()
    print("    OK - ConstraintSolver yuklendi")
    print(f"    Kurallar: {len(constraint_solver.rules) if hasattr(constraint_solver, 'rules') else 'N/A'}")
except Exception as e:
    print(f"    HATA: {e}")
    sys.exit(1)

# 3. ConstraintSolver metodlarini listele
print("\n[1.3] ConstraintSolver metodlari:")
methods = [m for m in dir(constraint_solver) if not m.startswith('_')]
for m in methods:
    print(f"    - {m}")

print("\n" + "=" * 70)
print("DEBUG 2: Basit Ornek Testi")
print("=" * 70)

# Basit bir INCONSISTENT ornek test et
test_text_inconsistent = "Ali oldu. Sonra kostu."
test_text_consistent = "Ali kostu. Sonra yoruldu."

print(f"\n[2.1] INCONSISTENT test: '{test_text_inconsistent}'")
try:
    graph1 = graph_builder.build_from_text(test_text_inconsistent)
    print(f"    Graph type: {type(graph1)}")
    print(f"    Graph attributes: {[a for a in dir(graph1) if not a.startswith('_')][:10]}")
    
    # Violations check
    violations1 = constraint_solver.check_graph(graph1)
    print(f"    Violations: {violations1}")
    print(f"    Violations type: {type(violations1)}")
    if violations1:
        print(f"    Violations count: {len(violations1)}")
        for v in violations1[:3]:
            print(f"      - {v}")
except Exception as e:
    print(f"    HATA: {e}")
    import traceback
    traceback.print_exc()

print(f"\n[2.2] CONSISTENT test: '{test_text_consistent}'")
try:
    graph2 = graph_builder.build_from_text(test_text_consistent)
    violations2 = constraint_solver.check_graph(graph2)
    print(f"    Violations: {violations2}")
    print(f"    Violations count: {len(violations2) if violations2 else 0}")
except Exception as e:
    print(f"    HATA: {e}")

print("\n" + "=" * 70)
print("DEBUG 3: Dataset Ornekleri Testi")
print("=" * 70)

# Dataset'ten birkaç STATE örneği al
with open('data/datasets/turktemp_template.json', 'r', encoding='utf-8') as f:
    dataset = json.load(f)

state_examples = [e for e in dataset['test_cases'] if e['phenomenon'] == 'state_persistence']
print(f"\nToplam STATE ornegi: {len(state_examples)}")

# Label dagiliimi
consistent = [e for e in state_examples if e['label'] == 'CONSISTENT']
inconsistent = [e for e in state_examples if e['label'] == 'INCONSISTENT']
ambiguous = [e for e in state_examples if e['label'] == 'AMBIGUOUS']
print(f"  CONSISTENT: {len(consistent)}")
print(f"  INCONSISTENT: {len(inconsistent)}")
print(f"  AMBIGUOUS: {len(ambiguous)}")

# 3 INCONSISTENT ornegi detayli test et
print("\n[3.1] INCONSISTENT orneklerini test et:")
print("-" * 70)
for i, ex in enumerate(inconsistent[:5], 1):
    print(f"\nOrnek {i}: {ex['id']}")
    print(f"  Metin: {ex['text']}")
    print(f"  Beklenen: {ex['label']}")
    print(f"  Aciklama: {ex.get('explanation', 'N/A')}")
    
    try:
        graph = graph_builder.build_from_text(ex['text'])
        violations = constraint_solver.check_graph(graph)
        prediction = 'INCONSISTENT' if violations else 'CONSISTENT'
        correct = prediction == ex['label']
        
        print(f"  Violations: {len(violations) if violations else 0}")
        if violations:
            for v in violations[:2]:
                print(f"    - {v}")
        print(f"  Tahmin: {prediction}")
        print(f"  Dogru mu: {'EVET' if correct else 'HAYIR'}")
    except Exception as e:
        print(f"  HATA: {e}")

# 3 CONSISTENT ornegi detayli test et  
print("\n[3.2] CONSISTENT orneklerini test et:")
print("-" * 70)
for i, ex in enumerate(consistent[:5], 1):
    print(f"\nOrnek {i}: {ex['id']}")
    print(f"  Metin: {ex['text']}")
    print(f"  Beklenen: {ex['label']}")
    
    try:
        graph = graph_builder.build_from_text(ex['text'])
        violations = constraint_solver.check_graph(graph)
        prediction = 'INCONSISTENT' if violations else 'CONSISTENT'
        correct = prediction == ex['label']
        
        print(f"  Violations: {len(violations) if violations else 0}")
        if violations:
            for v in violations[:2]:
                print(f"    - {v}")
        print(f"  Tahmin: {prediction}")
        print(f"  Dogru mu: {'EVET' if correct else 'HAYIR'}")
    except Exception as e:
        print(f"  HATA: {e}")

print("\n" + "=" * 70)
print("DEBUG 4: ConstraintSolver Kurallari Analizi")
print("=" * 70)

# ConstraintSolver'in hangi kurallari kontrol ettigini incele
print("\n[4.1] Constraint kurallarini listele:")
if hasattr(constraint_solver, 'rules'):
    for rule_name, rule in constraint_solver.rules.items():
        print(f"  - {rule_name}: {type(rule)}")
elif hasattr(constraint_solver, 'constraints'):
    for c in constraint_solver.constraints:
        print(f"  - {c}")
else:
    print("  Kurallar bulunamadi, check_graph metodunu inceleyelim...")

# check_graph metodunun kaynak kodunu goster
print("\n[4.2] check_graph metodu analizi:")
import inspect
try:
    source = inspect.getsource(constraint_solver.check_graph)
    print(source[:2000])
except Exception as e:
    print(f"  Kaynak kod alinamadi: {e}")

print("\n" + "=" * 70)
print("DEBUG 5: Graph Yapisi Analizi")
print("=" * 70)

# Bir ornegin graph yapisini detayli incele
test_text = "Adam oldu. Sonra yuruyuse cikti."
print(f"\n[5.1] Graph yapisi: '{test_text}'")
try:
    graph = graph_builder.build_from_text(test_text)
    
    # Graph'in tum attribute'larini listele
    print(f"\n  Graph attributes:")
    for attr in dir(graph):
        if not attr.startswith('_'):
            try:
                val = getattr(graph, attr)
                if not callable(val):
                    print(f"    {attr}: {type(val).__name__} = {str(val)[:100]}")
            except:
                pass
    
    # Eger entities, events, states varsa detayli goster
    if hasattr(graph, 'entities'):
        print(f"\n  Entities: {graph.entities}")
    if hasattr(graph, 'events'):
        print(f"\n  Events: {graph.events}")
    if hasattr(graph, 'states'):
        print(f"\n  States: {graph.states}")
    if hasattr(graph, 'edges'):
        print(f"\n  Edges: {graph.edges}")
        
except Exception as e:
    print(f"  HATA: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
print("DEBUG TAMAMLANDI")
print("=" * 70)
