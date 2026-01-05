"""
TurkTemp Dataset Generator
==========================
Sistematik olarak dengeli, kaliteli 300+ örnek üretimi
"""

import json
import random
from typing import List, Dict

random.seed(42)

# Turkish names pool
NAMES = ['Ali', 'Ayşe', 'Mehmet', 'Fatma', 'Ahmet', 'Zeynep', 'Mustafa', 'Elif', 
         'Hasan', 'Emine', 'Hüseyin', 'Hatice', 'İbrahim', 'Merve', 'Ömer', 'Selin',
         'Yusuf', 'Deniz', 'Emre', 'Ceren', 'Burak', 'Aslı', 'Kemal', 'Gül']

# ============================================================================
# STATE PERSISTENCE EXAMPLES
# ============================================================================

def generate_state_examples() -> List[Dict]:
    examples = []
    
    # DEATH scenarios - INCONSISTENT
    death_verbs = ['öldü', 'vefat etti', 'hayatını kaybetti', 'can verdi', 'yaşamını yitirdi']
    after_actions = [
        'koştu', 'yürüdü', 'konuştu', 'gülümsedi', 'dans etti',
        'toplantıya katıldı', 'iş yerine gitti', 'alışveriş yaptı',
        'telefon açtı', 'mesaj attı', 'yemek yedi', 'kahve içti',
        'araba kullandı', 'bisiklete bindi', 'kitap okudu'
    ]
    
    for i, (death, action) in enumerate([(d, a) for d in death_verbs for a in after_actions]):
        name = NAMES[i % len(NAMES)]
        examples.append({
            "id": f"STATE_{len(examples)+1:03d}",
            "text": f"{name} {death}. Sonra {action}.",
            "label": "INCONSISTENT",
            "phenomenon": "state_persistence",
            "category": "death",
            "explanation": f"Ölüm kalıcı durumdur. {death} sonrası {action} mümkün değil."
        })
    
    # DEATH scenarios - CONSISTENT (actions before death or by others)
    consistent_death = [
        ("{name} hastaneye kaldırıldı. Ameliyat oldu. Sonra öldü.", "Eylemler ölümden önce"),
        ("{name} öldü. Cenazesi kaldırıldı.", "Başkaları tarafından yapılan eylem"),
        ("{name} vefat etti. Ailesi yas tuttu.", "Başkaları tarafından yapılan eylem"),
        ("{name} hayatını kaybetti. Kitabı ölümünden sonra yayınlandı.", "Postmortem yayın"),
        ("{name} öldüğünde romanı yarım kalmıştı. Oğlu tamamladı.", "Başkası tamamladı"),
        ("{name} kazada öldü. Sigorta şirketi tazminat ödedi.", "Başkaları tarafından"),
        ("Ressam öldükten sonra tabloları açık artırmaya çıktı.", "Eserler satılabilir"),
        ("{name} vefat etmeden önce vasiyetini yazmıştı.", "Ölümden önce"),
    ]
    
    for template, exp in consistent_death:
        name = random.choice(NAMES)
        examples.append({
            "id": f"STATE_{len(examples)+1:03d}",
            "text": template.format(name=name),
            "label": "CONSISTENT",
            "phenomenon": "state_persistence",
            "category": "death",
            "explanation": exp
        })
    
    # RETIREMENT scenarios
    retirement_inconsistent = [
        ("{name} emekli oldu. Ertesi gün mesaiye kaldı.", "Emekli mesaiye kalamaz"),
        ("{name} emekliye ayrıldı. Ofiste toplantı yönetti.", "Emekli iş toplantısı yönetemez"),
        ("{name} işten emekli oldu. Maaş zammı aldı.", "Emekli zam alamaz"),
        ("{name} emekli oldu. Terfi etti.", "Emekli terfi alamaz"),
        ("Müdür emekli oldu. Personeli işe aldı.", "Emekli işe alma yetkisi yok"),
    ]
    
    retirement_consistent = [
        ("{name} emekli oldu. Bahçesiyle ilgilenmeye başladı.", "Hobi yapabilir"),
        ("{name} emekliye ayrıldı. Torunlarıyla vakit geçirdi.", "Aile zamanı"),
        ("{name} emekli olduktan sonra dünya turuna çıktı.", "Seyahat edebilir"),
        ("{name} emekli oldu. Anılarını yazdı.", "Anı yazabilir"),
        ("Emekli öğretmen gönüllü ders verdi.", "Gönüllü çalışabilir"),
    ]
    
    for template, exp in retirement_inconsistent:
        name = random.choice(NAMES)
        examples.append({
            "id": f"STATE_{len(examples)+1:03d}",
            "text": template.format(name=name),
            "label": "INCONSISTENT",
            "phenomenon": "state_persistence",
            "category": "retirement",
            "explanation": exp
        })
    
    for template, exp in retirement_consistent:
        name = random.choice(NAMES)
        examples.append({
            "id": f"STATE_{len(examples)+1:03d}",
            "text": template.format(name=name),
            "label": "CONSISTENT",
            "phenomenon": "state_persistence",
            "category": "retirement",
            "explanation": exp
        })
    
    # GRADUATION scenarios
    graduation_inconsistent = [
        ("{name} mezun oldu. Final sınavına girdi.", "Mezun sınava giremez"),
        ("{name} diplomasını aldı. Vize sınavına çalıştı.", "Mezun vize sınavı olmaz"),
        ("Üniversiteden mezun oldu. Okul kaydını yeniledi.", "Mezun kayıt yenileyemez"),
        ("{name} liseden mezun oldu. Lise ödevini yaptı.", "Mezun ödev yapmaz"),
    ]
    
    graduation_consistent = [
        ("{name} mezun oldu. İş aramaya başladı.", "Normal süreç"),
        ("{name} diplomasını aldı. Yüksek lisansa başvurdu.", "Devam edebilir"),
        ("Mezun olduktan sonra staja başladı.", "Staj yapabilir"),
        ("{name} üniversiteyi bitirdi. Kendi şirketini kurdu.", "İş kurabilir"),
    ]
    
    for template, exp in graduation_inconsistent:
        name = random.choice(NAMES)
        examples.append({
            "id": f"STATE_{len(examples)+1:03d}",
            "text": template.format(name=name),
            "label": "INCONSISTENT",
            "phenomenon": "state_persistence",
            "category": "graduation",
            "explanation": exp
        })
    
    for template, exp in graduation_consistent:
        name = random.choice(NAMES)
        examples.append({
            "id": f"STATE_{len(examples)+1:03d}",
            "text": template.format(name=name),
            "label": "CONSISTENT",
            "phenomenon": "state_persistence",
            "category": "graduation",
            "explanation": exp
        })
    
    # OBJECT STATE CHANGES
    object_inconsistent = [
        ("Arabayı sattı. Ertesi gün arabayla işe gitti.", "Sattığı arabayla gidemez"),
        ("Telefon kırıldı. Onunla arama yaptı.", "Kırık telefonla arama yapılamaz"),
        ("Bilgisayar bozuldu. Mail gönderdi.", "Bozuk bilgisayarla mail gönderilmez"),
        ("Ev yandı. O evde yaşamaya devam etti.", "Yanmış evde yaşanmaz"),
        ("Araba çalındı. Onu parka çekti.", "Çalınmış arabayı kullanamaz"),
        ("Kitap kayboldu. Onu okumaya devam etti.", "Kayıp kitap okunamaz"),
        ("Cüzdan düşürüldü. Ondan para çıkardı.", "Düşürülen cüzdandan para çıkarılamaz"),
    ]
    
    object_consistent = [
        ("Telefon kırıldı. Tamir ettirdi. Kullanmaya devam etti.", "Tamir sonrası kullanılabilir"),
        ("Araba bozuldu. Tamirci düzeltti. Eve döndü.", "Tamir sonrası"),
        ("Ev yandı. Yeniden inşa edildi. Taşındılar.", "Yeniden inşa sonrası"),
        ("Bilgisayar çöktü. Format attı. Tekrar çalıştı.", "Onarım sonrası"),
        ("Eski arabasını sattı. Yeni araba aldı. Onunla gitti.", "Yeni arabayla"),
    ]
    
    for template, exp in object_inconsistent:
        examples.append({
            "id": f"STATE_{len(examples)+1:03d}",
            "text": template,
            "label": "INCONSISTENT",
            "phenomenon": "state_persistence",
            "category": "object_state",
            "explanation": exp
        })
    
    for template, exp in object_consistent:
        examples.append({
            "id": f"STATE_{len(examples)+1:03d}",
            "text": template,
            "label": "CONSISTENT",
            "phenomenon": "state_persistence",
            "category": "object_state",
            "explanation": exp
        })
    
    # TEMPORARY STATES - All consistent
    temporary_states = [
        ("{name} uyudu. Uyandı. Kahvaltı yaptı.", "Uyku geçici"),
        ("{name} hastalandı. İyileşti. İşe döndü.", "Hastalık geçici"),
        ("{name} yoruldu. Dinlendi. Tekrar çalıştı.", "Yorgunluk geçici"),
        ("{name} bayıldı. Ayıldı. Konuşmaya başladı.", "Bayılma geçici"),
        ("{name} sarhoş oldu. Ayıldı. Eve gitti.", "Sarhoşluk geçici"),
        ("Çocuk düştü. Kalktı. Koşmaya devam etti.", "Düşme geçici"),
        ("{name} korktu. Sakinleşti. Devam etti.", "Korku geçici"),
        ("Bebek ağladı. Susturuldu. Uyudu.", "Ağlama geçici"),
        ("{name} üşüdü. Isındı. Rahatladı.", "Üşüme geçici"),
        ("{name} acıktı. Yemek yedi. Doydu.", "Açlık geçici"),
        ("{name} susadı. Su içti. Ferahladı.", "Susuzluk geçici"),
        ("{name} sinirlendi. Sakinleşti. Özür diledi.", "Sinir geçici"),
        ("{name} üzüldü. Teselli buldu. Güldü.", "Üzüntü geçici"),
        ("{name} şaşırdı. Anladı. Kabul etti.", "Şaşkınlık geçici"),
        ("İşçi yorgun düştü. Mola verdi. Devam etti.", "İş yorgunluğu geçici"),
        ("Sporcu sakatlandı. Tedavi gördü. Sahaya döndü.", "Sakatlık geçici"),
    ]
    
    for template, exp in temporary_states:
        name = random.choice(NAMES)
        examples.append({
            "id": f"STATE_{len(examples)+1:03d}",
            "text": template.format(name=name),
            "label": "CONSISTENT",
            "phenomenon": "state_persistence",
            "category": "temporary",
            "explanation": exp
        })
    
    # AMBIGUOUS STATES - Edge cases
    ambiguous_states = [
        ("{name} çok yaşlandı. Maraton koştu.", "Yaşlılık değişken - bazı yaşlılar koşabilir"),
        ("{name} görme engelli oldu. Resim yaptı.", "Görme engelliler farklı tekniklerle resim yapabilir"),
        ("{name} depresyona girdi. Şirket kurdu.", "Depresyonda başarı mümkün olabilir"),
        ("{name} iflas etti. Lüks araba aldı.", "Kredi ile veya yardımla mümkün olabilir"),
        ("Hasta ağır hasta. Ev işleri yaptı.", "Hastalık derecesi belirsiz"),
        ("{name} sakatlığı var. Yüzme yarışı kazandı.", "Paralimpik olabilir"),
        ("{name} işsiz kaldı. Tatile çıktı.", "Birikimle veya borçla mümkün"),
        ("Çocuk çok küçük. Kitap okudu.", "Yaş belirsiz - erken okuyucu olabilir"),
        ("{name} yatağa mahkum. Telefonda konuştu.", "Yataktan telefon kullanılabilir"),
        ("Hasta terminal dönemde. Aile toplantısı yaptı.", "Terminal dönem değişken süreli"),
        ("{name} akli dengesi bozuldu. Sözleşme imzaladı.", "Yasal geçerlilik belirsiz"),
        ("Şirket battı. Yeni personel aldı.", "Batma süreci değişken olabilir"),
        ("{name} köye taşındı. Metroyla işe gitti.", "Köy tanımı belirsiz - yakın köy olabilir"),
        ("Okul kapandı. Öğrenciler sınava girdi.", "Online sınav olabilir"),
        ("{name} emekliye ayrıldı. Tam zamanlı çalıştı.", "Emekli çalışabilir ama tam zaman belirsiz"),
    ]
    
    for template, exp in ambiguous_states:
        name = random.choice(NAMES)
        examples.append({
            "id": f"STATE_{len(examples)+1:03d}",
            "text": template.format(name=name),
            "label": "AMBIGUOUS",
            "phenomenon": "state_persistence",
            "category": "ambiguous_edge",
            "explanation": exp
        })

    # EDGE CASES - Medical
    medical_cases = [
        ("Hastanın kalbi durdu. Doktorlar canlandırdı. Taburcu oldu.", "CONSISTENT", "CPR ile hayata dönüş"),
        ("Hastaya ölüm raporu yazıldı. Cenaze kaldırıldı. Hastaneye geldi.", "INCONSISTENT", "Cenaze kalktıysa kesin ölüm"),
        ("{name} komaya girdi. Ameliyat edildi. Uyandı.", "CONSISTENT", "Komadan çıkılabilir"),
        ("{name} bitkisel hayata girdi. Koşu yarışı kazandı.", "INCONSISTENT", "Bitkisel hayattan koşu mümkün değil"),
        ("Beyin ölümü gerçekleşti. Organları bağışlandı.", "CONSISTENT", "Organ bağışı mümkün"),
        ("{name} ameliyat oldu. Taburcu edildi. İşe başladı.", "CONSISTENT", "Ameliyat sonrası iyileşme"),
        ("{name} felç geçirdi. Fizik tedavi gördü. Yürümeye başladı.", "CONSISTENT", "Rehabilitasyon mümkün"),
        ("{name} kör oldu. Kitap okudu.", "INCONSISTENT", "Kör kitap okuyamaz"),
        ("{name} sağır oldu. Telefonda konuştu.", "AMBIGUOUS", "İşitme cihazı ile mümkün olabilir"),
        ("{name} kolunu kaybetti. İki eliyle yazı yazdı.", "INCONSISTENT", "Tek kol iki el kullanamaz"),
        ("Hasta yoğun bakıma alındı. Maratona katıldı.", "INCONSISTENT", "Yoğun bakım hastası koşamaz"),
        ("{name} narkozdan uyandı. Eve yürüyerek gitti.", "CONSISTENT", "Narkoz geçici"),
    ]
    
    for template, label, exp in medical_cases:
        name = random.choice(NAMES)
        examples.append({
            "id": f"STATE_{len(examples)+1:03d}",
            "text": template.format(name=name),
            "label": label,
            "phenomenon": "state_persistence",
            "category": "medical",
            "explanation": exp
        })
    
    # DIVORCE scenarios
    divorce_cases = [
        ("Çift boşandı. Evlilik yıldönümlerini kutladılar.", "INCONSISTENT", "Boşanmış çift kutlamaz"),
        ("Çift boşandı. Çocuklarını paylaştılar.", "CONSISTENT", "Boşanma sonrası velayet"),
        ("{name} eşinden boşandı. Tekrar evlendi.", "CONSISTENT", "Yeniden evlenebilir"),
        ("Boşandıktan sonra aynı evde yaşamaya devam ettiler.", "AMBIGUOUS", "Zor ama mümkün olabilir"),
        ("{name} boşandı. Eski eşiyle balayına çıktı.", "INCONSISTENT", "Boşanmışlar balayına çıkmaz"),
        ("Çift boşandı. Nafaka ödemeye başladı.", "CONSISTENT", "Nafaka normal"),
        ("{name} eşinden ayrıldı. Nikah tazeledi.", "INCONSISTENT", "Ayrılan nikah tazeleyemez"),
        ("Boşandılar. Çocukları için görüştüler.", "CONSISTENT", "Çocuk görüşmesi normal"),
    ]
    
    for template, label, exp in divorce_cases:
        name = random.choice(NAMES)
        examples.append({
            "id": f"STATE_{len(examples)+1:03d}",
            "text": template.format(name=name),
            "label": label,
            "phenomenon": "state_persistence",
            "category": "divorce",
            "explanation": exp
        })
    
    return examples

