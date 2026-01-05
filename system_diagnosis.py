"""
MESG SİSTEM TANI RAPORU
=======================
Sistemin hangi bileşenleri sorunlu, nerede iyileştirme gerekli?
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
print("MESG SİSTEM TANI RAPORU")
print("=" * 80)

# ============================================================================
# SORUN 1: COREFERENCE RESOLUTION
# ============================================================================
print("\n" + "=" * 80)
print("[SORUN 1] COREFERENCE RESOLUTION")
print("=" * 80)

coref_problems = []
for ex in state_examples[:20]:
    graph = graph_builder.build_from_text(ex['text'])
    sentences = ex['text'].split('.')
    sentences = [s.strip() for s in sentences if s.strip()]
    
    # Eğer birden fazla entity varsa ve cümle sayısı kadar entity varsa → coref sorunu
    if len(graph.entities) > 1 and len(graph.entities) >= len(sentences):
        # Her cümle ayrı entity olmuş demek
        entity_names = [e.name for e in graph.entities.values()]
        coref_problems.append({
            'id': ex['id'],
            'text': ex['text'],
            'entities': entity_names,
            'expected': 1  # Genelde tek kişi
        })

print(f"\nTespit edilen coref sorunları: {len(coref_problems)}")
for p in coref_problems[:5]:
    print(f"\n  {p['id']}: '{p['text']}'")
    print(f"    Bulunan entity'ler: {p['entities']}")
    print(f"    Beklenen: Tek bir entity (örn: ilk isim)")

# ============================================================================
# SORUN 2: STATE DETECTION
# ============================================================================
print("\n" + "=" * 80)
print("[SORUN 2] STATE DETECTION")
print("=" * 80)

# Hangi state-changing verb'ler algılanıyor, hangileri algılanmıyor?
state_verbs = {
    'öldü': {'expected_state': 'ölü', 'detected': 0, 'missed': 0},
    'doğdu': {'expected_state': 'canlı/bebek', 'detected': 0, 'missed': 0},
    'emekli': {'expected_state': 'emekli', 'detected': 0, 'missed': 0},
    'mezun': {'expected_state': 'mezun', 'detected': 0, 'missed': 0},
    'boşandı': {'expected_state': 'boşanmış', 'detected': 0, 'missed': 0},
    'evlendi': {'expected_state': 'evli', 'detected': 0, 'missed': 0},
    'yoruldu': {'expected_state': 'yorgun', 'detected': 0, 'missed': 0},
    'uyudu': {'expected_state': 'uykuda', 'detected': 0, 'missed': 0},
}

for ex in state_examples:
    text_lower = ex['text'].lower()
    graph = graph_builder.build_from_text(ex['text'])
    detected_states = [s.state_type.lower() for s in graph.states.values()]
    
    for verb, info in state_verbs.items():
        if verb in text_lower:
            # Bu verb geçiyor, state algılandı mı?
            expected = info['expected_state'].lower()
            if any(expected.split('/')[0] in ds or expected.split('/')[-1] in ds for ds in detected_states):
                info['detected'] += 1
            else:
                info['missed'] += 1

print("\nState Detection Başarı Oranları:")
print("-" * 60)
print(f"{'Verb':<15} {'Beklenen State':<15} {'Algılanan':<10} {'Kaçırılan':<10} {'Oran':<10}")
print("-" * 60)
for verb, info in state_verbs.items():
    total = info['detected'] + info['missed']
    if total > 0:
        rate = info['detected'] / total * 100
        print(f"{verb:<15} {info['expected_state']:<15} {info['detected']:<10} {info['missed']:<10} {rate:.0f}%")

# ============================================================================
# SORUN 3: CONSTRAINT RULES - Kapsam Analizi
# ============================================================================
print("\n" + "=" * 80)
print("[SORUN 3] CONSTRAINT RULES KAPSAM ANALİZİ")
print("=" * 80)

# Hangi tutarsızlık türleri kural kapsamında?
inconsistency_types = {
    'ölüm_sonrası_eylem': {'examples': [], 'covered': True, 'rule': 'no_action_after_death'},
    'doğum_sonrası_imkansız': {'examples': [], 'covered': False, 'rule': 'YOK - eklenmeli'},
    'emeklilik_sonrası_çalışma': {'examples': [], 'covered': False, 'rule': 'YOK - eklenmeli'},
    'mezuniyet_sonrası_öğrencilik': {'examples': [], 'covered': False, 'rule': 'YOK - eklenmeli'},
    'boşanma_sonrası_evlilik': {'examples': [], 'covered': False, 'rule': 'YOK - eklenmeli'},
}

for ex in state_examples:
    if ex['label'] != 'INCONSISTENT':
        continue
    text = ex['text'].lower()
    
    if 'öldü' in text:
        inconsistency_types['ölüm_sonrası_eylem']['examples'].append(ex['id'])
    elif 'doğdu' in text:
        inconsistency_types['doğum_sonrası_imkansız']['examples'].append(ex['id'])
    elif 'emekli' in text:
        inconsistency_types['emeklilik_sonrası_çalışma']['examples'].append(ex['id'])
    elif 'mezun' in text:
        inconsistency_types['mezuniyet_sonrası_öğrencilik']['examples'].append(ex['id'])
    elif 'boşandı' in text:
        inconsistency_types['boşanma_sonrası_evlilik']['examples'].append(ex['id'])

print("\nTutarsızlık Türleri ve Kural Kapsamı:")
print("-" * 80)
for type_name, info in inconsistency_types.items():
    status = "✓ KAPSAMDA" if info['covered'] else "✗ KAPSAM DIŞI"
    print(f"\n{type_name}:")
    print(f"  Durum: {status}")
    print(f"  Kural: {info['rule']}")
    print(f"  Örnek sayısı: {len(info['examples'])}")
    if info['examples']:
        print(f"  Örnekler: {info['examples'][:3]}")

# ============================================================================
# SORUN 4: SEMANTIC REASONING EKSİKLİĞİ
# ============================================================================
print("\n" + "=" * 80)
print("[SORUN 4] SEMANTIC REASONING EKSİKLİĞİ")
print("=" * 80)

semantic_failures = []
for ex in state_examples:
    if ex['label'] != 'INCONSISTENT':
        continue
    
    graph = graph_builder.build_from_text(ex['text'])
    violations = constraint_solver.check_graph(graph)
    
    if not violations:
        # Tutarsızlık tespit edilemedi
        semantic_failures.append({
            'id': ex['id'],
            'text': ex['text'],
            'explanation': ex.get('explanation', 'N/A'),
            'reason': 'Semantic çıkarım yapılamadı'
        })

print(f"\nSemantic reasoning gerektiren ama başarısız örnekler: {len(semantic_failures)}")
for sf in semantic_failures[:5]:
    print(f"\n  {sf['id']}: '{sf['text']}'")
    print(f"    Açıklama: {sf['explanation']}")
    print(f"    Sorun: {sf['reason']}")

# ============================================================================
# ÖZET VE ÖNERİLER
# ============================================================================
print("\n" + "=" * 80)
print("ÖZET VE İYİLEŞTİRME ÖNERİLERİ")
print("=" * 80)

total_inconsistent = len([e for e in state_examples if e['label'] == 'INCONSISTENT'])
rule_covered = len(inconsistency_types['ölüm_sonrası_eylem']['examples'])
rule_uncovered = total_inconsistent - rule_covered

print(f"""
📊 MEVCUT DURUM:
- Toplam INCONSISTENT örnek: {total_inconsistent}
- Kural kapsamındaki: {rule_covered} ({rule_covered/total_inconsistent*100:.0f}%)
- Kural dışı kalan: {rule_uncovered} ({rule_uncovered/total_inconsistent*100:.0f}%)

