import json

# Load existing data
with open('data/datasets/turktemp_template.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# New EVIDENTIAL examples
new_evid = [
  {
    "id": "EVID_003",
    "text": "Ali gelmiş. Ayşe de gelmiş.",
    "phenomenon": "evidential_ambiguity",
    "label": "CONSISTENT",
    "explanation": "Her iki cümlede de evidential (-miş) kullanılmıştır."
  },
  {
    "id": "EVID_004",
    "text": "Mehmet işi bitirmiş. Eve gitmiş.",
    "phenomenon": "evidential_ambiguity",
    "label": "CONSISTENT",
    "explanation": "Her iki ifade de dolaylı bilgi aktarır."
  },
  {
    "id": "EVID_005",
    "text": "Ayşe hasta olmuş. Bugün çıkmamış.",
    "phenomenon": "evidential_ambiguity",
    "label": "CONSISTENT",
    "explanation": "Tüm fiiller -miş ile evidentialdır."
  },
  {
    "id": "EVID_006",
    "text": "Ali sınavı geçmiş. Çok sevinmiş.",
    "phenomenon": "evidential_ambiguity",
    "label": "CONSISTENT",
    "explanation": "Aynı bilgi kaynağı türü korunmuştur."
  },
  {
    "id": "EVID_007",
    "text": "Zeynep gelmemiş. Evde kalmış.",
    "phenomenon": "evidential_ambiguity",
    "label": "CONSISTENT",
    "explanation": "Her iki cümle rivayet kipindedir."
  },
  {
    "id": "EVID_008",
    "text": "Ahmet erken çıkmış. Otobüsü kaçırmış.",
    "phenomenon": "evidential_ambiguity",
    "label": "CONSISTENT",
    "explanation": "Evidential kullanım tutarlıdır."
  },
  {
    "id": "EVID_009",
    "text": "Öğretmen gelmiş. Ders başlamış.",
    "phenomenon": "evidential_ambiguity",
    "label": "CONSISTENT",
    "explanation": "Dolaylı geçmiş zaman korunmuştur."
  },
  {
    "id": "EVID_010",
    "text": "Ali dışarı çıkmış. Yağmur yağmış.",
    "phenomenon": "evidential_ambiguity",
    "label": "CONSISTENT",
    "explanation": "Her iki olay da rivayetle aktarılır."
  },
  {
    "id": "EVID_011",
    "text": "Ayşe mesaj atmış. Cevap gelmiş.",
    "phenomenon": "evidential_ambiguity",
    "label": "CONSISTENT",
    "explanation": "Evidential kip tutarlıdır."
  },
  {
    "id": "EVID_012",
    "text": "Mehmet uyumuş. Geç kalkmış.",
    "phenomenon": "evidential_ambiguity",
    "label": "CONSISTENT",
    "explanation": "Her iki fiil de -miş ile verilmiştir."
  },
  {
    "id": "EVID_013",
    "text": "Zeynep işi bırakmış. Şehre taşınmış.",
    "phenomenon": "evidential_ambiguity",
    "label": "CONSISTENT",
    "explanation": "Aynı evidential perspektif sürer."
  },
  {
    "id": "EVID_014",
    "text": "Ali kazanmış. Herkes konuşmuş.",
    "phenomenon": "evidential_ambiguity",
    "label": "CONSISTENT",
    "explanation": "Dolaylı bilgi aktarımı tutarlıdır."
  },
  {
    "id": "EVID_015",
    "text": "Ayşe gelmiş. Toplantı bitmiş.",
    "phenomenon": "evidential_ambiguity",
    "label": "CONSISTENT",
    "explanation": "Her iki cümlede evidential vardır."
  },
  {
    "id": "EVID_016",
    "text": "Ben gördüm. Sonra görmüş.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Birinci şahıs kesin geçmiş ile evidential çelişir."
  },
  {
    "id": "EVID_017",
    "text": "Ben yaptım. Yapmışlar.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Kesin bilgi sonrası rivayet uyumsuzdur."
  },
  {
    "id": "EVID_018",
    "text": "Ali geldi. Sonra gelmiş.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Aynı olay için -di ve -miş çelişir."
  },
  {
    "id": "EVID_019",
    "text": "Ayşe sınavı geçti. Geçmiş.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Kesinlikten rivayete geçiş tutarsızdır."
  },
  {
    "id": "EVID_020",
    "text": "Ben duydum. Duymuşum.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Birinci şahısta evidential kullanımı çelişkilidir."
  },
  {
    "id": "EVID_021",
    "text": "Ali kazandı. Kazanmış.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Aynı bilgi için farklı evidential statüler var."
  },
  {
    "id": "EVID_022",
    "text": "Ayşe geldi. Sonra gitmiş.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Kesin geçmişten rivayete geçiş sorunlu."
  },
  {
    "id": "EVID_023",
    "text": "Ben baktım. Bakmışım.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Kişisel deneyim rivayetle çelişir."
  },
  {
    "id": "EVID_024",
    "text": "Ali yazdı. Yazmış.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Aynı eylem için iki farklı kip çelişir."
  },
  {
    "id": "EVID_025",
    "text": "Ayşe gördü. Görmüş.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Kesin gözlem sonrası rivayet uyumsuzdur."
  },
  {
    "id": "EVID_026",
    "text": "Ben aldım. Almışım.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Birinci şahısta bilgi kaynağı çelişir."
  },
  {
    "id": "EVID_027",
    "text": "Ali yaptı. Yapmış.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Aynı olay için kesin ve rivayet karışır."
  },
  {
    "id": "EVID_028",
    "text": "Ayşe konuştu. Konuşmuş.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Evidential tutarsızlığı vardır."
  },
  {
    "id": "EVID_029",
    "text": "Ben gittim. Gitmişim.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Doğrudan deneyim rivayetle çelişir."
  },
  {
    "id": "EVID_030",
    "text": "Ali aldı. Almış.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Kesinlik ve rivayet aynı olayda çakışır."
  },
  {
    "id": "EVID_031",
    "text": "Ayşe yazdı. Yazmışlar.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Bilgi kaynağı ve özne belirsizleşir."
  },
  {
    "id": "EVID_032",
    "text": "Ben gördüm. Görmüşler.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Birinci şahıs kesinliği rivayetle çelişir."
  },
  {
    "id": "EVID_033",
    "text": "Ali koştu. Koşmuş.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Aynı eylem için kip uyumsuzluğu vardır."
  },
  {
    "id": "EVID_034",
    "text": "Ayşe geldi. Gelmişler.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Kesin ve rivayet kipleri karışmıştır."
  },
  {
    "id": "EVID_035",
    "text": "Ben yazdım. Yazmışım.",
    "phenomenon": "evidential_ambiguity",
    "label": "INCONSISTENT",
    "explanation": "Birinci şahıs evidential kullanımı tutarsızdır."
  },
  {
    "id": "EVID_036",
    "text": "Ali dün geldi. Bugün Ayşe'yi görmüş.",
    "phenomenon": "evidential_ambiguity",
    "label": "AMBIGUOUS",
    "explanation": "-di ve -miş karışımı; bilgi kaynağı belirsiz."
  },
  {
    "id": "EVID_037",
    "text": "Ayşe sınavı geçti. Sonra çok sevinmiş.",
    "phenomenon": "evidential_ambiguity",
    "label": "AMBIGUOUS",
    "explanation": "İlk olay kesin, ikincisi dolaylı."
  },
  {
    "id": "EVID_038",
    "text": "Ali eve gitti. Kapıyı kapatmış.",
    "phenomenon": "evidential_ambiguity",
    "label": "AMBIGUOUS",
    "explanation": "Farklı bilgi kaynakları karışmıştır."
  },
  {
    "id": "EVID_039",
    "text": "Ayşe konuştu. Herkes duymuş.",
    "phenomenon": "evidential_ambiguity",
    "label": "AMBIGUOUS",
    "explanation": "Kesin eylem ve rivayet algı karışır."
  },
  {
    "id": "EVID_040",
    "text": "Ali yazdı. Yazdığını söylemiş.",
    "phenomenon": "evidential_ambiguity",
    "label": "AMBIGUOUS",
    "explanation": "Dolaylı aktarım belirsizlik yaratır."
  },
  {
    "id": "EVID_041",
    "text": "Ayşe geldi. Sonra gitmiş diyorlar.",
    "phenomenon": "evidential_ambiguity",
    "label": "AMBIGUOUS",
    "explanation": "İki farklı bilgi kaynağı vardır."
  },
  {
    "id": "EVID_042",
    "text": "Ali kazandı. Kazanmış olabilir.",
    "phenomenon": "evidential_ambiguity",
    "label": "AMBIGUOUS",
    "explanation": "Kesinlik ve olasılık karışır."
  },
  {
    "id": "EVID_043",
    "text": "Ayşe gördü. Görmüş deniyor.",
    "phenomenon": "evidential_ambiguity",
    "label": "AMBIGUOUS",
    "explanation": "Bilginin kaynağı belirsizleşir."
  },
  {
    "id": "EVID_044",
    "text": "Ali geldi. Geç gelmiş.",
    "phenomenon": "evidential_ambiguity",
    "label": "AMBIGUOUS",
    "explanation": "Zaman bilgisi evidential ile karışır."
  },
  {
    "id": "EVID_045",
    "text": "Ayşe yazdı. Yazmış olabilir.",
    "phenomenon": "evidential_ambiguity",
    "label": "AMBIGUOUS",
    "explanation": "Kesinlik ile olasılık birlikte kullanılmıştır."
  },
  {
    "id": "EVID_046",
    "text": "Ali konuştu. Konuşmuş denildi.",
    "phenomenon": "evidential_ambiguity",
    "label": "AMBIGUOUS",
    "explanation": "Dolaylı aktarımla belirsizlik oluşur."
  },
  {
    "id": "EVID_047",
    "text": "Ayşe gitti. Gitmiş olabilir.",
    "phenomenon": "evidential_ambiguity",
    "label": "AMBIGUOUS",
    "explanation": "Kesin ve olasılıklı bilgi karışır."
  },
  {
    "id": "EVID_048",
    "text": "Ali aldı. Almış deniyor.",
    "phenomenon": "evidential_ambiguity",
    "label": "AMBIGUOUS",
    "explanation": "Bilgi kaynağı net değildir."
  },
  {
    "id": "EVID_049",
    "text": "Ayşe gördü. Görmüş olabilirler.",
    "phenomenon": "evidential_ambiguity",
    "label": "AMBIGUOUS",
    "explanation": "Kesinlik ile rivayet birleşmiştir."
  },
  {
    "id": "EVID_050",
    "text": "Ali yazdı. Yazmış diye duydum.",
    "phenomenon": "evidential_ambiguity",
    "label": "AMBIGUOUS",
    "explanation": "Doğrudan ve dolaylı bilgi çakışır."
  }
]

# Find insertion point (after EVID_002)
insert_index = None
for i, case in enumerate(data['test_cases']):
    if case['id'] == 'EVID_002':
        insert_index = i + 1
        break

if insert_index is not None:
    # Insert new examples
    data['test_cases'][insert_index:insert_index] = new_evid
    
    # Save updated data
    with open('data/datasets/turktemp_template.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Added {len(new_evid)} EVIDENTIAL examples")
    print(f"Total examples now: {len(data['test_cases'])}")
    
    # Print distribution
    prodrop_count = sum(1 for c in data['test_cases'] if c['phenomenon'] == 'prodrop_resolution')
    state_count = sum(1 for c in data['test_cases'] if c['phenomenon'] == 'state_persistence')
    evid_count = sum(1 for c in data['test_cases'] if c['phenomenon'] == 'evidential_ambiguity')
    
    print(f"\n📊 Dataset Distribution:")
    print(f"   Pro-drop: {prodrop_count}/50")
    print(f"   State: {state_count}/50")
    print(f"   Evidential: {evid_count}/50")
    print(f"\n🎉 DATASET COMPLETE: {len(data['test_cases'])}/150 examples!")
else:
    print("❌ Could not find EVID_002")
