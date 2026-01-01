"""
Mecazi İfade State Detection Testi
"""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.graph.ml_state_detector import get_hybrid_state_detector

detector = get_hybrid_state_detector()

print("="*70)
print("MECAZİ İFADE STATE DETECTION TEST")
print("="*70)

test_cases = [
    ("Ali öldü", "öldü"),
    ("Ali hayata gözlerini yumdu", "yumdu"),
    ("Ali son nefesini verdi", "verdi"),
    ("Ali ahirete irtihal etti", "etti"),
    ("Ali dünyadan göçtü", "göçtü"),
    ("Ali ebediyete intikal etti", "etti"),
]

print("\nTest Sonuçları:\n")

for sentence, verb in test_cases:
    result = detector.detect(sentence=sentence, action_verb=verb)
    
    if result and result.get('state_name'):
        state = result['state_name']
        conf = result.get('confidence', 0)
        source = result.get('source', 'unknown')
        
        # Critical mi?
        is_critical = "[CRITICAL]" if result.get('is_critical') else "          "
        
        print(f"{is_critical} '{sentence[:35]:35}' -> {state:10} (conf={conf:.2f}, {source})")
    else:
        print(f"           '{sentence[:35]:35}' -> TESPIT EDILEMEDI")

print("\n" + "="*70)
print("Semantic similarity embedding modeli mecazi ifadeleri yakalıyor mu?")
print("="*70)
