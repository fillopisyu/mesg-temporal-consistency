"""
ML-Based Temporal Consistency Checker
=====================================
Rule-based yerine ML classifier kullanan yaklaşım.
Sentence Transformers + Random Forest/SVM
"""

import json
import os
import numpy as np
from collections import Counter
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sentence_transformers import SentenceTransformer
import warnings
warnings.filterwarnings('ignore')

print("="*70)
print("ML-BASED TEMPORAL CONSISTENCY CHECKER")
print("="*70)

# Load sentence transformer
print("\n[1] Loading Sentence Transformer...")
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
print("Model loaded!")

# Load TurkTemp data
print("\n[2] Loading TurkTemp dataset...")
with open('data/datasets/turktemp_template.json', 'r', encoding='utf-8') as f:
    turktemp = json.load(f)

examples = turktemp['test_cases']
print(f"Total examples: {len(examples)}")

# Prepare data
print("\n[3] Preparing features...")

texts = []
labels = []
label_map = {'CONSISTENT': 0, 'INCONSISTENT': 1, 'AMBIGUOUS': 2}
reverse_label_map = {0: 'CONSISTENT', 1: 'INCONSISTENT', 2: 'AMBIGUOUS'}

for ex in examples:
    text = ex['text']
    label = ex['label']
    texts.append(text)
    labels.append(label_map[label])

# Create embeddings
print("Creating embeddings...")
embeddings = model.encode(texts, show_progress_bar=True)
print(f"Embedding shape: {embeddings.shape}")

X = np.array(embeddings)
y = np.array(labels)

print(f"\nLabel distribution: {Counter(y)}")

# Cross-validation with multiple classifiers
print("\n[4] Cross-Validation (5-fold)...")
print("-"*50)

classifiers = {
    'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
    'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
    'SVM (RBF)': SVC(kernel='rbf', random_state=42),
    'Gradient Boosting': GradientBoostingClassifier(n_estimators=100, random_state=42)
}

best_clf_name = None
best_score = 0

for name, clf in classifiers.items():
    scores = cross_val_score(clf, X, y, cv=5, scoring='accuracy')
    mean_score = scores.mean() * 100
    std_score = scores.std() * 100
    print(f"{name:25}: {mean_score:.1f}% (+/- {std_score:.1f}%)")
    
    if mean_score > best_score:
        best_score = mean_score
        best_clf_name = name

print(f"\nBest classifier: {best_clf_name} with {best_score:.1f}%")

# Train best classifier on full TurkTemp
print("\n[5] Training best classifier on full TurkTemp...")
best_clf = classifiers[best_clf_name]
best_clf.fit(X, y)
print("Training complete!")

# Save the model for later use
import pickle
os.makedirs('models', exist_ok=True)
with open('models/ml_temporal_classifier.pkl', 'wb') as f:
    pickle.dump({'classifier': best_clf, 'label_map': reverse_label_map}, f)
print("Model saved to models/ml_temporal_classifier.pkl")

# Now test on Real World test set
print("\n" + "="*70)
print("[6] REAL WORLD TEST - ML vs Rule-Based")
print("="*70)

# Load real world test
from real_world_test import REAL_WORLD_TEST

real_texts = [ex['text'] for ex in REAL_WORLD_TEST]
real_labels = [label_map[ex['label']] for ex in REAL_WORLD_TEST]

# Get embeddings for real world
real_embeddings = model.encode(real_texts)

# ML Predictions
ml_predictions = best_clf.predict(real_embeddings)

# Calculate ML accuracy
ml_correct = sum(p == l for p, l in zip(ml_predictions, real_labels))
ml_accuracy = ml_correct / len(real_labels) * 100

print(f"\nML-Based Accuracy: {ml_accuracy:.1f}% ({ml_correct}/{len(real_labels)})")

# Per-label breakdown
print("\nPer-label ML results:")
for label_id, label_name in reverse_label_map.items():
    label_mask = [l == label_id for l in real_labels]
    if any(label_mask):
        label_preds = [p for p, m in zip(ml_predictions, label_mask) if m]
        label_true = [l for l, m in zip(real_labels, label_mask) if m]
        label_correct = sum(p == t for p, t in zip(label_preds, label_true))
        label_total = sum(label_mask)
        print(f"  {label_name:15}: {label_correct}/{label_total} = {label_correct/label_total*100:.1f}%")

# Confusion matrix
print("\nConfusion Matrix (ML):")
cm = confusion_matrix(real_labels, ml_predictions)
print(f"{'':15} | CONS | INCONS | AMBIG")
print("-"*45)
for i, label in enumerate(['CONSISTENT', 'INCONSISTENT', 'AMBIGUOUS']):
    row = f"{label:15} |"
    for j in range(3):
        row += f" {cm[i][j]:4} |"
    print(row)

# Show ML errors
print("\nML Errors:")
print("-"*50)
for i, ex in enumerate(REAL_WORLD_TEST):
    pred = ml_predictions[i]
    true = real_labels[i]
    if pred != true:
        print(f"[{ex['id']}] {ex['text'][:60]}...")
        print(f"  Expected: {reverse_label_map[true]} | Predicted: {reverse_label_map[pred]}")
        print()

