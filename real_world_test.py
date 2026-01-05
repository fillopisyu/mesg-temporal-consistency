"""
GERÇEK BAĞIMSIZ TEST - Farklı Pattern'lar
==========================================
TurkTemp'teki basit yapılardan TAMAMEN FARKLI örnekler.
Haber, sosyal medya, günlük konuşma tarzında.
"""

REAL_WORLD_TEST = [
    # ============================================================
    # HABER TARZI - Karmaşık cümleler, dolaylı anlatım
    # ============================================================
    {
        "id": "REAL_001",
        "text": "Sanatçı geçen yıl hayatını kaybetmişti. Bugün yeni albümü piyasaya çıktı.",
        "label": "CONSISTENT",  # Albüm ölümden önce kaydedilmiş olabilir!
        "note": "Dikkat: Albüm postmortem yayınlanabilir"
    },
    {
        "id": "REAL_002",
        "text": "Yazar vefat ettiğinde romanı yarım kalmıştı. Oğlu tamamladı, kitap çıktı.",
        "label": "CONSISTENT",
        "note": "Başkası tamamlayabilir"
    },
    {
        "id": "REAL_003",
        "text": "Ünlü ressam öldükten sonra tabloları açık artırmaya çıktı. Milyonlara satıldı.",
        "label": "CONSISTENT",
        "note": "Eserler sahibi ölse de satılabilir"
    },
    
    # Gerçekten tutarsız olanlar
    {
        "id": "REAL_004",
        "text": "Adam kalp krizinden öldü. Ertesi gün gazetecilere röportaj verdi.",
        "label": "INCONSISTENT",
        "note": "Ölü röportaj veremez"
    },
    {
        "id": "REAL_005",
        "text": "Pilot uçak kazasında hayatını kaybetti. Sonraki hafta yeni uçuş rekoru kırdı.",
        "label": "INCONSISTENT",
        "note": "Ölü pilot rekor kıramaz"
    },
    
    # ============================================================
    # SOSYAL MEDYA TARZI - Informal, kısa
    # ============================================================
    {
        "id": "REAL_006",
        "text": "Arabayı sattım ya, bugün benzin aldım arabaya lol",
        "label": "INCONSISTENT",
        "note": "Sattığı arabaya benzin alamaz"
    },
    {
        "id": "REAL_007",
        "text": "İşimi bırakmıştım, şu an başka bir şirkette çalışıyorum",
        "label": "CONSISTENT",
        "note": "Bir işi bırakıp başka iş tutarli"
    },
    {
        "id": "REAL_008",
        "text": "Telefonu düşürdüm kırıldı. Şu an ondan yazıyorum.",
        "label": "INCONSISTENT",
        "note": "Kırık telefondan yazamaz"
    },
    {
        "id": "REAL_009",
        "text": "Telefonu düşürdüm kırıldı. Tamir ettirdim şimdi çalışıyor.",
        "label": "CONSISTENT",
        "note": "Tamir edilmiş = çalışır"
    },
    
    # ============================================================
    # BELİRSİZLİK - Gerçek dünya ambiguity
    # ============================================================
    {
        "id": "REAL_010",
        "text": "Ali ile Veli kavga etti. Hastaneye kaldırıldı.",
        "label": "AMBIGUOUS",
        "note": "Hangisi hastaneye kaldırıldı?"
    },
    {
        "id": "REAL_011",
        "text": "Karı koca boşandı. Çocuğu aldı gitti.",
        "label": "AMBIGUOUS",
        "note": "Kim aldı çocuğu?"
    },
    {
        "id": "REAL_012",
        "text": "Müdür ve müdür yardımcısı toplantıya girmedi. Kovuldu.",
        "label": "AMBIGUOUS",
        "note": "Kim kovuldu?"
    },
    
    # ============================================================
    # EVIDENTIAL - Farklı yapılar
    # ============================================================
    {
        "id": "REAL_013",
        "text": "Deprem olmuş diyorlar. Ben de hissettim sarsıntıyı.",
        "label": "INCONSISTENT",
        "note": "Hissettim (1.şahıs kesin) + olmuş (duyum) çelişir"
    },
    {
        "id": "REAL_014",
        "text": "Mağaza kapanmış, işte yazıyor kapıda.",
        "label": "CONSISTENT",
        "note": "Duyum + gözlemle doğrulama"
    },
    {
        "id": "REAL_015",
        "text": "Hava çok soğumuş bugün. Dışarı çıkınca dondum.",
        "label": "INCONSISTENT",
        "note": "Dondum (1.şahıs) + soğumuş (duyum) - deneyimlediysen duyum olmaz"
    },
    {
        "id": "REAL_016",
        "text": "Anneannem anlattı, eskiden burası tarla imiş.",
        "label": "CONSISTENT",
        "note": "3.şahıs anlatımı + duyum kipi tutarlı"
    },
    
    # ============================================================
    # EDGE CASE - Zor/Tartışmalı
    # ============================================================
    {
        "id": "REAL_017",
        "text": "Şirket battı. Yeni yatırımcı geldi kurtardı.",
        "label": "CONSISTENT",
        "note": "Şirket batsa da kurtarılabilir"
    },
    {
        "id": "REAL_018",
        "text": "Proje iptal edildi. Geliştirmeye devam ediyoruz.",
        "label": "INCONSISTENT",
        "note": "İptal edilen projeye devam edilemez"
    },
    {
        "id": "REAL_019",
        "text": "Dükkan yandı kül oldu. Şimdi orada oturuyorlar.",
        "label": "INCONSISTENT",
        "note": "Yanmış dükanda oturulamaz"
    },
    {
        "id": "REAL_020",
        "text": "Ev yandı, yeniden inşa edildi. Şimdi orada yaşıyorlar.",
        "label": "CONSISTENT",
        "note": "Yeniden inşa = yaşanabilir"
    },
    
    # ============================================================
    # ZAMAN SIRASIZ ANLATIM
    # ============================================================
    {
        "id": "REAL_021",
        "text": "Dün evlendiler. Geçen ay tanışmışlardı.",
        "label": "CONSISTENT",
        "note": "Flashback, kronoloji ters ama tutarlı"
    },
    {
        "id": "REAL_022",
        "text": "Mezun oldu üniversiteden. Liseyi bitirmemişti aslında.",
        "label": "INCONSISTENT",
        "note": "Lise bitirmeden üniversite mezunu olamaz"
    },
    
    # ============================================================
    # MEDIKAL/TEKNİK
    # ============================================================
    {
        "id": "REAL_023",
        "text": "Hastanın kalbi durdu. Doktorlar canlandırdı. Eve gönderildi.",
        "label": "CONSISTENT",
        "note": "CPR ile kalp tekrar çalışabilir"
    },
    {
        "id": "REAL_024",
        "text": "Hastaya ölüm raporu yazıldı. Cenaze kaldırıldı. Sonra tekrar hastaneye yatırıldı.",
        "label": "INCONSISTENT",
        "note": "Cenaze kaldırılmış = kesin ölüm"
    },
    {
        "id": "REAL_025",
        "text": "Bilgisayar virüs kaptı çöktü. Biraz sonra mail attı.",
        "label": "INCONSISTENT",
        "note": "Çökmüş bilgisayar mail atamaz"
    },
]

