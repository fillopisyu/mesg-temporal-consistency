"""Test LLM Coreference with Semantic Checker"""
from src.constraints.semantic_checker import check_semantic_compatibility

tests = [
    ('Ali öldü. Sonra koştu.', 'Aynı özne - INCONSISTENT olmalı'),
    ('Ali öldü. Ayşe koştu.', 'Farklı özne - CONSISTENT olmalı'),
    ('Mehmet doğdu. Sonra konuştu.', 'Aynı özne (bebek) - INCONSISTENT'),
    ('Mehmet doğdu. Ayşe konuştu.', 'Farklı özne - CONSISTENT olmalı'),
    ('Zeynep emekli oldu. İşe gitti.', 'Aynı özne - INCONSISTENT'),
    ('Zeynep emekli oldu. Ahmet işe gitti.', 'Farklı özne - CONSISTENT'),
]

print('='*70)
print('LLM COREFERENCE TEST - Özne Tabanlı Violation Detection')
print('='*70)

for text, desc in tests:
    violations = check_semantic_compatibility(text)
    result = 'INCONSISTENT' if violations else 'CONSISTENT'
    print(f'\nText: {text}')
    print(f'Desc: {desc}')
    print(f'Result: {result}')
    if violations:
        v = violations[0]
        subject = v.get('subject', 'unknown')
        print(f'  Subject: {subject}')
        print(f'  State: {v.get("state", "")}')