# ============================================================================
# EVIDENTIAL EXAMPLES
# ============================================================================

def generate_evidential_examples() -> List[Dict]:
    examples = []
    
    # Same verb different tense - INCONSISTENT
    verbs_di_mis = [
        ('geldi', 'gelmiş', 'gelmek'),
        ('gitti', 'gitmiş', 'gitmek'),
        ('yaptı', 'yapmış', 'yapmak'),
        ('aldı', 'almış', 'almak'),
        ('verdi', 'vermiş', 'vermek'),
        ('söyledi', 'söylemiş', 'söylemek'),
        ('gördü', 'görmüş', 'görmek'),
        ('duydu', 'duymuş', 'duymak'),
        ('baktı', 'bakmış', 'bakmak'),
        ('okudu', 'okumuş', 'okumak'),
        ('yazdı', 'yazmış', 'yazmak'),
        ('konuştu', 'konuşmuş', 'konuşmak'),
        ('anladı', 'anlamış', 'anlamak'),
        ('düştü', 'düşmüş', 'düşmek'),
        ('kalktı', 'kalkmış', 'kalkmak'),
        ('oturdu', 'oturmuş', 'oturmak'),
        ('koştu', 'koşmuş', 'koşmak'),
        ('yürüdü', 'yürümüş', 'yürümek'),
        ('uyudu', 'uyumuş', 'uyumak'),
        ('öldü', 'ölmüş', 'ölmek'),
    ]
    
    for di, mis, verb in verbs_di_mis:
        name = random.choice(NAMES)
        examples.append({
            "id": f"EVID_{len(examples)+1:03d}",
            "text": f"{name} {di}. {mis.capitalize()}.",
            "label": "INCONSISTENT",
            "phenomenon": "evidential",
            "category": "same_verb_diff_tense",
            "explanation": f"Aynı olay ({verb}) hem kesin (-DI) hem duyum (-mIş) kipinde olamaz"
        })
    
    # First person + evidential - INCONSISTENT
    first_person_cases = [
        ("Ben gördüm. {name} gelmiş.", "1. şahıs tanıklık + duyum çelişir"),
        ("Kendi gözümle izledim. Maç bitmiş.", "Tanıklık + duyum"),
        ("Ben oradaydım. Kaza olmuş.", "1. şahıs + duyum"),
        ("Duydum sesini. {name} çağırmış.", "Duydum (kesin) + -mış"),
        ("Hissettim depremi. Deprem olmuş.", "1. şahıs deneyim + duyum"),
        ("Ben söyledim. Söylemiş biri.", "1. şahıs + 3. şahıs duyum"),
        ("Tattım yemeği. Güzel olmuş.", "Tattım (kesin) + -mış çelişki"),
        ("Dokundum. Sıcakmış.", "Dokundum (kesin) + -mış çelişki"),
        ("Ben okudum kitabı. Güzel kitapmış.", "Okudum + -mış çelişki"),
        ("Ben tanıştım onunla. İyi biriymiş.", "Tanıştım + -mış çelişki"),
        ("Ben yedim o yemeği. Acı mıymış?", "Yedim + -mış çelişki"),
        ("Bizzat katıldım. Toplantı verimliymiş.", "Katıldım + -mış çelişki"),
        ("Ben aldım paketi. Ağırmış.", "Aldım + -mış çelişki"),
        ("Kendim yazdım. Uzunmuş metin.", "Yazdım + -mış çelişki"),
    ]
    
    for template, exp in first_person_cases:
        name = random.choice(NAMES)
        examples.append({
            "id": f"EVID_{len(examples)+1:03d}",
            "text": template.format(name=name),
            "label": "INCONSISTENT",
            "phenomenon": "evidential",
            "category": "first_person_evidential",
            "explanation": exp
        })
    
    # All evidential - CONSISTENT
    all_evidential = [
        ("{name} gelmiş. {name2} de gelmiş.", "Her ikisi de duyum"),
        ("Toplantı olmuş. Herkes katılmış.", "Tutarlı duyum"),
        ("Patron sinirlenmiş. Çalışanları azarlamış.", "Tutarlı duyum"),
        ("Yağmur yağmış. Sokaklar ıslanmış.", "Tutarlı duyum"),
        ("Çocuk düşmüş. Ağlamış.", "Tutarlı duyum"),
        ("Hırsız girmiş. Değerli eşyaları almış.", "Tutarlı duyum"),
        ("Yangın çıkmış. İtfaiye gelmiş.", "Tutarlı duyum"),
        ("Kaza olmuş. Ambulans çağrılmış.", "Tutarlı duyum"),
        ("Deprem olmuş. Binalar yıkılmış.", "Tutarlı duyum"),
        ("Sel basmış. Köyler zarar görmüş.", "Tutarlı duyum"),
        ("{name} kazanmış. Çok sevinmiş.", "Tutarlı duyum"),
        ("Seçim bitmiş. Sonuçlar açıklanmış.", "Tutarlı duyum"),
        ("Okul tatil olmuş. Çocuklar gitmiş.", "Tutarlı duyum"),
        ("Dükkan kapanmış. Müşteriler dağılmış.", "Tutarlı duyum"),
        ("Tren kalkmış. Yolcular binmiş.", "Tutarlı duyum"),
    ]
    
    for template, exp in all_evidential:
        name = random.choice(NAMES)
        name2 = random.choice([n for n in NAMES if n != name])
        examples.append({
            "id": f"EVID_{len(examples)+1:03d}",
            "text": template.format(name=name, name2=name2),
            "label": "CONSISTENT",
            "phenomenon": "evidential",
            "category": "all_evidential",
            "explanation": exp
        })
    
    # All definite past - CONSISTENT
    all_definite = [
        ("{name} geldi. {name2} de geldi.", "Her ikisi de kesin geçmiş"),
        ("Toplantı başladı. Müdür konuştu.", "Tutarlı kesin"),
        ("Çan çaldı. Öğrenciler çıktı.", "Tutarlı kesin"),
        ("Güneş battı. Hava karardı.", "Tutarlı kesin"),
        ("Kapı açıldı. {name} içeri girdi.", "Tutarlı kesin"),
        ("Film bitti. Seyirciler alkışladı.", "Tutarlı kesin"),
        ("Maç başladı. Takımlar sahaya çıktı.", "Tutarlı kesin"),
        ("Ders bitti. Öğretmen sınıftan çıktı.", "Tutarlı kesin"),
        ("Alarm çaldı. Herkes uyandı.", "Tutarlı kesin"),
        ("Otobüs geldi. Yolcular bindi.", "Tutarlı kesin"),
        ("Telefon çaldı. {name} açtı.", "Tutarlı kesin"),
        ("Yemek pişti. Aile sofraya oturdu.", "Tutarlı kesin"),
        ("Sınav bitti. Öğrenciler not bekledi.", "Tutarlı kesin"),
        ("Mağaza açıldı. Müşteriler girdi.", "Tutarlı kesin"),
        ("Uçak indi. Yolcular indi.", "Tutarlı kesin"),
    ]
    
    for template, exp in all_definite:
        name = random.choice(NAMES)
        name2 = random.choice([n for n in NAMES if n != name])
        examples.append({
            "id": f"EVID_{len(examples)+1:03d}",
            "text": template.format(name=name, name2=name2),
            "label": "CONSISTENT",
            "phenomenon": "evidential",
            "category": "all_definite",
            "explanation": exp
        })
    
    # Mixed with different subjects - AMBIGUOUS
    mixed_subjects = [
        ("{name} geldi. {name2} gitmiş.", "Farklı özneler, farklı bilgi kaynağı olabilir"),
        ("Ben gördüm {name}'i. {name2} de gelmiş.", "Farklı kişiler hakkında"),
        ("{name} konuştu. Başkaları da konuşmuş.", "Belirsiz"),
        ("Müdür açıkladı. Çalışanlar duymuş.", "Farklı perspektifler"),
        ("{name} anlattı. Diğerleri bilmiyormuş.", "Farklı bilgi düzeyleri"),
        ("{name} yaptı işi. {name2} yapamamış.", "Farklı özneler"),
        ("Öğretmen anlattı. Öğrenciler anlamışlar mı?", "Belirsiz"),
        ("{name} kazandı. {name2} kaybetmiş mi?", "Soru belirsizlik"),
        ("Hakem düdük çaldı. Faul olmuş mu?", "Belirsiz durum"),
        ("Müşteri şikayet etti. Hizmet kötüymüş.", "Aktarım belirsizliği"),
    ]
    
    for template, exp in mixed_subjects:
        name = random.choice(NAMES)
        name2 = random.choice([n for n in NAMES if n != name])
        examples.append({
            "id": f"EVID_{len(examples)+1:03d}",
            "text": template.format(name=name, name2=name2),
            "label": "AMBIGUOUS",
            "phenomenon": "evidential",
            "category": "mixed_subjects",
            "explanation": exp
        })
    
    # Reported speech - CONSISTENT
    reported_speech = [
        ("Anneannem anlattı, eskiden burası tarla imiş.", "3. şahıs anlatımı + duyum tutarlı"),
        ("Dedeme sordum, gençliğinde asker olmuş.", "Dolaylı aktarım"),
        ("Haberlerde söylediler, deprem olmuş.", "Haber kaynağı + duyum"),
        ("Komşular dedi, gece gürültü olmuş.", "Aktarım + duyum"),
        ("{name} anlattı, eski günler zormuş.", "Anlatı + duyum"),
        ("Kitapta yazıyordu, savaş uzun sürmüş.", "Yazılı kaynak + duyum"),
        ("Öğretmen söyledi, sınav ertelenmiş.", "Aktarım + duyum"),
        ("Doktor dedi, ameliyat gerekmiş.", "Uzman aktarımı + duyum"),
        ("Radyoda duyduk, okullar tatil olmuş.", "Medya + duyum"),
        ("Arkadaşım söyledi, {name} ayrılmış işten.", "Dedikodu + duyum"),
        ("Gazete yazdı, faizler artmış.", "Basın + duyum"),
        ("Baba anlattı, büyükanne çok güzelmiş gençken.", "Aile aktarımı + duyum"),
    ]
    
    for template, exp in reported_speech:
        name = random.choice(NAMES)
        examples.append({
            "id": f"EVID_{len(examples)+1:03d}",
            "text": template.format(name=name),
            "label": "CONSISTENT",
            "phenomenon": "evidential",
            "category": "reported_speech",
            "explanation": exp
        })
    
    # Inference cases - CONSISTENT  
    inference_cases = [
        ("Yerler ıslak. Yağmur yağmış.", "Çıkarım + duyum tutarlı"),
        ("Bardak kırık. Düşürmüş biri.", "Kanıt + çıkarım"),
        ("Kapı açık. Biri girmiş.", "Gözlem + çıkarım"),
        ("Yemek bitmiş. {name} yemiş.", "Sonuç + çıkarım"),
        ("Işıklar açık. Evde biri varmış.", "Gözlem + çıkarım"),
        ("Ayak izleri var. Biri geçmiş buradan.", "İz + çıkarım"),
        ("Koltuk sıcak. Biri oturmuş.", "Kanıt + çıkarım"),
        ("Tabak boş. Yemiş hepsini.", "Sonuç + çıkarım"),
        ("Araba ıslak. Yıkanmış galiba.", "Gözlem + çıkarım"),
        ("Çanta açık. Birisi karıştırmış.", "Gözlem + çıkarım"),
    ]
    
    for template, exp in inference_cases:
        name = random.choice(NAMES)
        examples.append({
            "id": f"EVID_{len(examples)+1:03d}",
            "text": template.format(name=name),
            "label": "CONSISTENT",
            "phenomenon": "evidential",
            "category": "inference",
            "explanation": exp
        })
    
    return examples

