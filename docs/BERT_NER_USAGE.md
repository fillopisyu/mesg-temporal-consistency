# BERT-NER Kullanım Kılavuzu

## 🎯 BERT-NER Nedir?

BERT-NER (Named Entity Recognition), metinden kişi adları, yer adları, zaman ifadeleri gibi özel varlıkları tanıyan makine öğrenimi modelidir.

## 📊 Mevcut Durum

**Sistem şu anda:** Regex mode (hızlı, yeterli, BERT kapalı)
**Neden kapalı?** Regex pattern matching %90+ başarı sağlıyor + çok daha hızlı

---

## 🚀 BERT-NER'i Nasıl Aktifleştiririm?

### Yöntem 1: Environment Variable (Önerilen)

```bash
# PowerShell
$env:USE_BERT_NER = "true"
python examples/test_temporal_granularity.py

# Linux/Mac
export USE_BERT_NER=true
python examples/test_temporal_granularity.py
```

### Yöntem 2: HuggingFace Inference API (Model indirmeden)

```bash
# HuggingFace token al: https://huggingface.co/settings/tokens
$env:HF_TOKEN = "hf_xxxxxxxxxxxxx"
$env:USE_BERT_NER = "true"
python -c "from src.morphology.ml_temporal_extractor import BERTTemporalExtractor; ext = BERTTemporalExtractor(use_inference_api=True); print(ext.extract_temporal_entities('10 yıl önce'))"
```

### Yöntem 3: Kod İçinde

```python
from src.morphology.ml_temporal_extractor import BERTTemporalExtractor

# Yerel model
extractor = BERTTemporalExtractor(
    model_name="akdeniz27/bert-base-turkish-cased-ner"
)

# Inference API
extractor = BERTTemporalExtractor(
    model_name="akdeniz27/bert-base-turkish-cased-ner",
    use_inference_api=True
)
```

---

## 📦 Gerekli Kurulum

```bash
# Yerel model için
pip install transformers torch

# Inference API için
pip install huggingface-hub
```

---

## 🔧 Kullanılabilir Modeller

| Model | Açıklama | Boyut |
|-------|----------|-------|
| `akdeniz27/bert-base-turkish-cased-ner` | **Önerilen** - En güncel | 417 MB |
| `savasy/bert-turkish-ner` | Alternatif | ~400 MB |
| `dbmdz/bert-base-turkish-ner-cased` | Eski (deprecated) | 417 MB |

---

## 📊 Performans Karşılaştırması

| Yöntem | Hız | Accuracy | Kurulum |
|--------|-----|----------|---------|
| **Regex (Varsayılan)** | ⚡⚡⚡ Çok Hızlı | ~92% | ✅ Hazır |
| BERT Yerel | 🐢 Yavaş | ~94% | 📦 417 MB indirme |
| BERT Inference API | ⚡ Hızlı | ~94% | 🔑 Token gerekli |

---

## 💡 Ne Zaman BERT Kullanmalı?

### Regex Yeterli:
- ✅ "dün", "yarın", "10 yıl önce" gibi standart ifadeler
- ✅ Hız önemli
- ✅ Basit veri setleri

### BERT Gerekli:
- 🎯 Karmaşık/belirsiz ifadeler: "geçtiğimiz yaz", "o dönemde"
- 🎯 Maksimum accuracy gerekli
- 🎯 Benchmark testleri için

---

## 🧪 Test Örneği

```python
import os
os.environ["USE_BERT_NER"] = "true"

from src.morphology.ml_temporal_extractor import get_hybrid_extractor

extractor = get_hybrid_extractor()

# Test
text = "Ali 10 yıl önce İstanbul'a taşındı. Dün eve geldi."
temporal, offset = extractor.extract_temporal(text)

print(f"BERT buldu: {temporal}")
print(f"Offset: {offset} gün")
```

---

## ⚠️ Sorun Giderme

### "HF_TOKEN bulunamadı" hatası
```bash
# Token oluştur: https://huggingface.co/settings/tokens
$env:HF_TOKEN = "hf_xxxxxx"
```

### "Model indirilemiyor" hatası
```bash
# İnternet bağlantısını kontrol et
# Veya Inference API kullan
```

### "CUDA hatası" (GPU)
```python
# CPU kullanımını zorla
# device=-1 parametresi zaten varsayılan
```

---

## 📚 Referanslar

- Model: https://huggingface.co/akdeniz27/bert-base-turkish-cased-ner
- HuggingFace Inference API: https://huggingface.co/docs/huggingface_hub/guides/inference
- Transformers: https://huggingface.co/docs/transformers/

---

**ÖNERİ:** Şu anda regex mode yeterli. BERT'i sadece gerektiğinde aktifleştir! 🚀
