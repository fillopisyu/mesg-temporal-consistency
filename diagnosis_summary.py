"""
MESG SISTEM TANI OZET RAPORU
"""
import json
import sys
sys.path.insert(0, '.')

# Suppress logging
import logging
logging.disable(logging.CRITICAL)

from src.graph.graph_builder import GraphBuilder
from src.constraints.constraint_solver import ConstraintSolver

graph_builder = GraphBuilder(use_stanza=True)
constraint_solver = ConstraintSolver()

with open('data/datasets/turktemp_template.json', 'r', encoding='utf-8') as f:
    dataset = json.load(f)

state_examples = [e for e in dataset['test_cases'] if e['phenomenon'] == 'state_persistence']

print('=' * 70)
print('SORUN 1: COREFERENCE RESOLUTION')
print('=' * 70)

coref_problems = 0
for ex in state_examples:
    graph = graph_builder.build_from_text(ex['text'])
    sentences = [s.strip() for s in ex['text'].split('.') if s.strip()]
    if len(graph.entities) >= len(sentences) and len(graph.entities) > 1:
        coref_problems += 1
        if coref_problems <= 3:
            entity_names = [e.name for e in graph.entities.values()]
            text = ex['text']
            print(f'Ornek: {text}')
            print(f'  Bulunan entityler: {entity_names}')
            print(f'  Sorun: Her cumle ayri entity olarak algilandi!')
            print()

print(f'TOPLAM COREF SORUNU: {coref_problems} / {len(state_examples)} ornek')

print()
print('=' * 70)
print('SORUN 2: EKSIK CONSTRAINT KURALLARI')
print('=' * 70)

def normalize_turkish(text):
    return text.lower().replace('ö', 'o').replace('ü', 'u').replace('ş', 's').replace('ı', 'i').replace('ğ', 'g').replace('ç', 'c')

# Count by category
categories = {
    'olum': {'count': 0, 'covered': True, 'desc': 'Olum sonrasi eylem'},
    'dogum': {'count': 0, 'covered': False, 'desc': 'Dogum sonrasi imkansiz eylem'},
    'emeklilik': {'count': 0, 'covered': False, 'desc': 'Emeklilik sonrasi calisma'},
    'mezuniyet': {'count': 0, 'covered': False, 'desc': 'Mezuniyet sonrasi ogrencilik'},
    'bosanma': {'count': 0, 'covered': False, 'desc': 'Bosanma sonrasi evlilik eylemi'},
}

for ex in state_examples:
    if ex['label'] != 'INCONSISTENT':
        continue
    text = normalize_turkish(ex['text'])
    
    if 'oldu' in text and ('sonra' in text or 'ardindan' in text):
        categories['olum']['count'] += 1
    if 'dogdu' in text:
        categories['dogum']['count'] += 1
    if 'emekli' in text:
        categories['emeklilik']['count'] += 1
    if 'mezun' in text:
        categories['mezuniyet']['count'] += 1
    if 'bosandi' in text:
        categories['bosanma']['count'] += 1

print()
total_inconsistent = len([e for e in state_examples if e['label'] == 'INCONSISTENT'])
print(f'Toplam INCONSISTENT ornek: {total_inconsistent}')
print()

for cat, info in categories.items():
    status = '✓ KURAL VAR' if info['covered'] else '✗ KURAL YOK'
    print(f'{cat.upper():12} : {info["count"]:2} ornek - {status} ({info["desc"]})')

# Calculate coverage
covered = categories['olum']['count']
uncovered = sum(info['count'] for cat, info in categories.items() if not info['covered'])
print()
print(f'Kural kapsamindaki: {covered} ornek ({covered/total_inconsistent*100:.0f}%)')
print(f'Kural kapsaminda OLMAYAN: {uncovered} ornek ({uncovered/total_inconsistent*100:.0f}%)')

print()
print('=' * 70)
print('SORUN 3: STATE-ACTION UYUMSUZLUGU TESPITI')
print('=' * 70)

