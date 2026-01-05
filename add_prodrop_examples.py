import json

# Load existing data
with open('data/datasets/turktemp_template.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# New PRODROP examples
new_prodrop = [
  {
    "id": "PRODROP_014",
    "text": "Mehmet işe gitti. Yoruldu. Eve döndü.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Özne 'Mehmet' tüm cümlelerde aynıdır."
  },
  {
    "id": "PRODROP_015",
    "text": "Ayşe markete çıktı. Alışveriş yaptı. Döndü.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Tüm yüklemler aynı özneye, Ayşe'ye aittir."
  },
  {
    "id": "PRODROP_016",
    "text": "Ali koştu. Terledi. Su içti.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Gizli özne her cümlede Ali'dir."
  },
  {
    "id": "PRODROP_017",
    "text": "Zeynep ders çalıştı. Yoruldu. Uyudu.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Özne zinciri bozulmadan devam eder."
  },
  {
    "id": "PRODROP_018",
    "text": "Babam eve geldi. Dinlendi. Televizyon izledi.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Üç cümlede de özne 'babam'dır."
  },
  {
    "id": "PRODROP_019",
    "text": "Çocuk dışarı çıktı. Oynadı. Acıktı.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Gizli özne aynı kişiye işaret eder."
  },
  {
    "id": "PRODROP_020",
    "text": "Elif kitabı aldı. Okudu. Bitirdi.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Tüm fiiller Elif'e bağlıdır."
  },
  {
    "id": "PRODROP_021",
    "text": "Öğrenci sınava girdi. Heyecanlandı. Başardı.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Özne değişimi yoktur."
  },
  {
    "id": "PRODROP_022",
    "text": "Kedi masaya çıktı. Atladi. Kaçtı.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Gizli özne tüm cümlelerde kedidir."
  },
  {
    "id": "PRODROP_023",
    "text": "Ahmet telefon etti. Konuştu. Kapattı.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Özne Ahmet olarak korunur."
  },
  {
    "id": "PRODROP_024",
    "text": "Anne yemek yaptı. Servis etti. Topladı.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Tüm eylemler aynı özneye aittir."
  },
  {
    "id": "PRODROP_025",
    "text": "Genç adam koşuya çıktı. Yoruldu. Eve döndü.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Özne tutarlıdır."
  },
  {
    "id": "PRODROP_026",
    "text": "Mert kahvaltı yaptı. Çay içti. Çıktı.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Gizli özne Mert'tir."
  },
  {
    "id": "PRODROP_027",
    "text": "Kadın kapıyı açtı. Girdi. Oturdu.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Üç fiil de aynı özneye bağlanır."
  },
  {
    "id": "PRODROP_028",
    "text": "Hasan arabayı yıkadı. Kuruladı. Park etti.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Özne Hasan'dır ve değişmez."
  },
  {
    "id": "PRODROP_029",
    "text": "Çocuk ödev yaptı. Bitirdi. Sevindi.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Gizli özne aynı kalır."
  },
  {
    "id": "PRODROP_030",
    "text": "Selin mesaj yazdı. Gönderdi. Bekledi.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Özne zinciri nettir."
  },
  {
    "id": "PRODROP_031",
    "text": "Adam bilet aldı. Girdi. Oturdu.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Tüm cümlelerde özne aynıdır."
  },
  {
    "id": "PRODROP_032",
    "text": "Öğretmen sınıfa girdi. Konuştu. Çıktı.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Gizli özne öğretmendir."
  },
  {
    "id": "PRODROP_033",
    "text": "Ali valizi aldı. Taşıdı. Bıraktı.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Özne Ali olarak devam eder."
  },
  {
    "id": "PRODROP_034",
    "text": "Kız telefonu buldu. Sevindi. Aradı.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Üç cümlede de aynı özne vardır."
  },
  {
    "id": "PRODROP_035",
    "text": "Komşu kapıyı çaldı. Bekledi. Gitti.",
    "phenomenon": "prodrop_resolution",
    "label": "CONSISTENT",
    "explanation": "Özne tutarlı biçimde komşudur."
  },
  {
    "id": "PRODROP_036",
    "text": "Ali maça başladı. Bitti.",
    "phenomenon": "prodrop_resolution",
    "label": "INCONSISTENT",
    "explanation": "Ali kişi iken 'bitti' maçla ilgilidir."
  },
  {
    "id": "PRODROP_037",
    "text": "Ayşe çayı koydu. Taştı.",
    "phenomenon": "prodrop_resolution",
    "label": "INCONSISTENT",
    "explanation": "İkinci cümlede özne çaydır, Ayşe değil."
  },
  {
    "id": "PRODROP_038",
    "text": "Mehmet kitabı açtı. Koptu.",
    "phenomenon": "prodrop_resolution",
    "label": "INCONSISTENT",
    "explanation": "'Koptu' kitabın sayfasına aittir."
  },
  {
    "id": "PRODROP_039",
    "text": "Çocuk topu attı. Kırıldı.",
    "phenomenon": "prodrop_resolution",
    "label": "INCONSISTENT",
    "explanation": "İkinci fiilin öznesi top ya da camdır."
  },
  {
    "id": "PRODROP_040",
    "text": "Ali kapıyı kapattı. Sustı.",
    "phenomenon": "prodrop_resolution",
    "label": "INCONSISTENT",
    "explanation": "İkinci cümlede özne ortamdır, kişi değil."
  },
  {
    "id": "PRODROP_041",
    "text": "Ayşe yemeği yaptı. Soğudu.",
    "phenomenon": "prodrop_resolution",
    "label": "INCONSISTENT",
    "explanation": "'Soğudu' yemekle ilgilidir."
  },
  {
    "id": "PRODROP_042",
    "text": "Hasan düğmeye bastı. Çalıştı.",
    "phenomenon": "prodrop_resolution",
    "label": "INCONSISTENT",
    "explanation": "İkinci fiilin öznesi makinedir."
  },
  {
    "id": "PRODROP_043",
    "text": "Kadın lambayı açtı. Yandı.",
    "phenomenon": "prodrop_resolution",
    "label": "INCONSISTENT",
    "explanation": "Özne kayması vardır."
  },
  {
    "id": "PRODROP_044",
    "text": "Ali filmi başlattı. Bitti.",
    "phenomenon": "prodrop_resolution",
    "label": "INCONSISTENT",
    "explanation": "İlk özne kişi, ikinci olaydır."
  },
  {
    "id": "PRODROP_045",
    "text": "Zeynep bardağı itti. Devrildi.",
    "phenomenon": "prodrop_resolution",
    "label": "INCONSISTENT",
    "explanation": "İkinci fiilin öznesi bardaktır."
  },
  {
    "id": "PRODROP_046",
    "text": "Ali Ayşe'yi gördü. Gitti.",
    "phenomenon": "prodrop_resolution",
    "label": "AMBIGUOUS",
    "explanation": "'Gitti' Ali mi Ayşe mi belirsiz."
  },
  {
    "id": "PRODROP_047",
    "text": "Mehmet Ahmet'e baktı. Konuştu.",
    "phenomenon": "prodrop_resolution",
    "label": "AMBIGUOUS",
    "explanation": "Konuşan kişinin kim olduğu net değil."
  },
  {
    "id": "PRODROP_048",
    "text": "Ayşe annesini aradı. Geldi.",
    "phenomenon": "prodrop_resolution",
    "label": "AMBIGUOUS",
    "explanation": "Gelen kişinin Ayşe mi anne mi olduğu belirsiz."
  },
  {
    "id": "PRODROP_049",
    "text": "Ali topu Murat'a verdi. Attı.",
    "phenomenon": "prodrop_resolution",
    "label": "AMBIGUOUS",
    "explanation": "Topu atan kişi net değildir."
  },
  {
    "id": "PRODROP_050",
    "text": "Zeynep öğretmeni gördü. Selamladı.",
    "phenomenon": "prodrop_resolution",
    "label": "AMBIGUOUS",
    "explanation": "Selamlayan özne açık değildir."
  }
]

# Find insertion point (after PRODROP_013)
insert_index = None
for i, case in enumerate(data['test_cases']):
    if case['id'] == 'PRODROP_013':
        insert_index = i + 1
        break

if insert_index is not None:
    # Insert new examples
    data['test_cases'][insert_index:insert_index] = new_prodrop
    
    # Save updated data
    with open('data/datasets/turktemp_template.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Added {len(new_prodrop)} PRODROP examples")
    print(f"Total examples now: {len(data['test_cases'])}")
else:
    print("❌ Could not find PRODROP_013")
