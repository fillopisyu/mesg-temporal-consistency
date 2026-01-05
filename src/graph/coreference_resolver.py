"""
Coreference Resolution - Türkçe Zamir ve Gizli Özne Çözümleme

Türkçe'de özneler sıkça düşürülür:
"Ali eve geldi. Yorgundu. Uyudu."
→ 3 cümlede de özne "Ali" ama sadece 1 kez yazılmış!

Bu modül, cümleler arası referansları çözer.
"""

import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from loguru import logger


@dataclass
class ResolvedEntity:
    """Çözümlenmiş varlık referansı"""
    
    original_text: str              # Orijinal metin ("O", "", "Ali")
    resolved_name: str              # Çözümlenmiş isim ("Ali")
    sentence_idx: int               # Cümle indeksi
    resolution_type: str            # 'explicit', 'pronoun', 'null_subject', 'implicit'
    confidence: float = 1.0         # Çözümleme güveni
    source_sentence_idx: int = -1   # Referansın geldiği cümle indeksi
    
    def is_resolved(self) -> bool:
        """Başarıyla çözümlendi mi?"""
        return self.resolved_name != "" and self.resolved_name != "UNKNOWN"


@dataclass
class SentenceContext:
    """Cümle bağlam bilgisi"""
    
    text: str
    idx: int
    explicit_subjects: List[str] = field(default_factory=list)
    pronouns: List[str] = field(default_factory=list)
    is_null_subject: bool = False  # Özne düşük mü?
    resolved_subject: Optional[str] = None
    verb: Optional[str] = None