# Test semantic approach
incompatible = {
    'bebek': ['konustu', 'yurudu', 'kostu', 'araba kullandi', 'sinava girdi'],
    'emekli': ['ise gitti', 'mesaiye kaldi', 'vardiyaya cikti', 'maas bordrosu imzaladi', 'toplantiya katildi'],
    'mezun': ['sinava girdi', 'ders aldi', 'okula gitti'],
    'bosanmis': ['evliligini surdurdu', 'esiyle yasadi', 'nikah yapti'],
}

def semantic_check(text):
    t = normalize_turkish(text)
    if 'dogdu' in t:
        for a in incompatible['bebek']:
            if a in t: return f"bebek + {a}"
    if 'emekli' in t:
        for a in incompatible['emekli']:
            if a in t: return f"emekli + {a}"
    if 'mezun' in t:
        for a in incompatible['mezun']:
            if a in t: return f"mezun + {a}"
    if 'bosandi' in t:
        for a in incompatible['bosanmis']:
            if a in t: return f"bosanmis + {a}"
    return None

# Test on rule-based failures
failures = []
for ex in state_examples:
    if ex['label'] != 'INCONSISTENT':
        continue
    graph = graph_builder.build_from_text(ex['text'])
    violations = constraint_solver.check_graph(graph)
    if not violations:
        failures.append(ex)

print(f'\nKural ile tespit edilemeyen INCONSISTENT ornekler: {len(failures)}')
print()

recovered = 0
still_failing = []
for f in failures:
    result = semantic_check(f['text'])
    if result:
        recovered += 1
        if recovered <= 5:
            print(f"✓ KURTARILDI: {f['text']}")
            print(f"  Tespit: {result}")
    else:
        still_failing.append(f)

print()
print(f'Semantic check ile kurtarilan: {recovered} / {len(failures)}')
print(f'Hala basarisiz: {len(still_failing)}')

if still_failing:
    print()
    print('HALA BASARISIZ ORNEKLER (daha gelismis teknik gerekli):')
    for sf in still_failing[:5]:
        print(f"  - {sf['text']}")
        print(f"    Aciklama: {sf.get('explanation', 'N/A')}")

print()
print('=' * 70)
print('SONUC VE AKSIYON PLANI')
print('=' * 70)

# Calculate potential improvement
current_correct = total_inconsistent - len(failures)
potential_correct = current_correct + recovered
current_acc = current_correct / total_inconsistent * 100
potential_acc = potential_correct / total_inconsistent * 100

print(f'''
MEVCUT DURUM:
- INCONSISTENT tespit orani: {current_correct}/{total_inconsistent} = {current_acc:.0f}%

SEMANTIC CHECK SONRASI POTANSIYEL:
- INCONSISTENT tespit orani: {potential_correct}/{total_inconsistent} = {potential_acc:.0f}%
- IYILESTIRME: +{potential_acc - current_acc:.0f}%

ANA SORUNLAR TESPIT EDILDI:
1. COREFERENCE: {coref_problems} ornekte pro-drop cozumleme hatasi
2. KURAL EKSIKLIGI: Sadece "olum" kurali var, diger state'ler yok
3. SEMANTIC REASONING: Commonsense bilgisi kullanilmiyor

ONERILEN COZUMLER:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

SECENEK A: State-Action Incompatibility Kurallarini Ekle
  - CommonsenseKB'ye yeni state-action kurallari ekle
  - Kolay implementasyon, sınırlı genelleme
  - Tahmini iyilestirme: +{potential_acc - current_acc:.0f}%

SECENEK B: Embedding-Based Semantic Similarity
  - State ve Action embedding'lerini karsilastir
  - "bebek" <-> "araba kullan" uyumsuzlugu tespit et
  - Daha genellenebilir, yeni durumlar icin de calisir

SECENEK C: LLM-Based Reasoning (Fallback)
  - Belirsiz durumlarda LLM'e sor
  - En yuksek dogruluk, ama maliyet yuksek
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ONERIM: SECENEK A ile baslayalim (hizli kazanim)
Ardindan SECENEK B ile genellestirme yapalim
''')
