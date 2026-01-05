"""Debug emekli similarity scores"""
from src.constraints.semantic_checker import get_semantic_checker

checker = get_semantic_checker()

# Test emekli cümleler
test_text = "Ahmet emekli oldu. Ertesi gün işe gitti."
sentences = [s.strip() for s in test_text.split('.') if s.strip()]

print("="*60)
print(f"Testing: {test_text}")
print("="*60)

# State key
state_key = "emekli olmuş kişi"
state_embs = checker._state_embeddings.get(state_key, [])
action_embs = checker._action_embeddings.get(state_key, [])

print(f"\nState key: {state_key}")
print(f"State embeddings count: {len(state_embs)}")
print(f"Action embeddings count: {len(action_embs)}")

print("\n--- Sentence similarities ---")
for sent in sentences:
    sent_emb = checker.model.encode([sent])[0]
    state_sim = checker._get_max_similarity(sent_emb, state_embs)
    action_sim = checker._get_max_similarity(sent_emb, action_embs)
    print(f"'{sent}'")
    print(f"  State sim: {state_sim:.3f}, Action sim: {action_sim:.3f}")

# Also check verb extraction
print("\n--- Verb extraction ---")
for sent in sentences:
    words = sent.split()
    key_words = [w for w in words if any(w.endswith(suffix) for suffix in ['du', 'dı', 'di', 'dü', 'tu', 'tı', 'ti', 'tü', 'muş', 'mış', 'miş', 'müş'])]
    key_phrase = ' '.join(key_words) if key_words else sent
    print(f"'{sent}' -> '{key_phrase}'")
    
    kp_emb = checker.model.encode([key_phrase])[0]
    state_sim = checker._get_max_similarity(kp_emb, state_embs)
    action_sim = checker._get_max_similarity(kp_emb, action_embs)
    print(f"  Key phrase state sim: {state_sim:.3f}, action sim: {action_sim:.3f}")