class CoreferenceResolver:
    """
    Türkçe Coreference Resolution
    
    Stratejiler:
    1. Explicit Subject: Açık özne varsa kullan
    2. Pronoun Resolution: Zamirleri önceki özneye bağla
    3. Null Subject: Özne düşükse önceki özneyi miras al
    4. Verb Agreement: Fiil şahıs ekinden özneyi çıkar
    
    Türkçe'ye özgü kurallar:
    - SOV söz dizimi
    - Pro-drop dil (özne düşürme yaygın)
    - Şahıs eki fiilde belirtilir
    """
    
    # Türkçe zamirler
    # Common nouns to avoid as explicit subjects
    COMMON_NOUNS = {
        'ders', 'televizyon', 'sabah', 'oglen', 'ogle', 'aksam',
        'yemek', 'park', 'okul', 'ev', 'is', 'isş', 'oda'
    }

    PRONOUNS = {
        'o': '3sg',           # 3. tekil şahıs
        'bu': '3sg',          # Yakın gösteren
        'şu': '3sg',          # Uzak gösteren
        'onlar': '3pl',       # 3. çoğul
        'bunlar': '3pl',
        'şunlar': '3pl',
        'ben': '1sg',
        'sen': '2sg',
        'biz': '1pl',
        'siz': '2pl',
    }
    
    # Şahıs ekleri (fiil sonları)
    PERSON_SUFFIXES = {
        # Geçmiş zaman (-dı/-di)
        ('dım', 'dim', 'dum', 'düm'): '1sg',
        ('dın', 'din', 'dun', 'dün'): '2sg',
        ('dı', 'di', 'du', 'dü'): '3sg',
        ('dık', 'dik', 'duk', 'dük'): '1pl',
        ('dınız', 'diniz', 'dunuz', 'dünüz'): '2pl',
        ('dılar', 'diler', 'dular', 'düler', 'tılar', 'tiler', 'tular', 'tüler'): '3pl',
        
        # -mış eki
        ('mışım', 'mişim', 'muşum', 'müşüm'): '1sg',
        ('mışsın', 'mişsin', 'muşsun', 'müşsün'): '2sg',
        ('mış', 'miş', 'muş', 'müş'): '3sg',
        ('mışız', 'mişiz', 'muşuz', 'müşüz'): '1pl',
        ('mışsınız', 'mişsiniz', 'muşsunuz', 'müşsünüz'): '2pl',
        ('mışlar', 'mişler', 'muşlar', 'müşler'): '3pl',
        
        # -yor eki
        ('yorum', 'ıyorum', 'iyorum', 'uyorum', 'üyorum'): '1sg',
        ('yorsun', 'ıyorsun', 'iyorsun', 'uyorsun', 'üyorsun'): '2sg',
        ('yor', 'ıyor', 'iyor', 'uyor', 'üyor'): '3sg',
        ('yoruz', 'ıyoruz', 'iyoruz', 'uyoruz', 'üyoruz'): '1pl',
        ('yorsunuz', 'ıyorsunuz', 'iyorsunuz', 'uyorsunuz', 'üyorsunuz'): '2pl',
        ('yorlar', 'ıyorlar', 'iyorlar', 'uyorlar', 'üyorlar'): '3pl',
    }
    
    # Şahıs → Zamir mapping
    PERSON_TO_PRONOUN = {
        '1sg': 'Ben',
        '2sg': 'Sen',
        '3sg': 'O',
        '1pl': 'Biz',
        '2pl': 'Siz',
        '3pl': 'Onlar',
    }
    
    def __init__(self):
        # Aktif varlık stack'i (son eklenen en aktif)
        self.entity_stack: List[str] = []
        # Cümle indeksi → özne mapping
        self.sentence_subjects: Dict[int, str] = {}
        # Son aktif özne
        self.current_subject: Optional[str] = None
        # Son aktif şahıs
        self.current_person: str = '3sg'
        
        logger.info("CoreferenceResolver başlatıldı")
    
    def reset(self):
        """State'i sıfırla (yeni metin için)"""
        self.entity_stack = []
        self.sentence_subjects = {}
        self.current_subject = None
        self.current_person = '3sg'
    
    def resolve_text(self, text: str) -> List[ResolvedEntity]:
        """
        Metindeki tüm referansları çözümle
        
        Args:
            text: Birden fazla cümle içeren metin
            
        Returns:
            Her cümle için çözümlenmiş varlık listesi
        """
        self.reset()
        
        # Cümlelere ayır
        sentences = self._split_sentences(text)
        
        results = []
        
        for idx, sentence in enumerate(sentences):
            if not sentence.strip():
                continue
            
            # Cümle bağlamını çıkar
            context = self._extract_context(sentence, idx)
            
            # Özneyi çözümle
            resolved = self._resolve_subject(context)
            results.append(resolved)
            
            # State'i güncelle
            if resolved.is_resolved():
                self._update_state(resolved)
        
        logger.info(f"Coreference resolution tamamlandı: {len(results)} cümle")
        return results
    
    def _split_sentences(self, text: str) -> List[str]:
        """Metni cümlelere ayır"""
        # Nokta, soru işareti, ünlem ile ayır
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _extract_context(self, sentence: str, idx: int) -> SentenceContext:
        """Cümle bağlamını çıkar"""
        context = SentenceContext(text=sentence, idx=idx)
        
        # Kelimelere ayır
        words = sentence.split()
        
        # Açık özne ara (büyük harfle başlayan isimler)
        for word in words:
            clean_word = re.sub(r'[.,!?;:\'"()]', '', word)
            if self._is_proper_noun(clean_word):
                context.explicit_subjects.append(clean_word)
        
        # Zamirleri bul
        for word in words:
            clean_word = re.sub(r'[.,!?;:\'"()]', '', word).lower()
            if clean_word in self.PRONOUNS:
                context.pronouns.append(clean_word)
        
        # Fiil bul ve şahıs ekini çıkar
        context.verb = self._find_verb(sentence)
        
        # Özne düşük mü?
        context.is_null_subject = (
            len(context.explicit_subjects) == 0 and 
            len(context.pronouns) == 0
        )
        
        return context
    
    def _resolve_subject(self, context: SentenceContext) -> ResolvedEntity:
        """Cümledeki özneyi çözümle"""
        
        # Strateji 1: Açık özne varsa
        if context.explicit_subjects:
            subject = context.explicit_subjects[0]
            return ResolvedEntity(
                original_text=subject,
                resolved_name=subject,
                sentence_idx=context.idx,
                resolution_type='explicit',
                confidence=1.0
            )
        
        # Strateji 2: Zamir varsa
        if context.pronouns:
            pronoun = context.pronouns[0]
            person = self.PRONOUNS.get(pronoun, '3sg')
            
            # Zamir önceki özneye mi işaret ediyor?
            if person == '3sg' and self.current_subject:
                return ResolvedEntity(
                    original_text=pronoun,
                    resolved_name=self.current_subject,
                    sentence_idx=context.idx,
                    resolution_type='pronoun',
                    confidence=0.9,
                    source_sentence_idx=self._get_source_sentence()
                )
            else:
                # Zamirin kendisini kullan
                resolved_name = self.PERSON_TO_PRONOUN.get(person, pronoun.capitalize())
                return ResolvedEntity(
                    original_text=pronoun,
                    resolved_name=resolved_name,
                    sentence_idx=context.idx,
                    resolution_type='pronoun',
                    confidence=0.8
                )
        
        # Strateji 3: Özne düşük - önceki özneyi miras al
        if context.is_null_subject:
            # Fiil şahıs ekinden çıkar
            verb_person = self._extract_person_from_verb(context.verb) if context.verb else None
            
            if verb_person:
                # Şahıs eki ile önceki özne uyumlu mu?
                if verb_person == '3sg' and self.current_subject:
                    return ResolvedEntity(
                        original_text="",  # Özne yok
                        resolved_name=self.current_subject,
                        sentence_idx=context.idx,
                        resolution_type='null_subject',
                        confidence=0.85,
                        source_sentence_idx=self._get_source_sentence()
                    )
                else:
                    # Şahıs ekine göre çözümle
                    resolved_name = self.PERSON_TO_PRONOUN.get(verb_person, 'O')
                    return ResolvedEntity(
                        original_text="",
                        resolved_name=resolved_name,
                        sentence_idx=context.idx,
                        resolution_type='implicit',
                        confidence=0.7
                    )
            
            # Varsayılan: Önceki özneyi kullan
            if self.current_subject:
                return ResolvedEntity(
                    original_text="",
                    resolved_name=self.current_subject,
                    sentence_idx=context.idx,
                    resolution_type='null_subject',
                    confidence=0.75,
                    source_sentence_idx=self._get_source_sentence()
                )
        
        # Hiçbir strateji çalışmadı
        return ResolvedEntity(
            original_text="",
            resolved_name="UNKNOWN",
            sentence_idx=context.idx,
            resolution_type='unknown',
            confidence=0.0
        )
    
    def _update_state(self, resolved: ResolvedEntity):
        """State'i güncelle"""
        if resolved.resolution_type == 'explicit':
            # Yeni açık özne - stack'e ekle
            if resolved.resolved_name not in self.entity_stack:
                self.entity_stack.append(resolved.resolved_name)
            self.current_subject = resolved.resolved_name
        
        # Cümle → özne mapping'i güncelle
        self.sentence_subjects[resolved.sentence_idx] = resolved.resolved_name
    
    def _get_source_sentence(self) -> int:
        """Referansın geldiği cümle indeksini al"""
        if self.sentence_subjects:
            return max(self.sentence_subjects.keys())
        return -1
    
    def _is_proper_noun(self, word: str) -> bool:
        # Proper noun heuristic
        if not word or len(word) < 2:
            return False

        lower = word.lower()
        if lower in self.COMMON_NOUNS:
            return False

        # Filter verb-like or inflected forms
        if re.search(r'(d\u0131|di|du|d\u00fc|t\u0131|ti|tu|t\u00fc|m\u0131\u015f|mi\u015f|mu\u015f|m\u00fc\u015f|yor|\u0131yor|iyor|uyor|\u00fcyor|acak|ecek|lar|ler)$', lower):
            return False

        # Turkish uppercase letters
        turkish_upper = 'ABCÇĞHIİJKLMNOÖPRSŞTUÜVYZ'

        if word[0] in turkish_upper:
            common_starters = ['Ve', 'Ama', 'Fakat', 'Sonra', 'Çünkü', 'Bu', 'Şu', 'O']
            if word not in common_starters:
                return True

        return False

    def _find_verb(self, sentence: str) -> Optional[str]:
        """Cümledeki ana fiili bul"""
        words = sentence.split()
        
        # Türkçe SOV: Fiil genelde sonda
        # Ters sırayla ara
        for word in reversed(words):
            clean_word = re.sub(r'[.,!?;:\'"()]', '', word).lower()
            if self._is_verb(clean_word):
                return clean_word
        
        return None
    
    def _is_verb(self, word: str) -> bool:
        """Kelime fiil mi?"""
        # Yaygın fiil ekleri
        verb_patterns = [
            r'(dı|di|du|dü|tı|ti|tu|tü)$',          # Görülen geçmiş
            r'(mış|miş|muş|müş)$',                   # Duyulan geçmiş
            r'(yor|iyor|ıyor|uyor|üyor)$',          # Şimdiki zaman
            r'(ecek|acak|eceğ|acağ)$',              # Gelecek zaman
            r'(r|ar|er|ır|ir|ur|ür)$',              # Geniş zaman
            r'(t\u0131lar|tiler|tular|t\u00fcler|d\u0131lar|diler|dular|d\u00fcler)$',  # Geçmiş 3pl
            r'(mak|mek)$',                           # Mastar
        ]
        
        for pattern in verb_patterns:
            if re.search(pattern, word):
                return True
        
        return False
    
    def _extract_person_from_verb(self, verb: str) -> Optional[str]:
        """Fiilden şahıs bilgisini çıkar"""
        if not verb:
            return None
        
        verb_lower = verb.lower()
        
        for suffixes, person in self.PERSON_SUFFIXES.items():
            for suffix in suffixes:
                if verb_lower.endswith(suffix):
                    return person
        
        # Varsayılan: 3. tekil şahıs
        return '3sg'
    
    def get_entity_chain(self) -> List[str]:
        """Aktif varlık zincirini al"""
        return list(self.entity_stack)
    
    def get_resolved_subjects(self) -> Dict[int, str]:
        """Tüm cümle → özne mapping'lerini al"""
        return dict(self.sentence_subjects)