🔴 TEMEL SORUNLAR:

1. COREFERENCE RESOLUTION ({len(coref_problems)} sorunlu örnek)
   - "Mehmet doğdu. Konuştu." → "Konuştu" ayrı entity oluyor
   - Pro-drop çözümlemesi yetersiz
   
2. STATE DETECTION
   - 'ölü' state iyi algılanıyor ✓
   - 'boşanmış', 'emekli', 'mezun' state'leri tespit ediliyor AMA
   - Bu state'lerin sonuçları (neyi engelledikleri) tanımlı DEĞİL
   
3. CONSTRAINT RULES (Ana sorun!)
   - Sadece 'ölüm sonrası eylem' kuralı çalışıyor
   - 'doğum sonrası imkansız eylemler' kuralı YOK
   - 'emeklilik sonrası çalışma' kuralı YOK
   - 'mezuniyet sonrası öğrencilik' kuralı YOK
   - 'boşanma sonrası evlilik' kuralı YOK

4. SEMANTIC REASONING
   - Kurallar yerine commonsense reasoning gerekiyor
   - "Bebek konuşamaz" gibi dünya bilgisi eksik

🟢 ÖNERİLEN İYİLEŞTİRMELER:

SEÇENEK A: KURAL TABANLI GELİŞTİRME (Kolay, Sınırlı)
   - Yeni kurallar ekle: doğum, emeklilik, mezuniyet, boşanma
   - Pro: Hızlı implementasyon
   - Con: Her yeni durum için yeni kural gerekir