# ============================================================================
# PRODROP EXAMPLES
# ============================================================================

def generate_prodrop_examples() -> List[Dict]:
    examples = []
    
    # Single subject - CONSISTENT
    single_subject_actions = [
        ('parkta koştu', 'dinlendi'),
        ('eve geldi', 'yemek yaptı'),
        ('işe gitti', 'çalıştı'),
        ('uyandı', 'kahvaltı etti'),
        ('kitap aldı', 'okudu'),
        ('telefon açtı', 'konuştu'),
        ('dışarı çıktı', 'yürüyüş yaptı'),
        ('markete gitti', 'alışveriş yaptı'),
        ('okula gitti', 'ders çalıştı'),
        ('sinemaya gitti', 'film izledi'),
        ('kahvaltı yaptı', 'işe gitti'),
        ('eve döndü', 'duş aldı'),
        ('mektubu yazdı', 'postaladı'),
        ('yemeği pişirdi', 'servis etti'),
        ('arabaya bindi', 'çalıştırdı'),
        ('odaya girdi', 'kapıyı kapattı'),
        ('parayı aldı', 'bankaya yatırdı'),
        ('formu doldurdu', 'teslim etti'),
        ('haberleri izledi', 'yatağa gitti'),
        ('müziği açtı', 'dans etti'),
    ]
    
    for action1, action2 in single_subject_actions:
        name = random.choice(NAMES)
        examples.append({
            "id": f"PRODROP_{len(examples)+1:03d}",
            "text": f"{name} {action1}. Sonra {action2}.",
            "label": "CONSISTENT",
            "phenomenon": "prodrop",
            "category": "single_subject",
            "explanation": f"Tek özne ({name}), pro-drop tutarlı"
        })
    
    # Multiple subjects - AMBIGUOUS
    multi_subject_templates = [
        ("{name1} ve {name2} geldi. Gitti.", "Kim gitti?"),
        ("{name1} ile {name2} kavga etti. Hastaneye kaldırıldı.", "Kim kaldırıldı?"),
        ("{name1} ve {name2} yarıştı. Kazandı.", "Kim kazandı?"),
        ("{name1} ile {name2} tartıştı. Özür diledi.", "Kim özür diledi?"),
        ("Anne ve baba evden çıktı. Arabayı sürdü.", "Kim sürdü?"),
        ("Karı koca boşandı. Evi aldı.", "Kim aldı?"),
        ("Müdür ve müdür yardımcısı toplantıya girmedi. Kovuldu.", "Kim kovuldu?"),
        ("{name1} ve {name2} işe başladı. Terfi etti.", "Kim terfi etti?"),
        ("Doktor ve hemşire hastayı muayene etti. Reçete yazdı.", "Kim yazdı?"),
        ("Öğretmen ve öğrenci konuştu. Ağladı.", "Kim ağladı?"),
        ("{name1} ile {name2} tanıştı. Aşık oldu.", "Kim aşık oldu?"),
        ("Polis ve şüpheli karşılaştı. Kaçtı.", "Kim kaçtı?"),
        ("{name1} ve {name2} sinemaya gitti. Bilet aldı.", "Kim aldı?"),
        ("Avukat ve müvekkil görüştü. Sözleşme imzaladı.", "Kim imzaladı?"),
        ("{name1} ile {name2} buluştu. Hesabı ödedi.", "Kim ödedi?"),
        ("Satıcı ve alıcı pazarlık etti. İndirim yaptı.", "Kim yaptı?"),
        ("{name1} ve {name2} koşuya çıktı. Düştü.", "Kim düştü?"),
        ("Kaptan ve yardımcısı tartıştı. İstifa etti.", "Kim istifa etti?"),
        ("Anne ve kız alışverişe çıktı. Kartı kullandı.", "Kim kullandı?"),
        ("Baba ve oğul maça gitti. Gol attı.", "Kim attı?"),
    ]
    
    for template, exp in multi_subject_templates:
        name1 = random.choice(NAMES)
        name2 = random.choice([n for n in NAMES if n != name1])
        examples.append({
            "id": f"PRODROP_{len(examples)+1:03d}",
            "text": template.format(name1=name1, name2=name2),
            "label": "AMBIGUOUS",
            "phenomenon": "prodrop",
            "category": "multi_subject_ambiguous",
            "explanation": exp
        })
    
    # Multiple subjects but clear - CONSISTENT
    clear_multi = [
        ("{name1} ve {name2} geldi. İkisi de oturdu.", "İkisi de açık"),
        ("{name1} ile {name2} çalıştı. Birlikte eve gittiler.", "Birlikte açık"),
        ("Anne ve baba geldi. Her ikisi de yorgundu.", "Her ikisi açık"),
        ("{name1} ve {name2} koştu. Aynı anda bitirdiler.", "Aynı anda açık"),
        ("{name1} ve {name2} yemek yedi. İkisi de doydu.", "İkisi de açık"),
        ("Kardeşler oyun oynadı. Hepsi eğlendi.", "Hepsi açık"),
        ("{name1} ve {name2} tartıştı. Sonunda ikisi de susut.", "İkisi de açık"),
        ("Arkadaşlar buluştu. Hep birlikte yürüyüşe çıktılar.", "Birlikte açık"),
        ("{name1} ile {name2} sınava girdi. İkisi de başarılı oldu.", "İkisi de açık"),
        ("Çift evlendi. Beraber tatile gittiler.", "Beraber açık"),
    ]
    
    for template, exp in clear_multi:
        name1 = random.choice(NAMES)
        name2 = random.choice([n for n in NAMES if n != name1])
        examples.append({
            "id": f"PRODROP_{len(examples)+1:03d}",
            "text": template.format(name1=name1, name2=name2),
            "label": "CONSISTENT",
            "phenomenon": "prodrop",
            "category": "multi_subject_clear",
            "explanation": exp
        })
    
    # Subject change with explicit marker - CONSISTENT
    explicit_change = [
        ("{name1} geldi. {name2} gitti.", "Özneler açık"),
        ("{name1} konuştu. Ardından {name2} cevap verdi.", "Açık geçiş"),
        ("{name1} sordu. {name2} yanıtladı.", "Açık özneler"),
        ("Patron bağırdı. Çalışan sustı.", "Farklı özneler açık"),
        ("Öğretmen anlattı. Öğrenciler dinledi.", "Açık"),
        ("{name1} yemeği hazırladı. {name2} masayı kurdu.", "Açık özneler"),
        ("Anne çağırdı. Çocuklar geldi.", "Açık özneler"),
        ("{name1} düştü. {name2} yardım etti.", "Açık geçiş"),
        ("Hakem düdük çaldı. Oyuncular durdu.", "Farklı özneler açık"),
        ("Müdür kapıyı açtı. Müşteri içeri girdi.", "Açık"),
        ("{name1} fıkra anlattı. {name2} kahkaha attı.", "Açık özneler"),
        ("Şef sipariş aldı. Garson servis yaptı.", "Farklı özneler açık"),
    ]
    
    for template, exp in explicit_change:
        name1 = random.choice(NAMES)
        name2 = random.choice([n for n in NAMES if n != name1])
        examples.append({
            "id": f"PRODROP_{len(examples)+1:03d}",
            "text": template.format(name1=name1, name2=name2),
            "label": "CONSISTENT",
            "phenomenon": "prodrop",
            "category": "explicit_subject",
            "explanation": exp
        })
    
    # Long chains - test
    long_chains = [
        ("{name} uyandı. Kalktı. Yıkandı. Giyindi. Kahvaltı etti. İşe gitti.", "CONSISTENT", "Tek özne, uzun zincir"),
        ("{name1} ve {name2} buluştu. Konuştu. Kahve içti. Ayrıldı.", "AMBIGUOUS", "İki özne, belirsiz zincir"),
        ("{name} eve geldi. Oturdu. Televizyon açtı. Yemek söyledi. Yedi.", "CONSISTENT", "Tek özne zinciri"),
        ("{name1} ile {name2} yürüyüşe çıktı. Koştu. Düştü. Kalktı.", "AMBIGUOUS", "İki özne, belirsiz"),
        ("{name} sabah uyandı. Kahvaltı etti. Duş aldı. Giyindi. Evden çıktı. Otobüse bindi. İşe vardı.", "CONSISTENT", "Uzun tek özne"),
        ("Çocuklar uyandı. Kahvaltı ettiler. Okula gittiler. Ders gördüler.", "CONSISTENT", "Çoğul özne tutarlı"),
        ("{name1} ve {name2} maça gitti. Bağırdı. Tezahürat yaptı. Sevinçten ağladı.", "AMBIGUOUS", "İki özne belirsiz"),
        ("{name} pazara gitti. Meyve aldı. Sebze aldı. Eve döndü. Yemek yaptı.", "CONSISTENT", "Tek özne zincir"),
    ]
    
    for template, label, exp in long_chains:
        name1 = random.choice(NAMES)
        name2 = random.choice([n for n in NAMES if n != name1])
        examples.append({
            "id": f"PRODROP_{len(examples)+1:03d}",
            "text": template.format(name=name1, name1=name1, name2=name2),
            "label": label,
            "phenomenon": "prodrop",
            "category": "long_chain",
            "explanation": exp
        })
    
    return examples

