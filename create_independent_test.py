"""
Independent Temporal Consistency Test Set
==========================================
TurkTemp'ten TAMAMEN BAĞIMSIZ örnekler.
Kaynak: El yazımı + genel Türkçe dilbilgisi kuralları
"""

INDEPENDENT_TEST_SET = {
    "metadata": {
        "name": "Turkish Temporal Consistency - Independent Test",
        "version": "1.0",
        "description": "TurkTemp'ten bağımsız, farklı senaryolar içeren test seti",
        "created": "2026-01-05",
        "purpose": "External validation için bağımsız test seti"
    },
    "examples": [
        # ============================================================
        # STATE PERSISTENCE - Yeni Senaryolar (TurkTemp'te olmayan)
        # ============================================================
        
        # Ölüm - farklı eylemler
        {"id": "IND_STATE_001", "text": "Mehmet vefat etti. Ertesi gün toplantıya katıldı.", 
         "label": "INCONSISTENT", "phenomenon": "state_persistence",
         "reason": "Vefat eden biri toplantıya katılamaz"},
        
        {"id": "IND_STATE_002", "text": "Dede hayatını kaybetti. Torununa masal anlattı.",
         "label": "INCONSISTENT", "phenomenon": "state_persistence",
         "reason": "Hayatını kaybeden eylem yapamaz"},
        
        {"id": "IND_STATE_003", "text": "Kuş öldü. Kafesinden uçtu.",
         "label": "INCONSISTENT", "phenomenon": "state_persistence",
         "reason": "Ölü kuş uçamaz"},
        
        # Ölüm - tutarlı (zaman sıralaması doğru)
        {"id": "IND_STATE_004", "text": "Ali merdivenden düştü. Sonra hastaneye kaldırıldı. Orada öldü.",
         "label": "CONSISTENT", "phenomenon": "state_persistence",
         "reason": "Eylemler ölümden ÖNCE gerçekleşmiş"},
        
        # Emeklilik
        {"id": "IND_STATE_005", "text": "Müdür emekli oldu. Ertesi gün personel toplantısı yönetti.",
         "label": "INCONSISTENT", "phenomenon": "state_persistence",
         "reason": "Emekli müdür toplantı yönetemez"},
        
        {"id": "IND_STATE_006", "text": "Emekli olduktan sonra bahçesiyle ilgilendi.",
         "label": "CONSISTENT", "phenomenon": "state_persistence",
         "reason": "Bahçeyle ilgilenmek emekliliğe uygun"},
        
        # Mezuniyet
        {"id": "IND_STATE_007", "text": "Zeynep üniversiteden mezun oldu. Final sınavına girdi.",
         "label": "INCONSISTENT", "phenomenon": "state_persistence",
         "reason": "Mezun olduktan sonra sınava girilmez"},
        
        {"id": "IND_STATE_008", "text": "Mezun olduktan sonra iş başvurusu yaptı.",
         "label": "CONSISTENT", "phenomenon": "state_persistence",
         "reason": "Mezuniyet sonrası iş aramak normal"},
        
        # Boşanma
        {"id": "IND_STATE_009", "text": "Çift boşandı. Evlilik yıldönümlerini kutladılar.",
         "label": "INCONSISTENT", "phenomenon": "state_persistence",
         "reason": "Boşanmış çift evlilik yıldönümü kutlamaz"},
        
        {"id": "IND_STATE_010", "text": "Boşandıktan sonra farklı şehirlere taşındılar.",
         "label": "CONSISTENT", "phenomenon": "state_persistence",
         "reason": "Boşanma sonrası ayrı yaşamak normal"},
        
        # Geçici durumlar (tutarlı olmalı)
        {"id": "IND_STATE_011", "text": "Çocuk hastalandı. İyileşti. Okula gitti.",
         "label": "CONSISTENT", "phenomenon": "state_persistence",
         "reason": "Hastalık geçici, iyileşme sonrası eylem mümkün"},
        
        {"id": "IND_STATE_012", "text": "Yorgundu. Dinlendi. Koşuya çıktı.",
         "label": "CONSISTENT", "phenomenon": "state_persistence",
         "reason": "Yorgunluk geçici durum"},
        
        # ============================================================
        # EVIDENTIAL - Yeni Senaryolar
        # ============================================================
        
        # Aynı olay farklı kip
        {"id": "IND_EVID_001", "text": "Ahmet eve geldi. Gelmiş.",
         "label": "INCONSISTENT", "phenomenon": "evidential",
         "reason": "Aynı olay hem kesin hem duyum olamaz"},
        
        {"id": "IND_EVID_002", "text": "Kapı çaldı. Çalmış.",
         "label": "INCONSISTENT", "phenomenon": "evidential",
         "reason": "Aynı olay için farklı kip kullanılamaz"},
        
        {"id": "IND_EVID_003", "text": "Yağmur yağdı. Yağmış.",
         "label": "INCONSISTENT", "phenomenon": "evidential",
         "reason": "Aynı doğa olayı için çelişkili kip"},
        
        # 1. şahıs + evidential
        {"id": "IND_EVID_004", "text": "Ben olayı gördüm. Kaza olmuş.",
         "label": "INCONSISTENT", "phenomenon": "evidential",
         "reason": "Tanık olduktan sonra duyum kipi çelişki"},
        
        {"id": "IND_EVID_005", "text": "Kendi gözümle izledim. Maç bitmiş.",
         "label": "INCONSISTENT", "phenomenon": "evidential",
         "reason": "1. şahıs tanıklık + duyum çelişir"},
        
        # Tutarlı evidential
        {"id": "IND_EVID_006", "text": "Duyduğuma göre toplantı iptal olmuş. Herkes eve gitmiş.",
         "label": "CONSISTENT", "phenomenon": "evidential",
         "reason": "Her iki cümle de duyum kipinde, tutarlı"},
        
        {"id": "IND_EVID_007", "text": "Patron geldi. Sekreter de geldi.",
         "label": "CONSISTENT", "phenomenon": "evidential",
         "reason": "Her iki cümle de kesin geçmiş, tutarlı"},
        
        # Farklı özneler farklı kip
        {"id": "IND_EVID_008", "text": "Ben gittim. Ayşe de gitmiş.",
         "label": "AMBIGUOUS", "phenomenon": "evidential",
         "reason": "Farklı özneler, farklı bilgi kaynakları olabilir"},
        
        {"id": "IND_EVID_009", "text": "Ali geldi. Onun geldiğini bilmiyordum, gelmiş meğer.",
         "label": "CONSISTENT", "phenomenon": "evidential",
         "reason": "Meta-yorum, farklı bilgi kaynağı açıklaması"},
        
        # ============================================================
        # PRODROP - Yeni Senaryolar
        # ============================================================
        
        {"id": "IND_PRODROP_001", "text": "Öğretmen sınıfa girdi. Dersi anlattı.",
         "label": "CONSISTENT", "phenomenon": "prodrop",
         "reason": "Tek özne, pro-drop tutarlı"},
        
        {"id": "IND_PRODROP_002", "text": "Doktor ve hemşire hastayı muayene etti. Reçete yazdı.",
         "label": "AMBIGUOUS", "phenomenon": "prodrop",
         "reason": "İki özne, reçeteyi kim yazdı belirsiz"},
        
        {"id": "IND_PRODROP_003", "text": "Anne ve baba evden çıktı. Arabayı sürdü.",
         "label": "AMBIGUOUS", "phenomenon": "prodrop",
         "reason": "İki özne, sürücü belirsiz"},
        
        {"id": "IND_PRODROP_004", "text": "Mühendis projeyi tamamladı. Müdüre sundu.",
         "label": "CONSISTENT", "phenomenon": "prodrop",
         "reason": "Tek özne, pro-drop açık"},
        
        {"id": "IND_PRODROP_005", "text": "Ahmet ve Mehmet maça gitti. Gol attı.",
         "label": "AMBIGUOUS", "phenomenon": "prodrop",
         "reason": "İki kişi, gol atan belirsiz"},
        
        # ============================================================
        # EDGE CASES - Zor Örnekler
        # ============================================================
        
        {"id": "IND_EDGE_001", "text": "Robot devre dışı kaldı. Sonra tekrar çalıştı.",
         "label": "CONSISTENT", "phenomenon": "state_persistence",
         "reason": "Robot yeniden başlatılabilir, ölüm gibi kalıcı değil"},
        
        {"id": "IND_EDGE_002", "text": "Bilgisayar bozuldu. Format atıldı. Yeniden kuruldu.",
         "label": "CONSISTENT", "phenomenon": "state_persistence",
         "reason": "Teknik arıza tamir edilebilir"},
        
        {"id": "IND_EDGE_003", "text": "Şirket iflas etti. Yeni yatırımcı buldu. Tekrar açıldı.",
         "label": "CONSISTENT", "phenomenon": "state_persistence",
         "reason": "İflas geri döndürülebilir bir durum"},
        
        {"id": "IND_EDGE_004", "text": "Hasta komaya girdi. Ameliyat oldu.",
         "label": "CONSISTENT", "phenomenon": "state_persistence",
         "reason": "Komadaki hastaya ameliyat yapılabilir"},
        
        {"id": "IND_EDGE_005", "text": "Adam öldü sandık. Nefes aldığını gördük.",
         "label": "CONSISTENT", "phenomenon": "state_persistence",
         "reason": "'Sandık' ifadesi kesin ölüm değil"},
    ]
}

if __name__ == "__main__":
    import json
    
    # Save to file
    with open('data/datasets/independent_test.json', 'w', encoding='utf-8') as f:
        json.dump(INDEPENDENT_TEST_SET, f, ensure_ascii=False, indent=2)
    
    print(f"Independent test set created: {len(INDEPENDENT_TEST_SET['examples'])} examples")
    
    # Distribution
    from collections import Counter
    labels = Counter(ex['label'] for ex in INDEPENDENT_TEST_SET['examples'])
    phenomena = Counter(ex['phenomenon'] for ex in INDEPENDENT_TEST_SET['examples'])
    
    print(f"\nLabel distribution: {dict(labels)}")
    print(f"Phenomenon distribution: {dict(phenomena)}")
