# TurkTemp Dataset Yazma Rehberi

## 🎯 HEDEF
150 Türkçe temporal consistency örneği yaz (50 pro-drop, 50 state, 50 evidential)

---

## ✅ PRO-DROP ÖRNEKLERI (50 adet)

### Kategoriler (hedef dağılım):

**CONSISTENT (35 adet) - Basit, açık örnekler**
```json
{
  "id": "PRODROP_XXX",
  "text": "Ali eve geldi. Kapıyı açtı.",
  "phenomenon": "prodrop_resolution",
  "label": "CONSISTENT",
  "explanation": "Özne 'Ali' ikinci cümlede pro-drop ile devam ediyor. Fiil şahıs eki (3.tekil) eşleşiyor."
}
```

**Pattern'ler:**
- Tek özne, 2-3 cümle chain
- İyelik ekleri ile bağlantı ("kitabını okudu")
- Yer bildirici ile netlik ("evde kaldı → temizlik yaptı")
- Neden-sonuç ("koştu → yoruldu")

**INCONSISTENT (10 adet) - Özne kayması**
```json
{
  "id": "PRODROP_XXX",
  "text": "Ali başladı. Sonra bitti.",
  "phenomenon": "prodrop_resolution",
  "label": "INCONSISTENT",
  "explanation": "İkinci cümlede özne belirsiz ama eylem ('bitti') Ali'nin başladığı işle ilgisiz. Özne kayması var."
}
```

**Pattern'ler:**
- İlk cümle Ali, ikinci cümle başka biri ama belirtilmemiş
- Semantic mismatch (Ali yemek yedi → Gitti ≠ yemek gitti)
- Person mismatch subtle cases

**AMBIGUOUS (5 adet) - Çoklu özne, belirsizlik**
```json
{
  "id": "PRODROP_XXX",
  "text": "Ali ve Ayşe geldi. Gitti.",
  "phenomenon": "prodrop_resolution",
  "label": "AMBIGUOUS",
  "explanation": "Çoklu özne. İkinci cümlede kim gittiği belirsiz (Ali mi, Ayşe mi, ikisi mi?)."
}
```

**Pattern'ler:**
- "X ve Y ... Ø fiil" (kim yaptı?)
- İki özne, sonra tekil fiil
- Recency bias (en yakın özne?) vs semantic (mantıklı olan?)

---

## ✅ STATE PERSISTENCE ÖRNEKLERI (50 adet)

### Kategoriler:

**CONSISTENT (20 adet) - Geçici durumlar**
```json
{
  "id": "STATE_XXX",
  "text": "Ali uyudu. Sonra kahvaltı yaptı.",
  "phenomenon": "state_persistence",
  "label": "CONSISTENT",
  "explanation": "Uyku geçici bir durum. Bittiğinde yeni eylemler yapılabilir."
}
```

**Geçici durumlar:**
- uyu, dinlen, otur
- öfkelen, üzül, sevin
- ac, susamış ol, yorgun ol
- hasta ol (geçici hastalık)
- dışarıda ol, evde ol

**INCONSISTENT (25 adet) - Kalıcı durumlar**
```json
{
  "id": "STATE_XXX",
  "text": "Ali öldü. Sonra koştu.",
  "phenomenon": "state_persistence",
  "label": "INCONSISTENT",
  "explanation": "Ölüm kalıcı bir durum. Sonrasında eylem yapılamaz."
}
```

**Kalıcı durumlar:**
- öl → herhangi bir eylem ❌
- doğ → doğmadan önceki eylemler ❌
- emekli ol → (permanent kariyerden) → işe git ❌ (aynı işe)
- boşan → evli insan eylemleri ❌
- mezun ol → okula git ❌ (aynı okula)

**AMBIGUOUS (5 adet) - Bağlama bağlı**
```json
{
  "id": "STATE_XXX",
  "text": "Ali hastalandı. Sonra koştu.",
  "phenomenon": "state_persistence",
  "label": "AMBIGUOUS",
  "explanation": "Hastalık geçici olabilir (grip → iyileşti → koştu) veya ciddi olabilir. Bağlam gerekiyor."
}
```

**Bağlamsal durumlar:**
- Hastalık (geçici mi kalıcı mı?)
- Yaralanma (kırık → koş ❌, bere → koş ✅?)
- Yorgunluk (hafif → devam, aşırı → uyumalı)

---

## ✅ EVIDENTIAL (-miş) ÖRNEKLERI (50 adet)

