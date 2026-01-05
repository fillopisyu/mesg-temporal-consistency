"""Test semantic checker"""
from src.constraints.semantic_checker import check_semantic_compatibility

# Test cases
tests = [
    "Ali 2020'de doğdu. Sonra konuştu.",
    "Ahmet emekli oldu. Ertesi gün işe gitti.",
    "Ayşe mezun oldu. Ardından sınava girdi.",
    "Ali okula gitti. Sonra eve döndü.",  # Bu tutarlı
    "Bebek dünyaya geldi. Araba kullandı.",
    "Mehmet boşandı. Eşiyle tatile çıktı.",
]

print("="*60)
print("SEMANTIC CHECKER TEST")
print("="*60)

for t in tests:
    print(f"\nText: {t}")
    violations = check_semantic_compatibility(t)
    if violations:
        for v in violations:
            msg = v.get("message", "")
            state_sim = v.get("state_similarity", 0)
            action_sim = v.get("action_similarity", 0)
            print(f"  -> VIOLATION: {msg}")
            print(f"     State sim: {state_sim:.2f}, Action sim: {action_sim:.2f}")
    else:
        print("  -> No violations (CONSISTENT)")
    print("-"*60)
