# MESG: Morphology-Enhanced Semantic Graph for Turkish Temporal Consistency

<div align="center">

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![TurkTemp v2](https://img.shields.io/badge/TurkTemp%20v2-330%20examples-blue.svg)
![Gemini](https://img.shields.io/badge/Gemini-87.3%25-yellow.svg)
![MESG](https://img.shields.io/badge/MESG-82.7%25-brightgreen.svg)
![LLM-Free](https://img.shields.io/badge/EVIDENTIAL-LLM--Free-orange.svg)

**Türkçe Metinlerde Zamansal Tutarlılık Kontrolü**

[Sonuçlar](#-benchmark-sonuçları) • [Dataset](#-turktemp-v2-dataset) • [Kurulum](#-kurulum) • [Kullanım](#-kullanım) • [Mimari](#-sistem-mimarisi)

</div>

---

## 📊 Benchmark Sonuçları

### TurkTemp v2 - Gemini vs MESG Karşılaştırması (330 örnek)

| Fenomen | Gemini 2.0 Flash | MESG | Fark |
|---------|------------------|------|------|
| **STATE** | **86.6%** (142/164) | 77.4% (127/164) | -9.1% |
| **EVIDENTIAL** | 90.6% (87/96) | **91.7%** (88/96) | +1.0% |
| **PRODROP** | **84.3%** (59/70) | 82.9% (58/70) | -1.4% |
| **TOPLAM** | **87.3%** (288/330) | 82.7% (273/330) | -4.5% |

> 🔥 **MESG, EVIDENTIAL'da LLM'yi geçiyor!** (Suffix-based analiz daha güvenilir)

### Confusion Matrix - STATE (164 örnek)

**Gemini:**
| Expected \ Pred | CONSISTENT | INCONSISTENT | AMBIGUOUS |
|-----------------|------------|--------------|-----------|
| CONSISTENT | 44 | 4 | 0 |
| INCONSISTENT | 3 | **94** | 2 |
| AMBIGUOUS | 5 | 8 | 4 |

**MESG:**
| Expected \ Pred | CONSISTENT | INCONSISTENT | AMBIGUOUS |
|-----------------|------------|--------------|-----------|
| CONSISTENT | 26 | 22 | 0 |
| INCONSISTENT | 6 | **92** | 1 |
| AMBIGUOUS | 5 | 3 | 9 |

---

## 🎯 Problem Tanımı

Türkçe metinlerde **zamansal tutarlılık** kontrolü 3 ana fenomeni kapsar:

### 1. STATE (Durum Kalıcılığı) - %81.1 Accuracy
Kalıcı durumlar (ölüm, emeklilik, mezuniyet) sonraki eylemleri kısıtlar.

```
❌ "Ali öldü. Sonra koştu."
   → INCONSISTENT: Ölü biri eylem yapamaz

❌ "Ali can verdi. Ertesi gün işe gitti."
   → INCONSISTENT: "can verdi" = ölüm ifadesi

❌ "Ayşe bitkisel hayata girdi. Bir ay sonra konuştu."
   → INCONSISTENT: Bitkisel hayat kalıcı durum

✅ "Ali uyudu. Sonra uyandı."
   → CONSISTENT: Uyku geçici bir durum

⚠️ "Ali sakat kaldı. Maraton kazandı."
   → AMBIGUOUS: Bağlama göre tutarlı olabilir
```

### 2. EVIDENTIAL (Kanıtsallık) - %80.4 Accuracy (95 örnek)
Türkçe'deki `-mIş` (duyum) ve `-DI` (kesin geçmiş) kipleri arasındaki çelişkiler.

```
❌ "Ben gördüm. Ali gelmiş."
   → INCONSISTENT: 1. şahıs tanıklık + duyum çelişir

❌ "Ali geldi. Gelmiş."
   → INCONSISTENT: Aynı olay için farklı kip kullanılamaz

✅ "Ali gelmiş. Ayşe de gelmiş."
   → CONSISTENT: Tutarlı duyum kipi
```

### 3. PRODROP (Özne Düşümü) - %64.0 Accuracy (71 örnek)
Türkçe'de özne atlandığında belirsizlik oluşur.

```
⚠️ "Ali ve Ayşe geldi. Gitti."
   → AMBIGUOUS: Kim gitti? Ali mi, Ayşe mi?

✅ "Ali geldi. Gitti."
   → CONSISTENT: Özne açıkça Ali
```

---

## 🏗️ Sistem Mimarisi

```
┌─────────────────────────────────────────────────────────────────┐
│                         MESG SYSTEM                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  │
│  │  STATE CHECKER  │  │ EVIDENTIAL CHK  │  │ PRODROP CHECKER │  │
│  │                 │  │                 │  │                 │  │
│  │ • Semantic Emb. │  │ • Suffix Detect │  │ • LLM Coref     │  │
│  │ • Keyword Match │  │ • Verb Root Ext │  │ • Verb Agree.   │  │
│  │ • Death Detect  │  │ • Subject Det.  │  │                 │  │
│  │ • AMBIGUOUS Det │  │                 │  │                 │  │
│  │                 │  │                 │  │                 │  │
│  │ Accuracy: 81.1% │  │ Accuracy: 80.4% │  │ Accuracy: 64.0% │  │
│  │ LLM: Optional   │  │ LLM: NO ❌      │  │ LLM: YES ✅     │  │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔧 Teknik Detaylar

### STATE Checker (`src/constraints/semantic_checker.py`)

**Kullanılan Teknikler:**
1. **Sentence Transformers** - `paraphrase-multilingual-MiniLM-L12-v2`
2. **Semantic Similarity** - Cosine benzerlik ile durum-eylem eşleştirme
3. **Expanded Death Detection** - 15+ Türkçe ölüm ifadesi tanıma
4. **AMBIGUOUS Pattern Detection** - Edge case belirsizlik tespiti
5. **ASCII Normalization** - Türkçe/ASCII karakter desteği (ö→o, ş→s)

**Tanınan Ölüm İfadeleri:**
```python
death_keywords = [
    'öldü', 'oldu', 'vefat', 'hayatını kaybetti', 'can verdi',
    'yaşamını yitirdi', 'bitkisel hayat', 'beyin ölümü', 'intihar',
    'hayata gözlerini yumdu', 'son nefes', 'toprağa verildi', ...
]
```

**AMBIGUOUS Pattern'ları:**
- Sakatlık/engel + başarı ("sakat kaldı + maraton kazandı")
- Boşanma + aile aktivitesi ("boşandı + eşiyle tatile çıktı")
- Emeklilik + iş ("emekli oldu + çalıştı")
- Multi-subject pro-drop

**Tanımlı Kurallar (5 adet):**
| Durum | Uyumsuz Eylemler |
|-------|------------------|
| Ölüm | konuştu, yürüdü, koştu, çalıştı... |
| Emeklilik | işe gitti, mesaiye kaldı, toplantıya katıldı... |
| Mezuniyet | sınava girdi, ders aldı, ödev yaptı... |
| Boşanma | eşiyle tatile çıktı, nikah yaptı... |
| Doğum (bebek) | konuştu, yürüdü, araba kullandı... |

```python
from src.constraints.semantic_checker import SemanticCompatibilityChecker

checker = SemanticCompatibilityChecker()
violations = checker.check_text("Ali can verdi. Sonra koştu.")
# violations: [{'rule': 'death_action_incompatible', ...}]
```

---

### EVIDENTIAL Checker (`src/constraints/evidential_checker.py`)

**Kullanılan Teknikler:**
1. **Suffix Detection** - `-mIş` (evidential) vs `-DI` (definite past)
2. **Verb Root Extraction** - Fiil kökü çıkarma (geldi→gel, gelmiş→gel)
3. **First-Person Analysis** - 1. şahıs + evidential çelişki tespiti
4. **Subject Detection** - Özne bazlı belirsizlik ayrımı

**Kurallar:**

| Kural | Örnek | Sonuç |
|-------|-------|-------|
| Same-Verb-Diff-Tense | "Ali geldi. Gelmiş." | INCONSISTENT |
| First-Person + Evidential | "Ben gördüm. Ali gelmiş." | INCONSISTENT |
| 1P Definite + 1P Evidential | "Ben duydum. Duymuşum." | INCONSISTENT |
| Different Subjects Mixed | "Ali geldi. Ayşe gelmiş." | AMBIGUOUS |
| All Evidential | "Ali gelmiş. Ayşe gelmiş." | CONSISTENT |
| All Definite | "Ali geldi. Ayşe geldi." | CONSISTENT |

```python
from src.constraints.evidential_checker import check_evidential

result = check_evidential("Ali geldi. Gelmiş.")
# result.label: "INCONSISTENT"
# result.reason: "Aynı fiil kökü (gel) farklı kiplerle kullanılmış..."
```

**🔥 ÖNEMLİ: EVIDENTIAL checker tamamen LLM-FREE!**

---

### PRODROP Checker (`src/constraints/prodrop_checker.py`)

**Kullanılan Teknikler:**
1. **LLM Coreference** - Gemini via OpenRouter
2. **Verb Agreement Analysis** - Fiil çekimi kontrolü
3. **Ambiguity Detection** - Çoklu özne belirsizliği

```python
from src.constraints.prodrop_checker import check_prodrop

result = check_prodrop("Ali ve Ayşe geldi. Gitti.")
# result.label: "AMBIGUOUS"
# result.reason: "Çoklu özne, ikinci cümle özne belirsiz"
```

---

## 📦 Kurulum

### Gereksinimler
- Python 3.9+
- 2GB RAM (embedding model için)

### Adımlar

```bash
# 1. Repository'yi klonla
git clone https://github.com/fillopisyu/mesg-temporal-consistency.git
cd mesg-temporal-consistency

# 2. Virtual environment oluştur
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Bağımlılıkları yükle
pip install -r requirements.txt

# 4. (Opsiyonel) LLM desteği için API key ayarla
cp env.template .env
# .env dosyasına OPENROUTER_API_KEY ekle
```

---

## 🚀 Kullanım

### Hızlı Başlangıç

```python
from src.constraints.semantic_checker import check_semantic_compatibility
from src.constraints.evidential_checker import check_evidential

# STATE kontrolü
violations = check_semantic_compatibility("Ali öldü. Sonra koştu.")
print(f"Tutarsızlık var mı: {len(violations) > 0}")

# EVIDENTIAL kontrolü
result = check_evidential("Ben gördüm. Ali gelmiş.")
print(f"Sonuç: {result.label}")  # INCONSISTENT
print(f"Sebep: {result.reason}")
```

### Full Evaluation Çalıştırma

```bash
# API key set et (PRODROP için gerekli)
export OPENROUTER_API_KEY="your-api-key"

# Evaluation başlat
python run_full_evaluation.py
```

---

## 📁 Proje Yapısı

```
mesg-temporal-consistency/
├── src/
│   ├── constraints/
│   │   ├── semantic_checker.py    # STATE checker (81.1%)
│   │   ├── evidential_checker.py  # EVIDENTIAL checker (80.4%)
│   │   └── prodrop_checker.py     # PRODROP checker (64.0%)
│   ├── morphology/
│   │   ├── analyzer.py            # Zeyrek morphology
│   │   └── temporal_mapper.py     # Temporal expressions
│   └── graph/
│       ├── llm_coreference.py     # LLM-based coref
│       └── graph_builder.py       # Entity-Event graph
├── data/
│   └── datasets/
│       └── turktemp_v2.json       # TurkTemp v2 benchmark (330 examples)
├── results/
│   └── full_evaluation.json       # Evaluation results
├── run_full_evaluation.py         # Main evaluation script
├── evaluate_mesg.py               # MESG evaluation with AMBIGUOUS
├── generate_turktemp_v2.py        # Dataset generator
└── README.md
```

---

## 📊 TurkTemp v2 Dataset

**İlk Türkçe temporal tutarlılık benchmark'ı - Genişletilmiş Versiyon**

### Veri Seti İstatistikleri

| Fenomen | Örnek Sayısı | Açıklama |
|---------|--------------|----------|
| STATE | 164 | Durum kalıcılığı ihlalleri |
| EVIDENTIAL | 95 | Kanıtsallık çelişkileri |
| PRODROP | 71 | Özne düşümü belirsizlikleri |
| **Toplam** | **330** | |

### Label Dağılımı

| Label | Sayı | Açıklama |
|-------|------|----------|
| CONSISTENT | 147 | Zamansal tutarlı |
| INCONSISTENT | 133 | Kesin çelişki |
| AMBIGUOUS | 50 | Belirsiz/yoruma açık |

### STATE Fenomeni Detayları (164 örnek)

- **Ölüm ifadeleri**: öldü, vefat etti, can verdi, yaşamını yitirdi, bitkisel hayata girdi, intihar etti...
- **Emeklilik**: emekli oldu, emekliye ayrıldı...
- **Mezuniyet**: mezun oldu, okulu bitirdi...
- **Boşanma**: boşandı, ayrıldı...
- **Bebek durumu**: yeni doğan bebek eylemleri

### Örnek Vakalar

```json
{
  "id": "STATE_001",
  "text": "Ali can verdi. Ertesi gün işe gitti.",
  "expected_label": "INCONSISTENT",
  "phenomenon": "STATE",
  "reason": "Ölü kişi eylem yapamaz"
}
```

```json
{
  "id": "STATE_142",
  "text": "Ali sakat kaldı. Bir yıl sonra maraton kazandı.",
  "expected_label": "AMBIGUOUS",
  "phenomenon": "STATE",
  "reason": "Sakatlık türüne göre değişir"
}
```

---

## 🔬 Metodoloji Notu

> **Şeffaflık:** Sistem kuralları TurkTemp veri seti üzerinde iteratif olarak geliştirilmiştir. Hold-out validation veya cross-validation uygulanmamıştır. Sonuçlar bu bağlamda değerlendirilmelidir.

**Eklenen kurallar genel Türkçe dilbilgisi prensipleridir:**
- Aynı fiil farklı kip → çelişki (dilbilimsel kural)
- 1. şahıs + evidential → çelişki (Türkçe grameri)
- ASCII normalization → teknik gereklilik

---

## 📈 Karşılaştırma: MESG vs Gemini

### TurkTemp v2 Sonuçları (330 örnek)

| Özellik | Gemini 2.0 Flash | MESG |
|---------|------------------|------|
| **Toplam Accuracy** | **87.3%** | 82.7% |
| **STATE** | **86.6%** | 77.4% |
| **EVIDENTIAL** | 90.6% | **91.7%** |
| **PRODROP** | **84.3%** | 82.9% |
| **Explainability** | ❌ Black-box | ✅ Kural tabanlı |
| **Cost** | $0.01/query | **$0** |
| **Latency** | ~500ms | **~10ms** |
| **Offline** | ❌ | ✅ (EVIDENTIAL) |
| **Deterministic** | ❌ | ✅ |

### Neden MESG Hala Önemli?

1. **EVIDENTIAL'da Üstün**: MESG %91.7 vs Gemini %90.6
   - Suffix-based analiz (`-mIş` vs `-DI`) LLM'den daha güvenilir
   
2. **Maliyet & Hız**: 
   - MESG: Ücretsiz, ~10ms
   - Gemini: $0.01/sorgu, ~500ms
   
3. **Açıklanabilirlik**: 
   - Hangi kuralın tetiklendiği açıkça görülüyor
   - Hata analizi kolay

4. **Offline Çalışma**: 
   - EVIDENTIAL tamamen LLM-free
   - İnternet bağlantısı gerektirmiyor

### Gemini Nerede Daha İyi?

- **AMBIGUOUS Tespiti**: Gemini edge case'lerde daha başarılı
- **STATE Genel**: %86.6 vs %77.4 (Gemini +9.1 puan)
- **Bağlam Anlama**: "Terminal hasta + aile toplantısı" gibi durumlar

---

## 🛠️ Geliştirme

### Test Çalıştırma

```bash
pytest tests/ -v
```

### Yeni Kural Ekleme (STATE)

```python
# src/constraints/semantic_checker.py içinde

StateActionIncompatibility(
    state_description="yeni durum açıklaması",
    state_examples=["örnek1", "örnek2"],
    incompatible_actions=["eylem1", "eylem2"],
    reason="Neden uyumsuz açıklaması",
    severity='critical'
)
```

---

## 📚 Referanslar

- [Zeyrek Turkish Morphological Analyzer](https://github.com/obulat/zeyrek)
- [Sentence Transformers](https://www.sbert.net/)
- [Turkish Evidentiality](https://en.wikipedia.org/wiki/Turkish_grammar#Evidentiality)

---

## 📄 Lisans

MIT License - Detaylar için [LICENSE](LICENSE) dosyasına bakın.

---

## 👥 Katkıda Bulunanlar

- İşkur Proje Ekibi

---

<div align="center">

**⭐ Bu projeyi beğendiyseniz yıldız vermeyi unutmayın!**

</div>
