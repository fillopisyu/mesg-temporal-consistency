"""
XNLI vs TurkTemp: Task Comparison
=================================
Bu script iki veri setinin FARKLI amaçlara hizmet ettiğini gösterir.
"""

from datasets import load_dataset
import json

print('='*70)
print('XNLI vs TurkTemp: Task Comparison')
print('='*70)

# XNLI examples
xnli = load_dataset('facebook/xnli', 'tr', split='test')

print('\n[XNLI-TR Task: Natural Language INFERENCE]')
print('-'*50)
print('Amac: Premise verildiginde Hypothesis MANTIKSAL olarak cikarilabilir mi?')
print('NOT: Zamansal tutarlilik ile ilgisi YOK!')
print()

label_map = {0: 'ENTAILMENT', 1: 'NEUTRAL', 2: 'CONTRADICTION'}
for i in range(5):
    ex = xnli[i]
    premise = ex['premise']
    hypothesis = ex['hypothesis']
    label = label_map[ex['label']]
    
    print(f'Ornek {i+1}:')
    print(f'  Premise:    {premise[:100]}')
    print(f'  Hypothesis: {hypothesis[:100]}')
    print(f'  Label:      {label}')
    print(f'  Aciklama:   {"Premise dogru ise Hypothesis de dogru" if label=="ENTAILMENT" else "Mantiksal iliski yok/celiski"}')
    print()

print('\n' + '='*70)
print('[TurkTemp Task: Temporal CONSISTENCY]')
print('-'*50)
print('Amac: Ayni metin icindeki cumlelerin ZAMANSAL tutarliligi')
print('Odak: Turkce morfoloji (evidential -mIs/-DI, pro-drop, state)')
print()

with open('data/datasets/turktemp_template.json', 'r', encoding='utf-8') as f:
    turktemp = json.load(f)

for ex in turktemp['test_cases'][:5]:
    print(f'Ornek {ex["id"]}:')
    print(f'  Text:       {ex["text"]}')
    print(f'  Label:      {ex["label"]}')
    print(f'  Phenomenon: {ex["phenomenon"]}')
    if 'explanation' in ex:
        print(f'  Aciklama:   {ex["explanation"][:80]}...')
    print()

print('\n' + '='*70)
print('SONUC: Neden %37 aldik?')
print('='*70)
print("""
XNLI Task:
  - "Ali doktor" + "Ali hastanede calisiyor" -> ENTAILMENT (mantiksal cikarim)
  - Zamansal/morfolojik analiz GEREKSIZ
  
TurkTemp Task:
  - "Ali oldu. Kostu." -> INCONSISTENT (zamansal tutarsizlik)
  - "Ben gordum. Ali gelmis." -> INCONSISTENT (evidential celiski)
  - Mantiksal cikarim DEGIL, morfolojik analiz
  
Bu iki task birbirine uygun DEGIL!
XNLI'de %37 almak = sistemin YANLIS calistigini gostermez.
Sadece FARKLI bir task icin tasarlandigini gosterir.
""")

print('\n' + '='*70)
print('Dogru External Validation Icin Oneriler:')
print('='*70)
print("""
1. Turkish Temporal Reasoning Dataset (varsa)
2. Turkish Event Ordering Dataset
3. Kendi olusturacagimiz temporal consistency test seti
4. Cross-lingual temporal consistency (Ingilizce -> Turkce ceviri)
""")
