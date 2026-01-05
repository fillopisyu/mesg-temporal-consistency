"""Debug semantic similarity scores"""
from src.constraints.semantic_checker import get_semantic_checker

checker = get_semantic_checker()

# Test doğum cümleleri
test_sentences = [
    "Ali 2020'de doğdu",
    "Sonra konuştu",
    "doğdu",
    "dünyaya geldi",
    "bebek olarak",
]

print("="*60)
print("SIMILARITY SCORES DEBUG")
print("="*60)

# State key
state_key = "yeni doğmuş bebek"
state_embs = checker._state_embeddings.get(state_key, [])
action_embs = checker._action_embeddings.get(state_key, [])

print(f"\nState key: {state_key}")
print(f"State embeddings count: {len(state_embs)}")
print(f"Action embeddings count: {len(action_embs)}")

print("\n--- Testing state similarities ---")
for sent in test_sentences:
    sent_emb = checker.model.encode([sent])[0]
    state_sim = checker._get_max_similarity(sent_emb, state_embs)
    action_sim = checker._get_max_similarity(sent_emb, action_embs)
    print(f"'{sent}'")
    print(f"  State sim: {state_sim:.3f}, Action sim: {action_sim:.3f}")
