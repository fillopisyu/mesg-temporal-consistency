# Benchmark Veri Seti Format Kılavuzu

## 🎯 Amaç
MESG sisteminin performansını ölçmek için standart veri formatı.

## 📊 JSON Şema

### 1. TEMPORAL EXTRACTION (Zaman İfadesi)
```json
{
  "id": "TEMP_001",
  "category": "temporal_extraction",
  "text": "Ali 10 yıl önce İstanbul'a taşındı.",
  "expected": {
    "temporal_expression": "10 yıl önce",
    "offset_days": -3650,
    "granularity": "year"
  },
  "metadata": {
    "difficulty": "easy",
    "source": "manual"
  }
}
```

**Test Mantığı:**
- Sistem metni parse eder
- Temporal expression bulundu mu?
- Offset doğru hesaplandı mı? (-3650 gün = 10 yıl)
- ✅ BAŞARILI / ❌ BAŞARISIZ

---

### 2. STATE DETECTION (Durum Tespiti)
```json
{
  "id": "STATE_001",
  "category": "state_detection",
  "text": "Ali koştu ve yoruldu.",
  "expected": {
    "entity": "Ali",
    "states": ["yorgun"],
    "state_count": 1
  },
  "metadata": {
    "difficulty": "easy",
    "requires_commonsense": true
  }
}
```

**Test Mantığı:**
- Graf'ta "yorgun" state node var mı?
- "Ali" ile bağlantılı mı?
- ✅/❌

---

### 3. TEMPORAL CONSISTENCY (Tutarlılık)
```json
{
  "id": "CONS_001",
  "category": "temporal_consistency",
  "text": "Ali öldü. Dün koştu.",
  "expected": {
    "is_consistent": false,
    "violation_type": "state_persistence",
    "reason": "Ölü kişi koşamaz (ölüm kalıcı)"
  },
  "metadata": {
    "difficulty": "medium",
    "requires_constraint_solver": true
  }
}
```

**Test Mantığı:**
- ConstraintSolver çelişki buldu mu?
- Doğru violation_type tespit edildi mi?
- ✅/❌

---

### 4. ENTITY TRACKING (PRO-DROP)
```json
{
  "id": "ENT_001",
  "category": "entity_tracking",
  "text": "Ayşe eve geldi. Uyudu. Kalktı.",
  "expected": {
    "sentences": [
      {"sentence": "Ayşe eve geldi.", "subject": "Ayşe", "type": "explicit"},
      {"sentence": "Uyudu.", "subject": "Ayşe", "type": "pro_drop"},
      {"sentence": "Kalktı.", "subject": "Ayşe", "type": "pro_drop"}
    ]
  },
  "metadata": {
    "difficulty": "medium",
    "requires_stanza": true
  }
}
```

**Test Mantığı:**
- Her cümlenin öznesi doğru mu?
- PRO-DROP tip doğru tespit edildi mi?
- ✅/❌

---

## 📈 METRİK HESAPLAMA

### Confusion Matrix
```
                    Sistem Cevabı
                 ┌─────────┬─────────┐
                 │  Doğru  │ Yanlış  │
    ┌────────────┼─────────┼─────────┤
    │   Doğru    │   TP    │   FN    │
Gerçek          │ (True+) │ (False-)│
    │   Yanlış   │   FP    │   TN    │
    └────────────┼─────────┼─────────┘
                 │ (False+)│ (True-) │
```

### Metrikler
```python
Precision = TP / (TP + FP)  # Sistemin doğruluk oranı
Recall    = TP / (TP + FN)  # Sistemin kapsama oranı
F1-Score  = 2 * (P * R) / (P + R)  # Harmonik ortalama
Accuracy  = (TP + TN) / Total  # Genel başarı
```

---

## 🎨 VERİ TOPLAMA SENARYOSU

### ✍️ Manuel Veri Hazırlama
1. **Basit Örnekler** (20 adet)
   - "Ali dün geldi."
   - "Ayşe bugün hastalandı."
   
2. **Orta Zorluk** (30 adet)
   - "Mehmet 10 yıl önce öldü. Geçen hafta koştu." (tutarsız)
   
3. **Zor Örnekler** (20 adet)
   - Çoklu cümle, özne değişimi, kompleks temporal

### 🤖 Yarı-Otomatik Veri Üretimi
```python
# Şablon tabanlı
templates = [
    "{entity} {time_expr} {action}.",
    "{entity} {action1}. {action2}."  # PRO-DROP test
]

# Otomatik doldur
generate_test_case(
    template=templates[0],
    entity="Ali",
    time_expr="dün",
    action="geldi"
)
```

---

## 📁 DOSYA YAPISI

```
tests/benchmark/
├── datasets/
│   ├── temporal_extraction.json      # 50 test
│   ├── state_detection.json          # 50 test
│   ├── temporal_consistency.json     # 100 test
│   └── entity_tracking.json          # 50 test
├── benchmark_runner.py               # Test çalıştırıcı
├── metrics_calculator.py             # Metrik hesaplayıcı
└── latex_table_generator.py          # Tablo üretici
```

---

## 🎯 HEDEF METRİKLER (Akademik Belge)

| Kategori               | Target Accuracy |
|------------------------|-----------------|
| Temporal Extraction    | > 90%           |
| State Detection        | > 85%           |
| Temporal Consistency   | > 80%           |
| Entity Tracking        | > 85%           |

---

## 📝 ÖRNEK KULLANIM

```bash
# Tüm testleri çalıştır
python tests/benchmark/run_benchmark.py

# Sadece temporal testler
python tests/benchmark/run_benchmark.py --category temporal

# Sonuçları LaTeX formatında
python tests/benchmark/run_benchmark.py --output latex
```

---

## 🔗 Referanslar

- Akademik Belge Bölüm 7: Değerlendirme Metodolojisi
- TimeBench-TR: Zamansal tutarlılık benchmark'ı
- DiscoTrack-TR: Entity tracking benchmark'ı
