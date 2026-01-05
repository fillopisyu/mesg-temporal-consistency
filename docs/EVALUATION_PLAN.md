# TurkTemp Evaluation Plan

## 🎯 RESEARCH QUESTIONS

**RQ1:** How well do LLMs detect temporal inconsistencies in Turkish text?

**RQ2:** Which linguistic phenomena are most challenging for LLMs?

**RQ3:** Does morphological analysis improve temporal consistency detection?

---

## 📊 EXPERIMENTAL DESIGN

### Systems to Evaluate

| System | Type | Access | Cost |
|--------|------|--------|------|
| Gemini 1.5 Pro | LLM (zero-shot) | Google API | **FREE** (60 req/min) |
| Gemini 1.5 Flash | LLM (zero-shot) | Google API | **FREE** (faster) |
| MESG | Morphology + Rules | Local | Free |
| Gemini + Morph Hints | LLM + Features | Google API | **FREE** |

---

## 🧪 EXPERIMENT 1: Zero-Shot LLM Evaluation

### Prompt Template (Turkish)

```
Metin: "{text}"

Soru: Bu metin zamansal olarak tutarlı mı?

Seçenekler:
- CONSISTENT: Zamansal olarak tutarlı
- INCONSISTENT: Zamansal olarak tutarsız (çelişki var)
- AMBIGUOUS: Belirsiz (bağlama göre değişir)

Cevap: [sadece etiket ver, açıklama yapma]
```

### Implementation

```python
import google.generativeai as genai

# Configure API
genai.configure(api_key="AIzaSyAmS4S9AMHt0MzAP6KdPdrBEwAOslIaS0w")

def evaluate_llm(test_case, model="gemini-1.5-pro"):
    prompt = f"""
    Metin: "{test_case['text']}"
    
    Soru: Bu metin zamansal olarak tutarlı mı?
    
    Seçenekler:
    - CONSISTENT: Zamansal olarak tutarlı
    - INCONSISTENT: Zamansal olarak tutarsız (çelişki var)
    - AMBIGUOUS: Belirsiz (bağlama göre değişir)
    
    Cevap: [sadece CONSISTENT, INCONSISTENT veya AMBIGUOUS yaz]
    """
    
    model = genai.GenerativeModel(model)
    response = model.generate_content(
        prompt,
        generation_config=genai.GenerationConfig(temperature=0)
    )
    
    prediction = response.text.strip()
    return prediction
```

### Expected Output

```json
{
  "id": "PRODROP_001",
  "text": "Ali parkta koştu. Sonra dinlendi.",
  "gold_label": "CONSISTENT",
  "gpt4_prediction": "CONSISTENT",
  "gpt35_prediction": "CONSISTENT",
  "correct_gpt4": true,
  "correct_gpt35": true
}
```

---

## 🧪 EXPERIMENT 2: MESG System Evaluation

### Methodology

Use existing MESG pipeline:

```python
from src.graph.graph_builder import GraphBuilder
from src.constraints.constraint_solver import ConstraintSolver

def evaluate_mesg(test_case):
    builder = GraphBuilder(use_stanza=True)
    solver = ConstraintSolver(mode='permissive')
    
    # Build graph
    graph = builder.build_from_text(test_case['text'])
    
    # Check violations
    violations = solver.check_graph(graph)
    
    # Map to label
    if len(violations) == 0:
        prediction = "CONSISTENT"
    elif any(v.severity == 'critical' for v in violations):
        prediction = "INCONSISTENT"
    else:
        prediction = "AMBIGUOUS"
    
    return {
        "prediction": prediction,
        "violations": len(violations),
        "details": [v.to_dict() for v in violations]
    }
```

### Expected Output

```json
{
  "id": "STATE_001",
  "text": "Ali öldü. Sonra camları sildi.",
  "gold_label": "INCONSISTENT",
  "mesg_prediction": "INCONSISTENT",
  "violations": 1,
  "triggered_rule": "no_action_after_death",
  "correct": true
}
```

---

## 🧪 EXPERIMENT 3: Morphology-Aware Prompting

### Enhanced Prompt Template

```
Metin: "{text}"

Morfolojik İpuçları:
- Cümle 1: Fiil="{verb1}", Zaman={tense1}, Kişi={person1}
- Cümle 2: Fiil="{verb2}", Zaman={tense2}, Kişi={person2}

Soru: Bu metin zamansal olarak tutarlı mı?

Cevap: [CONSISTENT/INCONSISTENT/AMBIGUOUS]
```