### Kategoriler:

**CONSISTENT (15 adet) - Tutarlı kullanım**
```json
{
  "id": "EVID_XXX",
  "text": "Ali gelmiş. Ayşe de gelmiş.",
  "phenomenon": "evidential_ambiguity",
  "label": "CONSISTENT",
  "explanation": "Her iki cümle de evidential (-miş). Tutarlı rivayet tarzı."
}
```

**Pattern'ler:**
- İki cümle de -miş (hearsay consistency)
- İki cümle de -di (direct evidence consistency)
- Subordinate clause: "Ali geldiğinde..." (consistent tense)

**INCONSISTENT (20 adet) - Evidentiality çatışması**
```json
{
  "id": "EVID_XXX",
  "text": "Ali gördüm. Sonra görmüş.",
  "phenomenon": "evidential_ambiguity",
  "label": "INCONSISTENT",
  "explanation": "Birinci şahıs ('gördüm') direct evidence gösterir. 'Görmüş' evidential ile çelişir (kendim görmedim mi?)."
}
```

**Pattern'ler:**
- 1st person verb + -miş (çelişki: ben gördüm ama görmüşüm??)
- Zaman zıtlığı: "Dün geldi (kesin). Dün gelmiş (rivayet)." → Tutarsız

**AMBIGUOUS (15 adet) - Evidential belirsizlik**
```json
{
  "id": "EVID_XXX",
  "text": "Ali dün geldi. Bugün Ayşe'yi görmüş.",
  "phenomenon": "evidential_ambiguity",
  "label": "AMBIGUOUS",
  "explanation": "-di (direct) ve -miş (evidential) karışımı. Zamansal sıra belli değil. 'Görmüş' ne zaman?"
}
```

**Pattern'ler:**
- -di + -miş mixing (reliability shift)
- Temporal anchor yok: "gelmiş" (ne zaman?)
- Inferential -miş: "Yağmur yağmış" (ıslak yer → çıkarım)

---

## 📝 YAZMA KURALLARI

### ✅ YAPILACAKLAR:
1. **Kısa tut** - Max 2-3 cümle
2. **Basit kelimeler** - Karmaşık metafor yok
3. **Net etiket** - Eğer AMBIGUOUS ise, neden belirsiz olduğunu yaz
4. **Linguistic analysis doldur** - Tense, person, verb mutlaka yaz
5. **Günlük hayattan** - "Ali yemek yedi", "Ayşe uyudu" gibi

### ❌ YAPILMAYACAKLAR:
1. **Uzun hikayeler** - 3 cümleden fazla yok
2. **Metafor/mecaz** - "Ali kalbini kırdı" gibi değil
3. **Karmaşık sözdizimi** - "Ali'nin gittiği yere..." değil
4. **Belirsiz isimler** - "Biri", "Birisi" yerine "Ali", "Ayşe"
5. **Çoklu fenomen** - Bir örnekte hem pro-drop hem state hem evidential karıştırma

---

## 🎯 GÜNLÜK HEDEFLER

**Gün 1:** 10 pro-drop (2 saat)
**Gün 2:** 10 pro-drop (2 saat)
**Gün 3:** 10 pro-drop (2 saat)
**Gün 4:** 10 pro-drop (2 saat)
**Gün 5:** 10 pro-drop (2 saat)

→ 5 gün = 50 pro-drop ✅

**Gün 6-10:** 50 state persistence
**Gün 11-15:** 50 evidential

**Toplam:** 15 gün, günde 2 saat = 150 örnek

---

## 📊 KALİTE KONTROL

Her 10 örnekte bir şunu kontrol et:

✅ Label dağılımı doğru mu? (35 CONS, 10 INCONS, 5 AMB for prodrop)
✅ Linguistic analysis dolu mu?
✅ Explanation net mi?
✅ Tekrar var mı? (aynı pattern'i çok kullanma)

---

## 🚀 İLK 10 ÖRNEK HAZIR!

Şu anda `turktemp_template.json` dosyasında:
- ✅ PRODROP_001 - PRODROP_013 (13 örnek hazır!)
- ✅ STATE_001 - STATE_002 (2 örnek var)
- ✅ EVID_001 - EVID_002 (2 örnek var)

**Kalan:**
- Pro-drop: 37 adet (13/50 tamamlandı!)
- State: 48 adet
- Evidential: 48 adet

**Sonraki adım:** PRODROP_014'ten devam et! 🎯
