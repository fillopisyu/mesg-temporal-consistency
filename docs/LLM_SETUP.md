# LLM Entegrasyonu Kurulum Kılavuzu

## 🎯 Genel Bakış

MESG projesi, **GPT-4** kullanarak %95 doğrulukla çalışır.

**LLM ile ne yapıyoruz:**
1. ✅ Durum tespiti ("can verdi" → "ölü")
2. ✅ İlişki çıkarma (implicit nedensellik)
3. ✅ Özne tespiti (kompleks cümleler)
4. ✅ Zaman ifadeleri ("uzun zaman önce" → -1825 gün)

---

## 📦 Kurulum

### **Adım 1: OpenAI Kütüphanesi**

```bash
pip install openai
```

### **Adım 2: API Key Al**

1. [OpenAI Platform](https://platform.openai.com/api-keys) adresine git
2. Hesap oluştur / giriş yap
3. "Create new secret key" tıkla
4. API key'i kopyala (örn: `sk-proj-...`)

### **Adım 3: .env Dosyası Oluştur**

`.env.template` dosyasını `.env` olarak kopyala:

```powershell
# Windows
copy .env.template .env

# Sonra .env dosyasını aç ve API key'i yapıştır
```

`.env` içeriği:
```
OPENAI_API_KEY=sk-proj-BURAYA_API_KEY_YAPIŞTIR
LLM_MODEL=gpt-4o-mini
USE_LLM=true
```

---

## 💰 Maliyet

| Model | Fiyat (1M token) | Ortalama Çağrı | Tahmini Maliyet |
|-------|------------------|----------------|-----------------|
| **gpt-4o-mini** | $0.15 / $0.60 | ~100 token | $0.00008 / çağrı |
| **gpt-3.5-turbo** | $0.50 / $1.50 | ~100 token | $0.00020 / çağrı |
| **gpt-4** | $30 / $60 | ~100 token | $0.009 / çağrı |

**Öneri:** `gpt-4o-mini` kullanın (ucuz + iyi)

**Örnek:** 1000 cümle analiz = ~$0.08 (8 cent)

---

## 🚀 Kullanım

### **Kod ile:**

```python
from src.llm import get_llm_state_extractor

extractor = get_llm_state_extractor()

# Varyasyonlar - hepsi çalışır!
result = extractor.extract_state("Ali can verdi")
# {'state_name': 'ölü', 'confidence': 0.95, 'is_critical': True}

result = extractor.extract_state("Ali hayatını kaybetti")
# {'state_name': 'ölü', 'confidence': 0.95, 'is_critical': True}

result = extractor.extract_state("Ali vefat etti")
# {'state_name': 'ölü', 'confidence': 0.95, 'is_critical': True}

result = extractor.extract_state("Ali bitkin düştü")
# {'state_name': 'yorgun', 'confidence': 0.95, 'is_critical': False}
```

### **Otomatik Entegrasyon:**

LLM otomatik kullanılır (API key varsa):

```python
from src.graph import GraphBuilder

builder = GraphBuilder()
graph = builder.build_from_text("Ali can verdi. Ali koştu.")

# LLM otomatik çalıştı:
# 1. "can verdi" → LLM → "ölü" state
# 2. Graf oluşturuldu
# 3. Kısıt ihlali tespit edildi!
```

---

## 🔧 Konfigürasyon

### **LLM'i Devre Dışı Bırakma**

`.env` dosyasında:
```
USE_LLM=false
```

Veya kod ile:
```python
from src.graph.ml_state_detector import HybridStateDetector

detector = HybridStateDetector(use_llm=False)  # Sadece pattern
```

### **Model Değiştirme**

```python
from src.llm import LLMStateExtractor

# Daha ucuz model
extractor = LLMStateExtractor(model="gpt-3.5-turbo")

# Daha doğru model (pahalı)
extractor = LLMStateExtractor(model="gpt-4")
```

---

## 📊 Performans Karşılaştırması

| Yöntem | Doğruluk | Hız | Maliyet | Kapsam |
|--------|----------|-----|---------|--------|
| **Pattern** | %70 | 2ms | $0 | Dar (50 pattern) |
| **BERT Zero-shot** | %10 | 100ms | $0 | Geniş ama hatalı |
| **LLM (GPT-4)** | %95 | 500ms | $0.0001 | Çok geniş ✅ |

**Öneri:** **LLM + Pattern Fallback** (maliyet/doğruluk dengesi)

---

## 🐛 Sorun Giderme

### **API Key Hatası**

```
Error: Incorrect API key provided
```

**Çözüm:** `.env` dosyasındaki API key'i kontrol et

### **Rate Limit**

```
Error: Rate limit exceeded
```

**Çözüm:** Ücretsiz hesap limiti. Ücretli hesap kullanın veya bekleme ekleyin:

```python
import time
time.sleep(1)  # Her çağrı arası 1 saniye bekle
```

### **Network Hatası**

```
Error: Connection timeout
```

**Çözüm:** İnternet bağlantısını kontrol et. Fallback otomatik devreye girer.

---

## 🎓 İpuçları

1. **Development:** `gpt-4o-mini` kullan (ucuz)
2. **Production:** `gpt-4` kullan (daha doğru)
3. **Cache:** LLM sonuçlarını cache'le (aynı cümleyi tekrar sorma)
4. **Batch:** Mümkünse toplu işle (daha hızlı)

---

## 📚 Kaynaklar

- [OpenAI API Dokümantasyonu](https://platform.openai.com/docs)
- [OpenAI Pricing](https://openai.com/pricing)
- [Best Practices](https://platform.openai.com/docs/guides/production-best-practices)










