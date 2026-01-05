"""
Debug Script - Sistem Kontrolü

1. Import kontrolü
2. Graf yapısı kontrolü  
3. Temporal mapping kontrolü
4. State detection kontrolü
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

print("╔" + "═" * 78 + "╗")
print("║" + " 🔧 SİSTEM DEBUG - DETAYLI KONTROL ".center(78) + "║")
print("╚" + "═" * 78 + "╝")


# ═══════════════════════════════════════════════════════════════════════════
# 1. IMPORT KONTROLÜ
# ═══════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 80)
print(" 📦 1. IMPORT KONTROLÜ")
print("=" * 80)

imports_status = {}

# transformers
try:
    import transformers
    imports_status['transformers'] = f"✅ v{transformers.__version__}"
except ImportError as e:
    imports_status['transformers'] = f"❌ {e}"

# sentence-transformers
try:
    import sentence_transformers
    imports_status['sentence-transformers'] = f"✅ v{sentence_transformers.__version__}"
except ImportError as e:
    imports_status['sentence-transformers'] = f"❌ {e}"

# torch
try:
    import torch
    imports_status['torch'] = f"✅ v{torch.__version__} (CUDA: {torch.cuda.is_available()})"
except ImportError as e:
    imports_status['torch'] = f"❌ {e}"

# zeyrek
try:
    import zeyrek
    imports_status['zeyrek'] = "✅"
except ImportError as e:
    imports_status['zeyrek'] = f"❌ {e}"

# networkx
try:
    import networkx as nx
    imports_status['networkx'] = f"✅ v{nx.__version__}"
except ImportError as e:
    imports_status['networkx'] = f"❌ {e}"

for pkg, status in imports_status.items():
    print(f"  {pkg}: {status}")


# ═══════════════════════════════════════════════════════════════════════════
# 2. SENTENCE TRANSFORMER DETAYLI TEST
# ═══════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 80)
print(" 🧠 2. SENTENCE TRANSFORMER TEST")
print("=" * 80)

try:
    from sentence_transformers import SentenceTransformer, util
    print("  ✅ Import başarılı")
    
    print("  📥 Model yükleniyor (ilk seferde indirilebilir)...")
    model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
    print("  ✅ Model yüklendi")
    
    # Test embedding
    test_sentences = ["Ali öldü.", "Ali can verdi.", "Ali koştu."]
    embeddings = model.encode(test_sentences)
    
    print(f"  📊 Embedding boyutu: {embeddings.shape}")
    
    # Similarity test
    sim_01 = util.cos_sim(embeddings[0], embeddings[1]).item()
    sim_02 = util.cos_sim(embeddings[0], embeddings[2]).item()
    
    print(f"  🔗 'öldü' vs 'can verdi' similarity: {sim_01:.3f}")
    print(f"  🔗 'öldü' vs 'koştu' similarity: {sim_02:.3f}")
    
    if sim_01 > sim_02:
        print("  ✅ Semantic similarity ÇALIŞIYOR!")
    else:
        print("  ⚠️ Similarity beklenenden farklı")

except Exception as e:
    print(f"  ❌ Hata: {e}")
    import traceback
    traceback.print_exc()


# ═══════════════════════════════════════════════════════════════════════════
# 3. SEMANTIC STATE DETECTOR TEST
# ═══════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 80)
print(" 🎯 3. SEMANTIC STATE DETECTOR TEST")
print("=" * 80)

try:
    from src.graph.semantic_state_detector import SemanticStateDetector, UnifiedStateDetector
    
    print("  📥 SemanticStateDetector yükleniyor...")
    detector = SemanticStateDetector()
    
    if detector.is_available():
        print("  ✅ Semantic Detector AKTIF (embeddings kullanıyor)")
    else:
        print("  ⚠️ Semantic Detector DEVRE DIŞI (sadece pattern)")
    
    # UnifiedStateDetector
    print("\n  📥 UnifiedStateDetector yükleniyor...")
    unified = UnifiedStateDetector()
    
    # Test
    test_cases = [
        ("Ali öldü.", "öl", "ölü"),
        ("Ayşe can verdi.", "can ver", "ölü"),
        ("Ali koştu.", "koş", "yorgun"),
        ("Dede gözlerini hayata yumdu.", None, "ölü"),
        ("Asker şehit düştü.", None, "ölü"),
    ]
    
    print("\n  📋 Detection testleri:")
    for sentence, verb_root, expected in test_cases:
        result = unified.detect(sentence, verb_root)
        detected = result['state_name'] if result else "YOK"
        source = result.get('source', '-') if result else "-"
        conf = f"{result['confidence']:.2f}" if result else "-"
        
        status = "✅" if detected == expected else "❌"
        print(f"  {status} \"{sentence}\" → {detected} (beklenen: {expected}, source: {source})")

except Exception as e:
    print(f"  ❌ Hata: {e}")
    import traceback
    traceback.print_exc()


# ═══════════════════════════════════════════════════════════════════════════
# 4. GRAF YAPISI KONTROLÜ
# ═══════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 80)
print(" 📊 4. GRAF YAPISI KONTROLÜ")
print("=" * 80)

try:
    from src.graph import GraphBuilder
    from src.morphology import MorphologyAnalyzer
    
    builder = GraphBuilder()
    morphology = MorphologyAnalyzer()
    
    test_text = "Ali öldü. Ali koştu."
    
    print(f"\n  📝 Test: \"{test_text}\"")
    
    # Morfolojik analiz
    print("\n  📖 Morfolojik Analiz:")
    analyses = morphology.analyze_text(test_text)
    for i, analysis in enumerate(analyses):
        print(f"    Cümle {i+1}: \"{analysis.raw_text}\"")
        verbs = analysis.get_verbs()
        for v in verbs:
            print(f"      → Fiil: {v.word} (kök: {v.root}, pos: {v.pos}, tense: {v.tense})")
            print(f"         temporal_value: {v.temporal_value}, polarity: {v.polarity}")
    
    # Graf oluştur
    print("\n  📊 Graf Oluşturma:")
    graph = builder.build_from_text(test_text)
    stats = graph.get_node_count()
    print(f"    Entities: {stats['entities']}")
    print(f"    Events: {stats['events']}")
    print(f"    States: {stats['states']}")
    print(f"    Edges: {stats['edges']}")
    
    # Entity detayları
    print("\n    📌 Entities:")
    for eid, entity in graph.entities.items():
        print(f"      - {entity.name} (id: {eid})")
    
    # Event detayları
    print("\n    📌 Events:")
    for eid, event in graph.events.items():
        print(f"      - {event.action} @ t={event.timestamp} (verb: {event.verb})")
    
    # State detayları
    print("\n    📌 States:")
    for sid, state in graph.states.items():
        print(f"      - {state.state_name} @ t={state.timestamp} (critical: {state.is_critical})")
    
    # Timeline
    print("\n    📌 Timeline:")
    timeline = graph.get_timeline()
    for t, node in timeline:
        node_type = type(node).__name__
        name = getattr(node, 'name', getattr(node, 'action', getattr(node, 'state_name', '?')))
        print(f"      t={t}: {node_type} - {name}")

except Exception as e:
    print(f"  ❌ Hata: {e}")
    import traceback
    traceback.print_exc()


# ═══════════════════════════════════════════════════════════════════════════
# 5. TEMPORAL MAPPING KONTROLÜ
# ═══════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 80)
print(" ⏰ 5. TEMPORAL MAPPING KONTROLÜ")
print("=" * 80)

try:
    from src.morphology.contextual_mapper import ContextualTemporalMapper
    
    mapper = ContextualTemporalMapper()
    
    test_sentences = [
        "Ali sabah kalktı.",
        "Ali kahvaltı yaptı.",
        "Ali işe gitti.",
        "Ali akşam eve döndü.",
        "Ali dün öldü.",
        "Ali bugün koştu.",
    ]
    
    print("\n  📋 Temporal değerler:")
    for sentence in test_sentences:
        adjusted, time_expr = mapper.adjust_temporal_value(0, sentence)
        discrete = mapper.get_discrete_value(adjusted)
        time_str = time_expr.text if time_expr else "-"
        print(f"    \"{sentence}\" → discrete: {discrete}, time_expr: {time_str}")

except Exception as e:
    print(f"  ❌ Hata: {e}")
    import traceback
    traceback.print_exc()


# ═══════════════════════════════════════════════════════════════════════════
# 6. KISIT KONTROLÜ
# ═══════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 80)
print(" ⚖️ 6. KISIT KONTROLÜ")
print("=" * 80)

try:
    from src.constraints import ConstraintSolver
    
    solver = ConstraintSolver()
    
    # Graf zaten yukarıda oluşturuldu
    print(f"\n  📝 Test: \"{test_text}\"")
    
    violations = solver.check_graph(graph)
    
    print(f"\n  📊 İhlal sayısı: {len(violations)}")
    for v in violations:
        print(f"    ⚠️ [{v.rule_id}] {v.message}")
    
    # Sonuç
    if violations:
        print("\n  ✅ Kısıt çözücü ÇALIŞIYOR - ihlaller tespit edildi")
    else:
        print("\n  ⚠️ Kısıt çözücü çalışıyor ama ihlal bulamadı")

except Exception as e:
    print(f"  ❌ Hata: {e}")
    import traceback
    traceback.print_exc()


# ═══════════════════════════════════════════════════════════════════════════
# 7. DOLAYLI İFADE EKLEMELERİ TEST
# ═══════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 80)
print(" 📚 7. DOLAYLI İFADE KONTROLÜ")
print("=" * 80)

try:
    from src.graph.semantic_state_detector import SemanticStateDetector
    
    # STATE_DEFINITIONS'daki ölüm phrase'lerini kontrol et
    detector = SemanticStateDetector()
    
    death_phrases = detector.STATE_DEFINITIONS.get('ölü', {}).get('phrases', [])
    print(f"\n  📋 'ölü' için tanımlı phrase sayısı: {len(death_phrases)}")
    print(f"  Örnekler: {death_phrases[:10]}")
    
    # Eksik phrase'ler
    missing_phrases = [
        "gözlerini hayata yumdu",
        "dünyaya veda etti",
        "son yolculuğuna çıktı",
        "Hakk'ın rahmetine kavuştu",
        "şehit düştü",
        "şehit oldu",
        "kalbi durdu",
        "nabzı yok",
    ]
    
    print(f"\n  📋 Eksik phrase'ler:")
    for phrase in missing_phrases:
        if phrase.lower() in [p.lower() for p in death_phrases]:
            print(f"    ✅ '{phrase}' - VAR")
        else:
            print(f"    ❌ '{phrase}' - YOK")

except Exception as e:
    print(f"  ❌ Hata: {e}")
    import traceback
    traceback.print_exc()


# ═══════════════════════════════════════════════════════════════════════════
# ÖZET
# ═══════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 80)
print(" 📊 ÖZET")
print("=" * 80)

print("""
🔍 TESPİT EDİLEN SORUNLAR:

1. ⚠️ sentence-transformers import edilemiyor olabilir
   → Çözüm: Semantic embeddings olmadan çalışıyor (pattern_only mode)

2. ❌ Dolaylı ifadeler (edebi ölüm) tanımlı değil
   → Çözüm: STATE_DEFINITIONS'a eklenmeli

3. ⚠️ Temporal mapping sorunlu olabilir
   → "sabah kalktı" vs "kahvaltı yaptı" aynı timestamp alıyor

4. ❌ Bağlam analizi yok
   → "Telefon öldü" vs "Ali öldü" ayrımı yapılamıyor
""")


if __name__ == "__main__":
    pass










