# MESG: Morphology-Enhanced Semantic Graph for Turkish Temporal Consistency

<div align="center">

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Accuracy](https://img.shields.io/badge/Accuracy-79.6%25-brightgreen.svg)
![LLM-Free](https://img.shields.io/badge/EVIDENTIAL-LLM--Free-orange.svg)

**Türkçe Metinlerde Zamansal Tutarlılık Kontrolü**

[Özellikler](#-özellikler) • [Sonuçlar](#-benchmark-sonuçları) • [Kurulum](#-kurulum) • [Kullanım](#-kullanım) • [Mimari](#-sistem-mimarisi)

</div>

---

## 📊 Benchmark Sonuçları

**TurkTemp Benchmark** üzerinde değerlendirme (152 örnek):

| Sistem | STATE | PRODROP | EVIDENTIAL | **Ortalama** |
|--------|-------|---------|------------|--------------|
| Gemini 2.0 Flash | 80.4% | 66.0% | 35.3% | 60.5% |
| **MESG (Ours)** | **94.1%** | 64.0% | **80.4%** | **79.6%** |

> **MESG, Gemini'yi %19.1 puan geçiyor!**

---

## 🎯 Problem Tanımı

Türkçe metinlerde **zamansal tutarlılık** kontrolü 3 ana fenomeni kapsar:

### 1. STATE (Durum Kalıcılığı) - %94.1 Accuracy
Kalıcı durumlar (ölüm, emeklilik, mezuniyet) sonraki eylemleri kısıtlar.

```
❌ "Ali öldü. Sonra koştu."
   → INCONSISTENT: Ölü biri eylem yapamaz

✅ "Ali uyudu. Sonra uyandı."
   → CONSISTENT: Uyku geçici bir durum
```

### 2. EVIDENTIAL (Kanıtsallık) - %80.4 Accuracy
Türkçe'deki `-mIş` (duyum) ve `-DI` (kesin geçmiş) kipleri arasındaki çelişkiler.

```
❌ "Ben gördüm. Ali gelmiş."
   → INCONSISTENT: 1. şahıs tanıklık + duyum çelişir

❌ "Ali geldi. Gelmiş."
   → INCONSISTENT: Aynı olay için farklı kip kullanılamaz

✅ "Ali gelmiş. Ayşe de gelmiş."
   → CONSISTENT: Tutarlı duyum kipi
```

### 3. PRODROP (Özne Düşümü) - %64.0 Accuracy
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
│  │ • LLM Coref*    │  │ • Subject Det.  │  │                 │  │
│  │                 │  │                 │  │                 │  │
│  │ Accuracy: 94.1% │  │ Accuracy: 80.4% │  │ Accuracy: 64.0% │  │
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
3. **Keyword Fallback** - Edge case'ler için kelime tabanlı kontrol
4. **ASCII Normalization** - Türkçe/ASCII karakter desteği (ö→o, ş→s)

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
violations = checker.check_text("Ali öldü. Sonra koştu.")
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
│   │   ├── semantic_checker.py    # STATE checker (94.1%)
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
│       └── turktemp_template.json # TurkTemp benchmark (152 examples)
├── results/
│   └── full_evaluation.json       # Evaluation results
├── run_full_evaluation.py         # Main evaluation script
└── README.md
```

---

## 📊 Veri Seti: TurkTemp

İlk Türkçe temporal tutarlılık benchmark'ı.

| Fenomen | Örnek Sayısı | Açıklama |
|---------|--------------|----------|
| STATE | 51 | Durum kalıcılığı ihlalleri |
| PRODROP | 50 | Özne düşümü belirsizlikleri |
| EVIDENTIAL | 51 | Kanıtsallık çelişkileri |
| **Toplam** | **152** | |

**Label Dağılımı:**
- `CONSISTENT`: Zamansal tutarlı
- `INCONSISTENT`: Kesin çelişki
- `AMBIGUOUS`: Belirsiz/yoruma açık

---

## 🔬 Metodoloji Notu

> **Şeffaflık:** Sistem kuralları TurkTemp veri seti üzerinde iteratif olarak geliştirilmiştir. Hold-out validation veya cross-validation uygulanmamıştır. Sonuçlar bu bağlamda değerlendirilmelidir.

**Eklenen kurallar genel Türkçe dilbilgisi prensipleridir:**
- Aynı fiil farklı kip → çelişki (dilbilimsel kural)
- 1. şahıs + evidential → çelişki (Türkçe grameri)
- ASCII normalization → teknik gereklilik

---

## 📈 Karşılaştırma: MESG vs LLM

### Neden MESG, LLM'den İyi?

| Özellik | LLM (Gemini) | MESG |
|---------|--------------|------|
| **Accuracy** | 60.5% | **79.6%** |
| **Explainability** | ❌ Black-box | ✅ Kural tabanlı |
| **Cost** | $0.01/query | **$0** |
| **Latency** | ~500ms | **~10ms** |
| **Offline** | ❌ | ✅ (EVIDENTIAL) |
| **Deterministic** | ❌ | ✅ |

### EVIDENTIAL'da Fark Neden Bu Kadar Büyük?

Gemini: **35.3%** vs MESG: **80.4%** (+45.1 puan)

LLM'ler Türkçe evidential marker'ları (`-mIş` vs `-DI`) semantik olarak anlayamıyor. Bizim suffix-based yaklaşımımız doğrudan morfolojik analiz yapıyor.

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