# ============================================================================
# MAIN GENERATOR
# ============================================================================

def generate_turktemp():
    """Generate complete TurkTemp dataset"""
    
    all_examples = []
    
    # Generate each phenomenon
    state_examples = generate_state_examples()
    evidential_examples = generate_evidential_examples()
    prodrop_examples = generate_prodrop_examples()
    
    all_examples.extend(state_examples)
    all_examples.extend(evidential_examples)
    all_examples.extend(prodrop_examples)
    
    # Shuffle
    random.shuffle(all_examples)
    
    # Re-number IDs
    for i, ex in enumerate(all_examples):
        phenomenon = ex['phenomenon']
        prefix = {'state_persistence': 'STATE', 'evidential': 'EVID', 'prodrop': 'PRODROP'}[phenomenon]
        # Keep original prefix but update number
    
    # Create dataset
    dataset = {
        "metadata": {
            "dataset_name": "TurkTemp - Turkish Temporal Consistency Benchmark",
            "version": "2.0",
            "description": "Comprehensive benchmark for evaluating temporal consistency in Turkish text",
            "total_samples": len(all_examples),
            "phenomena": ["state_persistence", "evidential", "prodrop"],
            "labels": ["CONSISTENT", "INCONSISTENT", "AMBIGUOUS"],
            "created": "2026-01-05",
            "language": "Turkish"
        },
        "phenomena_definitions": {
            "state_persistence": {
                "description": "Kalıcı durumlar (ölüm, emeklilik) sonraki eylemleri kısıtlar",
                "examples": ["Ölü biri yürüyemez", "Emekli terfi alamaz"]
            },
            "evidential": {
                "description": "Türkçe -mIş (duyum) ve -DI (kesin) kipleri arasındaki tutarlılık",
                "examples": ["-mIş duyum bildiri", "-DI doğrudan tanıklık"]
            },
            "prodrop": {
                "description": "Özne düşürüldüğünde belirsizlik oluşabilir",
                "examples": ["Ali ve Ayşe geldi. Gitti. -> Kim gitti?"]
            }
        },
        "test_cases": all_examples
    }
    
    return dataset