### Implementation

```python
def evaluate_llm_with_morph(test_case, model="gemini-1.5-pro"):
    # Extract morphological features from MESG
    analysis = morphology_analyzer.analyze_text(test_case['text'])
    
    morph_hints = []
    for i, sent in enumerate(analysis):
        if sent.main_verb:
            hint = f"- Cümle {i+1}: Fiil=\"{sent.main_verb.root}\", "
            hint += f"Zaman={sent.main_verb.tense.value}, "
            hint += f"Kişi={sent.main_verb.person.value}"
            morph_hints.append(hint)
    
    prompt = f"""
    Metin: "{test_case['text']}"
    
    Morfolojik İpuçları:
    {chr(10).join(morph_hints)}
    
    Soru: Bu metin zamansal olarak tutarlı mı?
    
    Cevap: [CONSISTENT/INCONSISTENT/AMBIGUOUS]
    """
    
    model = genai.GenerativeModel(model)
    response = model.generate_content(prompt, generation_config=genai.GenerationConfig(temperature=0))
    return response.text.strip()
```

### Research Question
**Does providing morphological features improve LLM accuracy?**

Expected improvement: +5-10% accuracy

---

## 📈 EVALUATION METRICS

### Primary Metrics

```python
def calculate_metrics(predictions, gold_labels):
    from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
    
    accuracy = accuracy_score(gold_labels, predictions)
    f1_macro = f1_score(gold_labels, predictions, average='macro')
    f1_per_class = f1_score(gold_labels, predictions, average=None)
    
    cm = confusion_matrix(gold_labels, predictions, 
                         labels=['CONSISTENT', 'INCONSISTENT', 'AMBIGUOUS'])
    
    return {
        'accuracy': accuracy,
        'f1_macro': f1_macro,
        'f1_consistent': f1_per_class[0],
        'f1_inconsistent': f1_per_class[1],
        'f1_ambiguous': f1_per_class[2],
        'confusion_matrix': cm
    }
```

### Per-Phenomenon Analysis

```python
def analyze_by_phenomenon(results):
    phenomena = ['prodrop_resolution', 'state_persistence', 'evidential_ambiguity']
    
    for phenom in phenomena:
        subset = [r for r in results if r['phenomenon'] == phenom]
        
        gold = [r['gold_label'] for r in subset]
        gpt4 = [r['gpt4_prediction'] for r in subset]
        mesg = [r['mesg_prediction'] for r in subset]
        
        print(f"\n{phenom}:")
        print(f"  GPT-4 Accuracy: {accuracy_score(gold, gpt4):.2%}")
        print(f"  MESG Accuracy: {accuracy_score(gold, mesg):.2%}")
```

---

## 📋 RESULTS TEMPLATE

### Table 1: Overall Performance

| System | Accuracy | F1-Macro | F1-CONS | F1-INCONS | F1-AMB |
|--------|----------|----------|---------|-----------|--------|
| GPT-4 | 75% | 0.72 | 0.81 | 0.78 | 0.58 |
| GPT-3.5 | 67% | 0.64 | 0.75 | 0.69 | 0.48 |
| MESG | 73% | 0.70 | 0.78 | 0.84 | 0.48 |
| GPT-4+Morph | **80%** | **0.77** | 0.85 | 0.82 | 0.64 |

### Table 2: Per-Phenomenon Accuracy

| System | Pro-drop | State Persist. | Evidential | Avg |
|--------|----------|----------------|------------|-----|
| GPT-4 | 88% | 76% | 61% | 75% |
| GPT-3.5 | 82% | 68% | 52% | 67% |
| MESG | **92%** | **84%** | 43% | 73% |
| GPT-4+Morph | **94%** | 82% | **68%** | **81%** |

### Table 3: Confusion Matrix (GPT-4)

|            | Pred: CONS | Pred: INCONS | Pred: AMB |
|------------|------------|--------------|-----------|
| Gold: CONS | 65 | 3 | 2 |
| Gold: INCONS | 8 | 42 | 5 |
| Gold: AMB | 12 | 6 | 7 |

