# GPT'ye Dataset Ürettirme Promptu

## 1. PRO-DROP ÖRNEKLERİ (37 tane daha lazım)

**GPT'ye ver:**

```
Sen bir Türkçe dilbilimcisin. Aşağıdaki JSON formatında 37 adet "pro-drop resolution" örneği üret.

KURALLAR:
- Kısa cümleler (2-3 cümle max)
- Basit kelimeler, günlük hayattan
- Distribution: 22 CONSISTENT, 10 INCONSISTENT, 5 AMBIGUOUS

CONSISTENT örneği:
{
  "id": "PRODROP_014",
  "text": "Mehmet işe gitti. Yoruldu. Eve döndü.",
  "phenomenon": "prodrop_resolution",
  "label": "CONSISTENT",
  "explanation": "Özne 'Mehmet' üç cümlede de aynı."
}

AMBIGUOUS örneği:
{
  "id": "PRODROP_015",
  "text": "Ali yemek yedi. Ayşe kahve içti. Gitti.",
  "phenomenon": "prodrop_resolution",
  "label": "AMBIGUOUS",
  "explanation": "İki özne var. 'Gitti' → kim? Belirsiz."
}

INCONSISTENT örneği:
{
  "id": "PRODROP_016",
  "text": "Ali başladı. Bitti.",
  "phenomenon": "prodrop_resolution",
  "label": "INCONSISTENT",
  "explanation": "Özne kayması: Ali başladı ama 'bitti' başka bir şeye ait."
}

ID'leri PRODROP_014'ten PRODROP_050'ye kadar artır.
Sadece JSON array olarak ver (açıklama yazma).
```

---

## 2. STATE PERSISTENCE ÖRNEKLERİ (48 tane lazım)

**GPT'ye ver:**

```
Sen bir Türkçe dilbilimcisin. Aşağıdaki JSON formatında 48 adet "state persistence" örneği üret.

KURALLAR:
- Kalıcı durumlar (ölmek, doğmak, emekli olmak) → sonrası eylem INCONSISTENT
- Geçici durumlar (uyumak, yorulmak) → sonrası eylem CONSISTENT
- Distribution: 20 CONSISTENT, 25 INCONSISTENT, 3 AMBIGUOUS

CONSISTENT örneği (geçici durum):
{
  "id": "STATE_003",
  "text": "Ali uyudu. Uyandı. Kahvaltı yaptı.",
  "phenomenon": "state_persistence",
  "label": "CONSISTENT",
  "explanation": "Uyku geçici durum. Bitince eylem yapılabilir."
}

INCONSISTENT örneği (kalıcı durum):
{
  "id": "STATE_004",
  "text": "Ali öldü. Sonra koştu.",
  "phenomenon": "state_persistence",
  "label": "INCONSISTENT",
  "explanation": "Ölüm kalıcı durum. Sonra eylem yapılamaz."
}

AMBIGUOUS örneği:
{
  "id": "STATE_005",
  "text": "Ali hastalandı. Sonra koştu.",
  "phenomenon": "state_persistence",
  "label": "AMBIGUOUS",
  "explanation": "Hastalık geçici mi kalıcı mı belirsiz."
}

Kalıcı durumlar kullan: öldü, doğdu, emekli oldu, mezun oldu, boşandı
Geçici durumlar kullan: uyudu, yoruldu, öfkelendi, acıktı, dinlendi

ID'leri STATE_003'ten STATE_050'ye kadar artır.
Sadece JSON array olarak ver.
```

---

## 3. EVIDENTIAL (-miş) ÖRNEKLERİ (48 tane lazım)

**GPT'ye ver:**

```
Sen bir Türkçe dilbilimcisin. Aşağıdaki JSON formatında 48 adet "evidential ambiguity" örneği üret.

KURALLAR:
- -miş (evidential/rivayet) vs -di (kesin geçmiş) karışımları
- Distribution: 13 CONSISTENT, 20 INCONSISTENT, 15 AMBIGUOUS

CONSISTENT örneği:
{
  "id": "EVID_003",
  "text": "Ali gelmiş. Ayşe de gelmiş.",
  "phenomenon": "evidential_ambiguity",
  "label": "CONSISTENT",
  "explanation": "Her iki cümle de evidential (-miş). Tutarlı."
}

INCONSISTENT örneği:
{
  "id": "EVID_004",
  "text": "Ben gördüm. Sonra görmüş.",
  "phenomenon": "evidential_ambiguity",
  "label": "INCONSISTENT",
  "explanation": "Birinci şahıs 'gördüm' kesin. 'Görmüş' evidential ile çelişir."
}

AMBIGUOUS örneği:
{
  "id": "EVID_005",
  "text": "Ali dün geldi. Bugün Ayşe'yi görmüş.",
  "phenomenon": "evidential_ambiguity",
  "label": "AMBIGUOUS",
  "explanation": "-di (kesin) ve -miş (evidential) karışımı. Belirsizlik var."
}

ID'leri EVID_003'ten EVID_050'ye kadar artır.
Sadece JSON array olarak ver.
```

---

## 4. SONRA NE YAPACAĞIZ?

1. GPT'den 3 ayrı JSON array alacaksın
2. Bana buraya yapıştır
3. Ben onları `turktemp_template.json`'a ekleyeceğim
4. Sonra Gemini + MESG testlerini çalıştıracağım
5. Sonuçları analiz edip makaleyi yazacağım

---

## ÖZET

**İstenen:**
- 37 PRODROP (PRODROP_014 - PRODROP_050)
- 48 STATE (STATE_003 - STATE_050)  
- 48 EVID (EVID_003 - EVID_050)

**Toplam:** 133 örnek

**Format:** JSON array, sadece examples (metadata yok)

**GPT'ye 3 ayrı mesaj at**, her biri için yukarıdaki promptları kullan.