SEÇENEK B: EMBEDDING-BASED SEMANTIC SIMILARITY (Orta, Genellenebilir)
   - State-Action uyumsuzluğunu embedding benzerliği ile tespit et
   - "bebek" state'i ile "araba kullan" action'ı uyumsuz
   - Pro: Yeni durumları otomatik kapsar
   - Con: False positive riski

SEÇENEK C: LLM-BASED REASONING (Güçlü, Pahalı)
   - Her örneği LLM'e sor: "Bu tutarlı mı?"
   - Pro: En yüksek doğruluk
   - Con: API maliyeti, hız

SEÇENEK D: HYBRID YAKLAŞIM (Önerilen)
   - Önce kural tabanlı kontrol (kesin durumlar)
   - Sonra embedding-based semantic check (genel durumlar)
   - Gerekirse LLM confirmation (belirsiz durumlar)
""")

# Test: Embedding-based yaklaşım demo
print("\n" + "=" * 80)
print("DEMO: EMBEDDING-BASED STATE-ACTION UYUMSUZLUK TESPİTİ")
print("=" * 80)

# Basit bir semantic incompatibility check
incompatible_pairs = {
    # state: [uyumsuz eylemler]
    'bebek': ['konuştu', 'yürüdü', 'koştu', 'araba kullandı', 'iş yaptı', 'sınava girdi'],
    'ölü': ['konuştu', 'yürüdü', 'koştu', 'yazdı', 'yedi', 'uyudu'],
    'emekli': ['işe gitti', 'mesaiye kaldı', 'vardiyaya çıktı', 'maaş bordrosu imzaladı'],
    'mezun': ['sınava girdi', 'ders aldı', 'okula gitti'],
    'boşanmış': ['evliliğini sürdürdü', 'eşiyle yaşadı', 'nikah yaptı'],
}

def simple_semantic_check(text):
    """Basit keyword-based semantic check (gerçekte embedding kullanılacak)"""
    text_lower = text.lower()
    
    # Doğum → bebek state
    if 'doğdu' in text_lower:
        for action in incompatible_pairs['bebek']:
            if action in text_lower:
                return f"UYUMSUZ: 'doğdu' (bebek state) + '{action}'"
    
    # Emeklilik
    if 'emekli' in text_lower:
        for action in incompatible_pairs['emekli']:
            if action in text_lower:
                return f"UYUMSUZ: 'emekli' state + '{action}'"
    
    # Mezuniyet
    if 'mezun' in text_lower:
        for action in incompatible_pairs['mezun']:
            if action in text_lower:
                return f"UYUMSUZ: 'mezun' state + '{action}'"
    
    # Boşanma
    if 'boşandı' in text_lower:
        for action in incompatible_pairs['boşanmış']:
            if action in text_lower:
                return f"UYUMSUZ: 'boşanmış' state + '{action}'"
    
    return None

# Test the semantic check on failures
print("\nSemantic check ile kaçırılan örnekleri tekrar test edelim:")
print("-" * 60)

recovered = 0
for sf in semantic_failures[:10]:
    result = simple_semantic_check(sf['text'])
    status = "✓ KURTARILDI" if result else "✗ HALA BAŞARISIZ"
    if result:
        recovered += 1
    print(f"\n{sf['id']}: '{sf['text']}'")
    print(f"  {status}")
    if result:
        print(f"  Tespit: {result}")

print(f"\n📊 Semantic check ile {recovered}/{len(semantic_failures[:10])} örnek kurtarıldı!")
