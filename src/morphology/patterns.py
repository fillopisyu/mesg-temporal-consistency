"""Regex tabanlı fallback pattern matching - Zeyrek başarısız olursa"""

import re
from typing import Optional, List
from .models import (
    MorphToken, TenseType, AspectType, MoodType,
    VoiceType, PolarityType, PersonType
)
from .temporal_mapper import TemporalMapper


class PatternMatcher:
    """
    Kural tabanlı Türkçe fiil çözümleyici (Fallback)
    
    Not: Bu basit bir pattern matcher. Zeyrek'ten daha az doğru ama
    hiç sonuç olmamasından iyidir.
    """
    
    # Fiil kökleri (sık kullanılanlar)
    COMMON_VERB_ROOTS = {
        'git', 'gel', 'gör', 'al', 'ver', 'yap', 'et', 'ol', 'kal', 'bul',
        'söyle', 'de', 'ye', 'iç', 'koş', 'yürü', 'otur', 'kalk', 'uyu',
        'çalış', 'oku', 'yaz', 'dinle', 'konuş', 'anla', 'öğren', 'bil',
        'iste', 'sev', 'düşün', 'san', 'bekle', 'ara', 'bak', 'gül'
    }
    
    # Zaman eki pattern'leri
    TENSE_PATTERNS = [
        # -DI (görülen geçmiş)
        (r'(dı|di|du|dü)$', TenseType.PAST_DEFINITE),
        
        # -MIŞ (duyulan geçmiş / hikaye)
        (r'(mış|miş|muş|müş)(tı|ti|tu|tü)?$', TenseType.PAST_NARRATIVE),
        
        # -ECEK (gelecek)
        (r'(ecek|acak)(tı|ti)?$', TenseType.FUTURE),
        
        # -IYOR (şimdiki zaman)
        (r'(ıyor|iyor|uyor|üyor)(du)?$', TenseType.PROGRESSIVE),
        
        # -MEKTE (şimdiki zaman yazı dili)
        (r'(mekte|makta)$', TenseType.PROGRESSIVE),
        
        # -R/-IR (geniş zaman)
        (r'(ır|ir|ur|ür|ar|er)$', TenseType.AORIST),
    ]
    
    # Olumsuzluk eki
    NEGATIVE_PATTERN = r'(ma|me)(?=\w)'
    
    # Çatı ekleri
    VOICE_PATTERNS = {
        'passive': r'(ıl|il|ul|ül|ın|in|un|ün|n)(?=\w)',    # Edilgen
        'causative': r'(dır|dir|dur|dür|tır|tir|tur|tür|t)(?=\w)',  # Ettirgen
        'reflexive': r'(ın|in|un|ün)(?=\w)',                # Dönüşlü
        'reciprocal': r'(ış|iş|uş|üş)(?=\w)',               # İşteş
    }
    
    # Şahıs ekleri (fiil sonunda)
    PERSON_PATTERNS = {
        '1sg': r'(ım|im|um|üm)$',           # Ben
        '2sg': r'(sın|sin|sun|sün)$',      # Sen
        '3sg': r'(dır|dir|dur|dür)?$',     # O (genelde yok)
        '1pl': r'(ız|iz|uz|üz)$',          # Biz
        '2pl': r'(sınız|siniz|sunuz|sünüz)$',  # Siz
        '3pl': r'(lar|ler)$',              # Onlar
    }
    
    @classmethod
    def analyze_word(cls, word: str) -> Optional[MorphToken]:
        """
        Pattern matching ile kelimeyi analiz et
        
        Args:
            word: Analiz edilecek kelime
            
        Returns:
            MorphToken veya None
        """
        # Küçük harfe çevir
        word_lower = word.lower()
        
        # Olumsuzluk kontrolü
        polarity = PolarityType.NEGATIVE if re.search(cls.NEGATIVE_PATTERN, word_lower) else PolarityType.POSITIVE
        
        # Zaman eki bul
        tense, aspect = cls._detect_tense(word_lower)
        
        if tense == TenseType.UNKNOWN:
            # Fiil değil veya tanınamadı
            return None
        
        # Çatı bul
        voice = cls._detect_voice(word_lower)
        
        # Şahıs bul
        person = cls._detect_person(word_lower)
        
        # Kökü tahmin et (basitleştirilmiş)
        root = cls._estimate_root(word_lower)
        
        # Zamansal değer
        temporal_value = TemporalMapper.get_discrete_temporal_value(tense, aspect)
        
        # Süre tahmini
        duration = TemporalMapper.estimate_duration(root, tense)
        
        # Durum fiili mi?
        is_stative = TemporalMapper.is_stative_verb(root)
        
        return MorphToken(
            word=word,
            root=root,
            pos="VERB",
            tense=tense,
            aspect=aspect,
            mood=MoodType.INDICATIVE,  # Pattern matching kip ayırt edemez
            voice=voice,
            polarity=polarity,
            person=person,
            temporal_value=temporal_value,
            duration=duration,
            is_stative=is_stative,
            confidence=0.6  # Pattern matching daha az güvenilir
        )
    
    @classmethod
    def _detect_tense(cls, word: str) -> tuple[TenseType, AspectType]:
        """Zaman ve görünüş eki tespit et"""
        for pattern, tense in cls.TENSE_PATTERNS:
            if re.search(pattern, word):
                # Görünüş (aspect) çıkar
                if tense in [TenseType.PAST_DEFINITE, TenseType.PAST_NARRATIVE]:
                    aspect = AspectType.PERFECTIVE
                elif tense in [TenseType.PROGRESSIVE, TenseType.PAST_PROGRESSIVE]:
                    aspect = AspectType.IMPERFECTIVE
                elif tense == TenseType.FUTURE:
                    aspect = AspectType.PROSPECTIVE
                elif tense == TenseType.AORIST:
                    aspect = AspectType.HABITUAL
                else:
                    aspect = AspectType.UNKNOWN
                
                return tense, aspect
        
        return TenseType.UNKNOWN, AspectType.UNKNOWN
    
    @classmethod
    def _detect_voice(cls, word: str) -> VoiceType:
        """Çatı tespit et"""
        # Edilgen önce kontrol et (daha yaygın)
        if re.search(cls.VOICE_PATTERNS['passive'], word):
            return VoiceType.PASSIVE
        elif re.search(cls.VOICE_PATTERNS['causative'], word):
            return VoiceType.CAUSATIVE
        elif re.search(cls.VOICE_PATTERNS['reflexive'], word):
            return VoiceType.REFLEXIVE
        elif re.search(cls.VOICE_PATTERNS['reciprocal'], word):
            return VoiceType.RECIPROCAL
        
        return VoiceType.ACTIVE
    
    @classmethod
    def _detect_person(cls, word: str) -> PersonType:
        # Person suffix detection
        mapping = {
            '1sg': PersonType.FIRST_SINGULAR,
            '2sg': PersonType.SECOND_SINGULAR,
            '3sg': PersonType.THIRD_SINGULAR,
            '1pl': PersonType.FIRST_PLURAL,
            '2pl': PersonType.SECOND_PLURAL,
            '3pl': PersonType.THIRD_PLURAL,
        }
        for person_key, pattern in cls.PERSON_PATTERNS.items():
            if re.search(pattern, word):
                return mapping.get(person_key, PersonType.THIRD_SINGULAR)

        return PersonType.THIRD_SINGULAR  # Varsayilan

    
    @classmethod
    def _estimate_root(cls, word: str) -> str:
        """
        Basit kök tahmini - ekleri soy
        
        Not: Bu çok kaba bir yaklaşım. Gerçek sistemde Zeyrek kullanılmalı.
        """
        # Bilinen köklerden biri mi?
        for root in cls.COMMON_VERB_ROOTS:
            if word.startswith(root):
                return root
        
        # Bilinmeyen - ilk 3-4 harfi kök kabul et
        if len(word) <= 4:
            return word
        
        # Ekleri soyarak tahmin et
        word = re.sub(r'(mış|miş|muş|müş|dı|di|du|dü)', '', word)
        word = re.sub(r'(ıyor|iyor|uyor|üyor)', '', word)
        word = re.sub(r'(ecek|acak)', '', word)
        word = re.sub(r'(ma|me)', '', word)
        
        return word if word else "unknown"