# Final comparison
print("\n" + "="*70)
print("FINAL COMPARISON: Rule-Based vs ML-Based")
print("="*70)
print(f"""
+-------------------------+------------------+------------------+
|        Approach         |    TurkTemp      |   Real World     |
+-------------------------+------------------+------------------+
| Rule-Based (MESG)       |     87.3%        |     48.0%        |
| ML-Based ({best_clf_name[:15]:15}) |     {best_score:.1f}%        |     {ml_accuracy:.1f}%        |
+-------------------------+------------------+------------------+

Improvement on Real World: {ml_accuracy - 48.0:+.1f}%
""")

# Bonus: Try with augmented features
print("\n" + "="*70)
print("[BONUS] Enhanced Features: Embeddings + Hand-crafted")
print("="*70)

def extract_features(text):
    """Extract hand-crafted features"""
    text_lower = text.lower()
    
    features = []
    
    # Death-related keywords
    death_words = ['öldü', 'ölmüş', 'vefat', 'hayatını kaybetti', 'cenaze', 'defin']
    features.append(sum(1 for w in death_words if w in text_lower))
    
    # State change keywords
    state_words = ['sattım', 'sattı', 'kırıldı', 'bozuldu', 'yandı', 'çöktü', 'iptal', 
                   'kapandı', 'bitti', 'tükendi', 'battı', 'iflas']
    features.append(sum(1 for w in state_words if w in text_lower))
    
    # Recovery keywords
    recovery_words = ['tamir', 'kurtardı', 'canlandırdı', 'iyileşti', 'düzeldi', 
                      'yeniden', 'tekrar açıldı']
    features.append(sum(1 for w in recovery_words if w in text_lower))
    
    # Multiple subjects indicator
    features.append(1 if ' ve ' in text_lower or ' ile ' in text_lower else 0)
    
    # Evidential markers
    evid_markers = ['mış', 'miş', 'muş', 'müş']
    def_markers = ['dı', 'di', 'du', 'dü', 'tı', 'ti', 'tu', 'tü']
    
    has_evid = any(m in text_lower for m in evid_markers)
    has_def = any(m in text_lower for m in def_markers)
    features.append(1 if has_evid else 0)
    features.append(1 if has_def else 0)
    features.append(1 if has_evid and has_def else 0)  # Mixed tense
    
    # First person indicators
    first_person = ['ben', 'benim', 'beni', 'bana', 'gördüm', 'yaptım', 'ettim', 
                   'hissettim', 'duydum', 'bildim']
    features.append(sum(1 for w in first_person if w in text_lower))
    
    # Sentence count
    features.append(text.count('.'))
    
    return features

# Create enhanced features
print("Creating enhanced features...")
enhanced_X_train = []
for i, text in enumerate(texts):
    emb = embeddings[i]
    feat = extract_features(text)
    enhanced_X_train.append(np.concatenate([emb, feat]))

enhanced_X_train = np.array(enhanced_X_train)

enhanced_X_test = []
for i, text in enumerate(real_texts):
    emb = real_embeddings[i]
    feat = extract_features(text)
    enhanced_X_test.append(np.concatenate([emb, feat]))

enhanced_X_test = np.array(enhanced_X_test)

print(f"Enhanced feature shape: {enhanced_X_train.shape}")

# Train with enhanced features
print("\nCross-validation with enhanced features:")
enhanced_clf = GradientBoostingClassifier(n_estimators=100, random_state=42)
enhanced_scores = cross_val_score(enhanced_clf, enhanced_X_train, y, cv=5)
print(f"TurkTemp CV: {enhanced_scores.mean()*100:.1f}% (+/- {enhanced_scores.std()*100:.1f}%)")

# Train and test
enhanced_clf.fit(enhanced_X_train, y)
enhanced_preds = enhanced_clf.predict(enhanced_X_test)

enhanced_correct = sum(p == l for p, l in zip(enhanced_preds, real_labels))
enhanced_accuracy = enhanced_correct / len(real_labels) * 100

print(f"Real World Test: {enhanced_accuracy:.1f}% ({enhanced_correct}/{len(real_labels)})")

# Per-label for enhanced
print("\nPer-label Enhanced ML results:")
for label_id, label_name in reverse_label_map.items():
    label_mask = [l == label_id for l in real_labels]
    if any(label_mask):
        label_preds = [p for p, m in zip(enhanced_preds, label_mask) if m]
        label_true = [l for l, m in zip(real_labels, label_mask) if m]
        label_correct = sum(p == t for p, t in zip(label_preds, label_true))
        label_total = sum(label_mask)
        print(f"  {label_name:15}: {label_correct}/{label_total} = {label_correct/label_total*100:.1f}%")

# Final summary
print("\n" + "="*70)
print("FINAL SUMMARY")
print("="*70)
print(f"""
+-----------------------------+------------------+------------------+
|          Approach           |    TurkTemp      |   Real World     |
+-----------------------------+------------------+------------------+
| Rule-Based (MESG)           |     87.3%        |     48.0%        |
| ML (Embeddings only)        |     {best_score:.1f}%        |     {ml_accuracy:.1f}%        |
| ML (Embeddings + Features)  |     {enhanced_scores.mean()*100:.1f}%        |     {enhanced_accuracy:.1f}%        |
+-----------------------------+------------------+------------------+
""")

# Save enhanced model
with open('models/ml_enhanced_classifier.pkl', 'wb') as f:
    pickle.dump({
        'classifier': enhanced_clf, 
        'label_map': reverse_label_map,
        'feature_extractor': extract_features
    }, f)
print("Enhanced model saved to models/ml_enhanced_classifier.pkl")
