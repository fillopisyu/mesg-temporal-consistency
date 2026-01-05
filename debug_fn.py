"""Debug remaining false negatives"""
from src.constraints.semantic_checker import get_semantic_checker

checker = get_semantic_checker()

tests = [
    "Ali boşandı. Nikah yaptı.",
    "Zeynep emekli oldu. Toplantıya katıldı."
]

print("="*70)
print("DEBUGGING FALSE NEGATIVES")
print("="*70)

for test_text in tests:
    print(f"\nText: {test_text}")
    sentences = [s.strip() for s in test_text.split('.') if s.strip()]
    
    # Check boşanmış state
    state_key = "boşanmış kişi"
    state_embs = checker._state_embeddings.get(state_key, [])
    action_embs = checker._action_embeddings.get(state_key, [])
    
    print(f"\n  --- {state_key} ---")
    for sent in sentences:
        sent_emb = checker.model.encode([sent])[0]
        state_sim = checker._get_max_similarity(sent_emb, state_embs)
        action_sim = checker._get_max_similarity(sent_emb, action_embs)
        print(f"  '{sent}' -> state:{state_sim:.3f}, action:{action_sim:.3f}")
    
    # Check emekli state
    state_key = "emekli olmuş kişi"
    state_embs = checker._state_embeddings.get(state_key, [])
    action_embs = checker._action_embeddings.get(state_key, [])
    
    print(f"\n  --- {state_key} ---")
    for sent in sentences:
        sent_emb = checker.model.encode([sent])[0]
        state_sim = checker._get_max_similarity(sent_emb, state_embs)
        action_sim = checker._get_max_similarity(sent_emb, action_embs)
        print(f"  '{sent}' -> state:{state_sim:.3f}, action:{action_sim:.3f}")
    
    print("-"*70)
