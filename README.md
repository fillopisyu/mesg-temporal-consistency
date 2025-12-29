# MESG: Morfoloji Destekli Olay-Durum Grafiği

<div align="center">

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Status](https://img.shields.io/badge/Status-Active-success.svg)

**Türkçe Metinlerde Zamansal Tutarlılık Kontrolü**

[Özellikler](#-özellikler) • [Kurulum](#-kurulum) • [Kullanım](#-kullanım) • [Mimari](#-mimari) • [Demo](#-demo)

</div>

---

## 🎯 Proje Hedefi

Türkçe metinlerde **zamansal çelişkileri** otomatik tespit eden bir sistem. Örneğin:

```
❌ "Ali dün öldü. Ali bugün koştu."
   → ⚠️ Çelişki: "Ali ölü iken koştu yapamaz"
```

**LLM kullanmadan**, sadece:
- 🧠 Sentence Embeddings (semantic similarity)
- 📚 Commonsense Knowledge Base
- 🔤 Morfolojik Analiz (Zeyrek)

## ✨ Özellikler

| Özellik | Açıklama | Teknoloji |
|---------|----------|-----------|
| 🔤 **Morfolojik Analiz** | Türkçe kelime kök/ek ayrıştırma | Zeyrek FST |
| ⏰ **Temporal Mapping** | Zaman ifadelerini sayısallaştırma | Pattern + Regex |
| 🎭 **Durum Tespiti** | 57+ ölüm ifadesi, 20+ durum | Sentence Transformers |
| 🔗 **İlişki Çıkarımı** | Eylem-sonuç ilişkileri | Commonsense KB |
| 📊 **Graf Yapısı** | Varlık-Olay-Durum grafiği | NetworkX |
| ⚖️ **Kısıt Kontrolü** | 8 mantıksal kural | Python |

## 🚀 Kurulum

### Gereksinimler
- Python 3.9+
- 2GB RAM (embedding model için)

### Adımlar

```bash
# Repoyu klonla
git clone https://github.com/YOUR_USERNAME/mesg-temporal-consistency.git
cd mesg-temporal-consistency

# Virtual environment oluştur
python -m venv venv

# Aktif et
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Bağımlılıkları yükle
pip install -r requirements.txt
```

### Opsiyonel: LLM Desteği

```bash
# .env dosyası oluştur
copy .env.template .env

# .env dosyasına API key ekle (opsiyonel)
# GEMINI_API_KEY=your_key_here
```

## 📖 Kullanım

### Basit Örnek

```python
from src.graph import GraphBuilder
from src.constraints import ConstraintSolver

# Graf oluştur
builder = GraphBuilder()
graph = builder.build_from_text("Ali dün öldü. Ali bugün koştu.")

# Çelişkileri kontrol et
solver = ConstraintSolver()
violations = solver.check_graph(graph)

for v in violations:
    print(f"⚠️ {v.message}")
# Output: ⚠️ Ali ölü (t=-1) iken koştu yapamaz (t=0)
```

### Demo Script

```bash
# Temel morfoloji demo
python examples/demo_morphology.py

# Graf oluşturma demo
python examples/demo_graph.py

# Tam sistem testi
python examples/demo_full_system.py

# Semantic detection demo
python examples/demo_semantic_detection.py
```

## 🏗️ Mimari

```
┌─────────────────────────────────────────────────────────────┐
│                      GİRİŞ METNİ                            │
│              "Ali dün öldü. Ali bugün koştu."               │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              MODÜL 1: MORFOLOJİK ANALİZ                     │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐      │
│  │   Zeyrek    │→ │  Temporal   │→ │    Contextual   │      │
│  │     FST     │  │   Mapper    │  │     Mapper      │      │
│  └─────────────┘  └─────────────┘  └─────────────────┘      │
│  "öldü" → öl+dü → PAST → t=-1                               │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              MODÜL 2: GRAF OLUŞTURMA                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐      │
│  │   Subject   │→ │   State     │→ │    Relation     │      │
│  │  Extractor  │  │  Detector   │  │    Detector     │      │
│  └─────────────┘  └─────────────┘  └─────────────────┘      │
│                                                             │
│  Ali ──performs──> öldü ──causes──> ölü (critical)          │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              MODÜL 3: KISIT KONTROLÜ                        │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  8 Mantıksal Kural (First-Order Logic)              │    │
│  │  • no_action_after_death (CRITICAL)                 │    │
│  │  • no_simultaneous_locations (HIGH)                 │    │
│  │  • temporal_ordering (MEDIUM)                       │    │
│  └─────────────────────────────────────────────────────┘    │
│  ⚠️ VIOLATION: Ali ölü iken koştu yapamaz                   │
└─────────────────────────────────────────────────────────────┘
```

## 🧠 Durum Tespiti (State Detection)

LLM kullanmadan **4 katmanlı** tespit:

```
1️⃣ MORPHOLOGICAL    → Fiil kökü analizi (öl → ölü)
2️⃣ EXACT MATCH      → Tam ifade eşleşme ("can verdi" → ölü)
3️⃣ SEMANTIC         → Embedding benzerliği (cosine similarity)
4️⃣ COMMONSENSE KB   → Bilgi tabanı (koş → yorgun)
```

### Desteklenen İfadeler (Örnek: Ölüm)

```python
# 57 farklı ölüm ifadesi tanımlı:
"öldü", "can verdi", "vefat etti", "hayatını kaybetti",
"gözlerini hayata yumdu", "şehit düştü", "Hakk'ın rahmetine kavuştu",
"kalbi durdu", "son nefesini verdi", "ebediyete intikal etti", ...
```

## 📊 Proje Yapısı

```
mesg-temporal-consistency/
├── src/
│   ├── morphology/           # Morfolojik analiz
│   │   ├── analyzer.py       # Ana koordinatör
│   │   ├── zeyrek_backend.py # Zeyrek FST
│   │   ├── temporal_mapper.py # Zaman eşleme
│   │   └── contextual_mapper.py # Bağlamsal zaman
│   ├── graph/                # Graf modülü
│   │   ├── graph_builder.py  # Graf oluşturucu
│   │   ├── models.py         # Node/Edge modelleri
│   │   ├── semantic_state_detector.py # Durum tespiti ⭐
│   │   └── extractors.py     # Özne/ilişki çıkarımı
│   ├── constraints/          # Kısıt kontrolü
│   │   ├── rules.py          # 8 mantıksal kural
│   │   └── constraint_solver.py # Kural motoru
│   └── utils/                # Yardımcılar
├── examples/                 # Demo scriptleri
├── tests/                    # Unit testler
├── docs/                     # Dokümantasyon
└── requirements.txt
```

## 📈 Performans

| Metrik | Değer |
|--------|-------|
| Durum tespiti doğruluğu | **%93+** |
| Ortalama işlem süresi | **~100ms** |
| Bellek kullanımı | **~500MB** |
| Desteklenen durum sayısı | **20+** |
| Ölüm ifadesi varyasyonu | **57** |

## 🔧 Konfigürasyon

`.env` dosyası (opsiyonel):

```env
# LLM Ayarları (opsiyonel)
USE_LLM=false
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_key_here

# Log seviyesi
LOG_LEVEL=INFO
```

## 🧪 Test

```bash
# Tüm testleri çalıştır
pytest tests/

# Belirli modül testi
pytest tests/unit/test_morphology.py

# Debug modu
python examples/debug_system.py
```

## 📚 Desteklenen Durumlar

| Kategori | Durumlar |
|----------|----------|
| **Yaşam** | ölü, canlı, doğmuş |
| **Fiziksel** | yorgun, dinlenmiş, aç, tok, susuz |
| **Duygusal** | mutlu, üzgün, kızgın, korkmuş |
| **Bilinç** | uyanık, uykuda, baygın |
| **Konum** | evde, dışarıda, okulda, işte |
| **Sağlık** | hasta, sağlıklı, yaralı |

## 🤝 Katkıda Bulunma

1. Fork edin
2. Feature branch oluşturun (`git checkout -b feature/amazing-feature`)
3. Commit edin (`git commit -m 'Add amazing feature'`)
4. Push edin (`git push origin feature/amazing-feature`)
5. Pull Request açın

## 📝 Lisans

MIT License - Detaylar için [LICENSE](LICENSE) dosyasına bakın.

## 📬 İletişim

Sorularınız için issue açabilirsiniz.

---

<div align="center">

**⭐ Projeyi beğendiyseniz yıldız vermeyi unutmayın! ⭐**

</div>