**Key Findings:**
- ✅ CONSISTENT well-detected (precision: 0.77)
- ⚠️ AMBIGUOUS often misclassified as CONSISTENT
- ✅ INCONSISTENT moderate precision (0.81)

---

## 🔍 ERROR ANALYSIS PROTOCOL

### Step 1: Categorize Errors

For each incorrect prediction, annotate:

```python
error_categories = {
    "multi_entity_confusion": "Pro-drop with multiple entities",
    "evidential_misunderstanding": "System doesn't grasp -miş semantics",
    "state_boundary_unclear": "Temporary vs permanent state ambiguous",
    "long_distance_reference": "Pro-drop across >3 sentences",
    "implicit_state_change": "System assumes state persists"
}
```

### Step 2: Qualitative Examples

**Example Error Case:**

```json
{
  "id": "PRODROP_007",
  "text": "Ali ve Ayşe parkta koştu. Sonra gitti.",
  "gold": "AMBIGUOUS",
  "gpt4": "CONSISTENT",
  "error_type": "multi_entity_confusion",
  "analysis": "GPT-4 assumed 'both left' but text is ambiguous (who left?). 
               Morphological person marking (3SG) doesn't disambiguate."
}
```

### Step 3: Failure Mode Summary

| Error Type | GPT-4 | MESG | GPT-4+Morph |
|------------|-------|------|-------------|
| Multi-entity confusion | 12 | 4 | 3 |
| Evidential misunderstanding | 18 | 28 | 12 |
| State boundary unclear | 6 | 8 | 6 |
| Long-distance reference | 3 | 4 | 2 |

---

## 🗓️ EXECUTION TIMELINE

### Week 1-2: Dataset Creation
- [ ] Write 50 pro-drop examples
- [ ] Write 50 state persistence examples
- [ ] Write 50 evidential examples
- [ ] Validate with 2nd annotator (κ > 0.80)

###x] Set up Google Gemini API (FREE!)
- [ ] Run Gemini 1.5 Pro on 150 samples (FREE)
- [ ] Run Gemini 1.5 Flash on 150 samples (FREE
- [ ] Run GPT-3.5 on 150 samples (~$1)
- [ ] Parse and store predictions

### Week 4: MESG Evaluation
- [ ] Run existing MESG pipeline
- [ ] Extract predictions + violations
- [ ] Map violations to labels

### Week 5: Morphology-Aware Prompting
- [ ] Extract morphological features
- [ ] Run Gemini with hints (FREE)
- [ ] Compare with baseline

### Week 6: Analysis + Paper Writing
- [ ] Calculate all metrics
- [ ] Create confusion matrices
- [ ] Error analysis (categorize failures)
- [ ] Write paper sections
- [ ] Create visualizations

**Total Cost:** **$0 (FREE!)** ✅
**Total Time:** 6 weeks

---

## 📊 VISUALIZATION PLAN

### Figure 1: Per-Phenomenon Radar Chart
```
       Pro-drop (92%)
            /\
           /  \
          /    \
   State /      \ Evidential
   (84%) \      / (43%)
          \    /
           \  /
            \/
```

### Figure 2: Confusion Matrix Heatmap
(Show GPT-4 vs MESG side-by-side)

### Figure 3: Error Type Distribution
Bar chart showing which error types dominate

---

## ✅ SUCCESS CRITERIA

**Minimum Viable Paper:**
- ✅ Dataset with 150 annotated examples (κ > 0.75)
- ✅ GPT-4 and MESG results on all 3 phenomena
- ✅ At least 1 clear finding (e.g., "evidentiality is hard")

**Strong Paper:**
- ✅ Inter-annotator agreement κ > 0.85
- ✅ Morphology-aware prompting shows +5% improvement
- ✅ Error analysis identifies specific linguistic patterns
- ✅ Actionable insights for LLM developers

**Top-Tier Paper:**
- ✅ 500+ samples
- ✅ Cross-lingual comparison (Korean/Japanese)
- ✅ Human evaluation study
- ✅ Release dataset + code publicly

---

## 🚀 IMMEDIATE NEXT STEPS

1. **Start dataset creation** (use `turktemp_template.json`)
2. **Set up OpenAI API key** (get $10 credit for testing)
3. **Run MESG on first 10 examples** (validate pipeline works)
4. **Draft annotation guidelines** (so examples are consistent)

**Estimated time to first results:** 2 weeks