if __name__ == "__main__":
    import json
    import os
    
    os.environ['OPENROUTER_API_KEY'] = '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'
    
    print("="*70)
    print("GERÇEK DÜNYA TEST SETİ - Pattern Farklılığı ile")
    print("="*70)
    
    # Stats
    from collections import Counter
    labels = Counter(ex['label'] for ex in REAL_WORLD_TEST)
    print(f"\nToplam: {len(REAL_WORLD_TEST)} örnek")
    print(f"Dağılım: {dict(labels)}")
    
    # Load checkers
    print("\nModel yükleniyor...")
    from src.constraints.semantic_checker import SemanticCompatibilityChecker
    from src.constraints.evidential_checker import check_evidential
    
    state_checker = SemanticCompatibilityChecker(use_llm_coref=False)
    print("Model yüklendi!")
    
    # Evaluate
    print("\n" + "-"*70)
    print("TEST SONUÇLARI")
    print("-"*70)
    
    results = []
    for ex in REAL_WORLD_TEST:
        text = ex['text']
        expected = ex['label']
        
        # STATE check
        violations = state_checker.check_text(text)
        state_result = 'INCONSISTENT' if violations else 'CONSISTENT'
        
        # EVIDENTIAL check
        evid_result = check_evidential(text)
        
        # Combined prediction
        if state_result == 'INCONSISTENT':
            predicted = 'INCONSISTENT'
        elif evid_result.label == 'INCONSISTENT':
            predicted = 'INCONSISTENT'
        elif evid_result.label == 'AMBIGUOUS':
            predicted = 'AMBIGUOUS'
        else:
            # Check for ambiguity (multiple subjects)
            if ' ve ' in text.lower() or ' ile ' in text.lower():
                sentences = text.split('.')
                if len(sentences) >= 2:
                    # Very simple prodrop check
                    predicted = 'CONSISTENT'  # Default
                else:
                    predicted = 'CONSISTENT'
            else:
                predicted = 'CONSISTENT'
        
        correct = (predicted == expected)
        results.append({
            'id': ex['id'],
            'text': text,
            'expected': expected,
            'predicted': predicted,
            'correct': correct,
            'note': ex['note']
        })
        
        status = "OK" if correct else "FAIL"
        print(f"[{status:4}] {ex['id']}: {expected:12} -> {predicted:12} | {text[:50]}...")
    
    # Summary
    correct_count = sum(r['correct'] for r in results)
    total = len(results)
    accuracy = correct_count / total * 100
    
    print("\n" + "="*70)
    print(f"SONUÇ: {accuracy:.1f}% ({correct_count}/{total})")
    print("="*70)
    
    # Per label
    print("\nLabel bazında:")
    for label in ['CONSISTENT', 'INCONSISTENT', 'AMBIGUOUS']:
        label_results = [r for r in results if r['expected'] == label]
        if label_results:
            lc = sum(r['correct'] for r in label_results)
            lt = len(label_results)
            print(f"  {label:15}: {lc}/{lt} = {lc/lt*100:.1f}%")
    
    # Errors
    errors = [r for r in results if not r['correct']]
    if errors:
        print(f"\nHATALAR ({len(errors)}):")
        print("-"*50)
        for e in errors:
            print(f"{e['id']}: {e['text']}")
            print(f"  Beklenen: {e['expected']} | Tahmin: {e['predicted']}")
            print(f"  Not: {e['note']}")
            print()