# ═══════════════════════════════════════════════════════════════════════════
# UTILITY FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════

def resolve_coreferences(text: str) -> List[ResolvedEntity]:
    """
    Convenience function - Metindeki referansları çözümle
    
    Args:
        text: Metin
        
    Returns:
        Çözümlenmiş referans listesi
    """
    resolver = CoreferenceResolver()
    return resolver.resolve_text(text)


def get_subjects_for_sentences(text: str) -> Dict[int, str]:
    """
    Her cümle için özneyi al
    
    Args:
        text: Metin
        
    Returns:
        {cümle_idx: özne} dictionary
    """
    resolver = CoreferenceResolver()
    resolver.resolve_text(text)
    return resolver.get_resolved_subjects()


# ═══════════════════════════════════════════════════════════════════════════
# DEMO / TEST
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # Test örnekleri
    test_cases = [
        "Ali eve geldi. Yorgundu. Uyudu.",
        "Ayşe okula gitti. Ders çalıştı. Eve döndü.",
        "Mehmet dün öldü. O bugün koştu.",  # Çelişki!
        "Ali ve Ayşe parkta buluştu. Konuştular. Sonra ayrıldılar.",
        "Ben eve geldim. Televizyon izledim.",
    ]
    
    resolver = CoreferenceResolver()
    
    for text in test_cases:
        print(f"\n{'='*60}")
        print(f"Metin: {text}")
        print(f"{'='*60}")
        
        results = resolver.resolve_text(text)
        
        for r in results:
            print(f"  Cümle {r.sentence_idx}: '{r.original_text}' → '{r.resolved_name}' ({r.resolution_type}, conf={r.confidence:.2f})")
        
        print(f"\nÖzne zinciri: {resolver.get_entity_chain()}")









