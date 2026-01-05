import json

# Load existing data
with open('data/datasets/turktemp_template.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# New STATE examples
new_state = [
  {
    "id": "STATE_003",
    "text": "Ali uyudu. Uyandı. Kahvaltı yaptı.",
    "phenomenon": "state_persistence",
    "label": "CONSISTENT",
    "explanation": "Uyku geçici durumdur. Sonrasında eylem mümkündür."
  },
  {
    "id": "STATE_004",
    "text": "Ayşe yoruldu. Dinlendi. Yola çıktı.",
    "phenomenon": "state_persistence",
    "label": "CONSISTENT",
    "explanation": "Yorgunluk geçici bir durumdur."
  },
  {
    "id": "STATE_005",
    "text": "Mehmet acıktı. Yemek yedi. Çalıştı.",
    "phenomenon": "state_persistence",
    "label": "CONSISTENT",
    "explanation": "Açlık giderilebilen geçici bir durumdur."
  },
  {
    "id": "STATE_006",
    "text": "Zeynep öfkelendi. Sakinleşti. Konuştu.",
    "phenomenon": "state_persistence",
    "label": "CONSISTENT",
    "explanation": "Öfke geçici bir ruh halidir."
  },
  {
    "id": "STATE_007",
    "text": "Ali dinlendi. Ayağa kalktı. Dışarı çıktı.",
    "phenomenon": "state_persistence",
    "label": "CONSISTENT",
    "explanation": "Dinlenme geçici bir durumdur."
  },
  {
    "id": "STATE_008",
    "text": "Ayşe uyudu. Uyandı. Ders çalıştı.",
    "phenomenon": "state_persistence",
    "label": "CONSISTENT",
    "explanation": "Uyuma durumu sona ermiştir."
  },
  {
    "id": "STATE_009",
    "text": "Mehmet yoruldu. Oturdu. Kalktı.",
    "phenomenon": "state_persistence",
    "label": "CONSISTENT",
    "explanation": "Yorgunluk kalıcı değildir."
  },
  {
    "id": "STATE_010",
    "text": "Ali acıktı. Yemek yedi. Koştu.",
    "phenomenon": "state_persistence",
    "label": "CONSISTENT",
    "explanation": "Açlık giderildikten sonra eylem yapılabilir."
  },
  {
    "id": "STATE_011",
    "text": "Zeynep dinlendi. Toparlandı. Çıktı.",
    "phenomenon": "state_persistence",
    "label": "CONSISTENT",
    "explanation": "Dinlenme sonrası hareket mümkündür."
  },
  {
    "id": "STATE_012",
    "text": "Ayşe öfkelendi. Sustu. Gitti.",
    "phenomenon": "state_persistence",
    "label": "CONSISTENT",
    "explanation": "Öfke geçici bir durumdur."
  },
  {
    "id": "STATE_013",
    "text": "Ali uyudu. Sabah kalktı. İşe gitti.",
    "phenomenon": "state_persistence",
    "label": "CONSISTENT",
    "explanation": "Uyku sona ermiştir."
  },
  {
    "id": "STATE_014",
    "text": "Mehmet yoruldu. Dinlendi. Konuştu.",
    "phenomenon": "state_persistence",
    "label": "CONSISTENT",
    "explanation": "Yorgunluk geçicidir."
  },
  {
    "id": "STATE_015",
    "text": "Ayşe acıktı. Bir şeyler yedi. Çalıştı.",
    "phenomenon": "state_persistence",
    "label": "CONSISTENT",
    "explanation": "Açlık kalıcı değildir."
  },
  {
    "id": "STATE_016",
    "text": "Zeynep dinlendi. Kendine geldi. Yürüdü.",
    "phenomenon": "state_persistence",
    "label": "CONSISTENT",
    "explanation": "Dinlenme sonrası eylem mümkündür."
  },
  {
    "id": "STATE_017",
    "text": "Ali öfkelendi. Sakinleşti. Yazdı.",
    "phenomenon": "state_persistence",
    "label": "CONSISTENT",
    "explanation": "Öfke geçici bir durumdur."
  },
  {
    "id": "STATE_018",
    "text": "Mehmet uyudu. Uyandı. Telefon etti.",
    "phenomenon": "state_persistence",
    "label": "CONSISTENT",
    "explanation": "Uyku bitmiştir."
  },
  {
    "id": "STATE_019",
    "text": "Ayşe yoruldu. Oturdu. Kalktı.",
    "phenomenon": "state_persistence",
    "label": "CONSISTENT",
    "explanation": "Yorgunluk geçici durumdur."
  },
  {
    "id": "STATE_020",
    "text": "Ali acıktı. Yemek yedi. Gitti.",
    "phenomenon": "state_persistence",
    "label": "CONSISTENT",
    "explanation": "Açlık sonrası hareket mümkündür."
  },
  {
    "id": "STATE_021",
    "text": "Zeynep dinlendi. Ayağa kalktı. Çalıştı.",
    "phenomenon": "state_persistence",
    "label": "CONSISTENT",
    "explanation": "Dinlenme geçici bir durumdur."
  },
  {
    "id": "STATE_022",
    "text": "Ali öldü. Sonra yürüdü.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Ölüm kalıcı durumdur. Sonrası eylem mümkün değildir."
  },
  {
    "id": "STATE_023",
    "text": "Mehmet doğdu. Konuştu.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Doğumdan hemen sonra konuşma mümkün değildir."
  },
  {
    "id": "STATE_024",
    "text": "Ayşe emekli oldu. Ertesi gün işe gitti.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Emeklilik kalıcı bir durumdur."
  },
  {
    "id": "STATE_025",
    "text": "Ali mezun oldu. Ertesi gün sınava girdi.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Mezuniyet sonrası aynı statüyle sınav çelişkilidir."
  },
  {
    "id": "STATE_026",
    "text": "Zeynep boşandı. Sonra evliliğini sürdürdü.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Boşanma kalıcı bir durumdur."
  },
  {
    "id": "STATE_027",
    "text": "Mehmet öldü. İşe gitti.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Ölüm sonrası eylem yapılamaz."
  },
  {
    "id": "STATE_028",
    "text": "Ayşe emekli oldu. Maaş bordrosu imzaladı.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Aktif çalışma durumu ile çelişir."
  },
  {
    "id": "STATE_029",
    "text": "Ali doğdu. Araba kullandı.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Doğum sonrası böyle bir eylem mümkün değildir."
  },
  {
    "id": "STATE_030",
    "text": "Zeynep mezun oldu. Aynı derse girdi.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Mezuniyet sonrası öğrenci statüsü çelişkilidir."
  },
  {
    "id": "STATE_031",
    "text": "Mehmet boşandı. Eşiyle yaşadı.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Boşanma sonrası evlilik durumu çelişir."
  },
  {
    "id": "STATE_032",
    "text": "Ali öldü. Telefon etti.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Ölüm kalıcıdır."
  },
  {
    "id": "STATE_033",
    "text": "Ayşe doğdu. İşe gitti.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Zaman uyumsuzluğu vardır."
  },
  {
    "id": "STATE_034",
    "text": "Zeynep emekli oldu. Vardiyaya çıktı.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Emeklilik sonrası çalışma çelişkilidir."
  },
  {
    "id": "STATE_035",
    "text": "Mehmet mezun oldu. Ders aldı.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Mezuniyet sonrası öğrenci rolü çelişir."
  },
  {
    "id": "STATE_036",
    "text": "Ali boşandı. Nikah yaptı.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Boşanma sonrası hemen evlilik durumu çelişkilidir."
  },
  {
    "id": "STATE_037",
    "text": "Ayşe öldü. Konuştu.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Ölüm sonrası eylem mümkün değildir."
  },
  {
    "id": "STATE_038",
    "text": "Mehmet emekli oldu. Mesaiye kaldı.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Emeklilik kalıcı durumdur."
  },
  {
    "id": "STATE_039",
    "text": "Zeynep doğdu. Üniversiteye gitti.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Zamansal tutarsızlık vardır."
  },
  {
    "id": "STATE_040",
    "text": "Ali mezun oldu. Diploma aldı.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Mezuniyet sonrası tekrar mezuniyet eylemi çelişkilidir."
  },
  {
    "id": "STATE_041",
    "text": "Ayşe boşandı. Eşiyle tatile çıktı.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Boşanma sonrası eş durumu çelişir."
  },
  {
    "id": "STATE_042",
    "text": "Ali hastalandı. Sonra çalıştı.",
    "phenomenon": "state_persistence",
    "label": "AMBIGUOUS",
    "explanation": "Hastalığın geçici mi kalıcı mı olduğu belirsiz."
  },
  {
    "id": "STATE_043",
    "text": "Mehmet rahatsızlandı. Dışarı çıktı.",
    "phenomenon": "state_persistence",
    "label": "AMBIGUOUS",
    "explanation": "Rahatsızlığın durumu net değildir."
  },
  {
    "id": "STATE_044",
    "text": "Ayşe hastalandı. Koştu.",
    "phenomenon": "state_persistence",
    "label": "AMBIGUOUS",
    "explanation": "Hastalığın şiddeti belirsizdir."
  },
  {
    "id": "STATE_045",
    "text": "Ali öldü. Sonra gülümsedi.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Ölüm sonrası eylem yapılamaz."
  },
  {
    "id": "STATE_046",
    "text": "Zeynep emekli oldu. Toplantıya katıldı.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Emeklilik sonrası aktif görev çelişkilidir."
  },
  {
    "id": "STATE_047",
    "text": "Mehmet mezun oldu. Aynı okulda okudu.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Mezuniyet sonrası öğrenci statüsü çelişir."
  },
  {
    "id": "STATE_048",
    "text": "Ayşe boşandı. Evliliğini sürdürdü.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Boşanma kalıcı bir durumdur."
  },
  {
    "id": "STATE_049",
    "text": "Ali doğdu. Sonra konuşmaya başladı.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Doğum sonrası hemen konuşma tutarsızdır."
  },
  {
    "id": "STATE_050",
    "text": "Zeynep öldü. Ardından yazdı.",
    "phenomenon": "state_persistence",
    "label": "INCONSISTENT",
    "explanation": "Ölüm kalıcı durumdur."
  }
]

# Find insertion point (after STATE_002)
insert_index = None
for i, case in enumerate(data['test_cases']):
    if case['id'] == 'STATE_002':
        insert_index = i + 1
        break

if insert_index is not None:
    # Insert new examples
    data['test_cases'][insert_index:insert_index] = new_state
    
    # Save updated data
    with open('data/datasets/turktemp_template.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Added {len(new_state)} STATE examples")
    print(f"Total examples now: {len(data['test_cases'])}")
else:
    print("❌ Could not find STATE_002")
