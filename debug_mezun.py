"""Debug mezun similarity scores"""
from src.constraints.semantic_checker import get_semantic_checker

checker = get_semantic_checker()

# Test mezun cümleler
test_text = "Ayşe mezun oldu. Ardından sınava girdi."
sentences = [s.strip() for s in test_text.split('.') if s.strip()]

print("="*60)
print(f"Testing: {test_text}")
print("="*60)

# Check all state keys
for state_key in ["yeni doğmuş bebek", "mezun olmuş öğrenci"]:
    state_embs = checker._state_embeddings.get(state_key, [])
    action_embs = checker._action_embeddings.get(state_key, [])
    
    print(f"\n--- State key: {state_key} ---")
    for sent in sentences:
        sent_emb = checker.model.encode([sent])[0]
        state_sim = checker._get_max_similarity(sent_emb, state_embs)
        action_sim = checker._get_max_similarity(sent_emb, action_embs)
        print(f"'{sent}'")
        print(f"  State sim: {state_sim:.3f}, Action sim: {action_sim:.3f}")