if __name__ == "__main__":
    from collections import Counter
    
    print("="*70)
    print("TurkTemp Dataset Generator v2.0")
    print("="*70)
    
    dataset = generate_turktemp()
    
    # Statistics
    examples = dataset['test_cases']
    
    print(f"\nTotal examples: {len(examples)}")
    
    # By phenomenon
    phenomena_dist = Counter(ex['phenomenon'] for ex in examples)
    print(f"\nBy phenomenon:")
    for p, c in phenomena_dist.items():
        print(f"  {p}: {c}")
    
    # By label
    label_dist = Counter(ex['label'] for ex in examples)
    print(f"\nBy label:")
    for l, c in label_dist.items():
        print(f"  {l}: {c}")
    
    # By category
    print(f"\nBy category:")
    category_dist = Counter(ex.get('category', 'unknown') for ex in examples)
    for cat, c in sorted(category_dist.items()):
        print(f"  {cat}: {c}")
    
    # Save
    with open('data/datasets/turktemp_v2.json', 'w', encoding='utf-8') as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)
    
    print(f"\nDataset saved to data/datasets/turktemp_v2.json")
    
    # Show some examples
    print("\n" + "="*70)
    print("Sample Examples:")
    print("="*70)
    
    for ex in examples[:10]:
        print(f"\n[{ex['id']}] {ex['phenomenon']} / {ex.get('category', '-')}")
        print(f"  Text: {ex['text']}")
        print(f"  Label: {ex['label']}")
        print(f"  Explanation: {ex['explanation']}")
