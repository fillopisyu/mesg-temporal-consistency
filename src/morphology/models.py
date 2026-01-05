"""Morfolojik analiz için veri modelleri"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any


class TenseType(Enum):
    """Zaman türleri"""
    PRESENT = "present"                    # Şimdiki zaman (-yor, -r)
    PAST_DEFINITE = "past_definite"        # Görülen geçmiş zaman (-di)
    PAST_NARRATIVE = "past_narrative"      # Hikaye geçmiş zaman (-miş)
    FUTURE = "future"                      # Gelecek zaman (-ecek)
    AORIST = "aorist"                      # Geniş zaman (-r, -ir)
    PROGRESSIVE = "progressive"            # Şimdiki zaman devam (-mekte)
    PAST_PROGRESSIVE = "past_progressive"  # Geçmiş zaman devam (-yordu)
    UNKNOWN = "unknown"


class AspectType(Enum):
    """Görünüş (aspect) türleri"""
    PERFECTIVE = "perfective"              # Tamamlanmış (-dı, -miş)
    IMPERFECTIVE = "imperfective"          # Devam eden (-yor, -mekte)
    HABITUAL = "habitual"                  # Alışkanlık (-r)
    PROSPECTIVE = "prospective"            # Geleceğe yönelik (-ecek)
    UNKNOWN = "unknown"


class MoodType(Enum):
    """Kip türleri"""
    INDICATIVE = "indicative"              # Bildirme (haber kipi)
    IMPERATIVE = "imperative"              # Emir (-sin, -in)
    CONDITIONAL = "conditional"            # Şart (-se, -sa)
    NECESSITATIVE = "necessitative"        # Gereklilik (-meli)
    OPTATIVE = "optative"                  # İstek (-e, -a)
    UNKNOWN = "unknown"


class VoiceType(Enum):
    """Çatı türleri"""
    ACTIVE = "active"                      # Etken (normal)
    PASSIVE = "passive"                    # Edilgen (-il, -in, -n)
    CAUSATIVE = "causative"                # Ettirgen (-dir, -tir, -t)
    REFLEXIVE = "reflexive"                # Dönüşlü (-in, -n)
    RECIPROCAL = "reciprocal"              # İşteş (-iş, -ş)
    UNKNOWN = "unknown"


class PolarityType(Enum):
    """Olumlu/Olumsuz"""
    POSITIVE = "positive"                  # Olumlu
    NEGATIVE = "negative"                  # Olumsuz (-me, -ma)


class PersonType(Enum):
    """Şahıs ekleri"""
    FIRST_SINGULAR = "1sg"                 # Ben
    SECOND_SINGULAR = "2sg"                # Sen
    THIRD_SINGULAR = "3sg"                 # O
    FIRST_PLURAL = "1pl"                   # Biz
    SECOND_PLURAL = "2pl"                  # Siz
    THIRD_PLURAL = "3pl"                   # Onlar
    UNKNOWN = "unknown"


@dataclass
class MorphToken:
    """Morfolojik analiz sonucu tek bir token"""
    
    # Temel bilgiler
    word: str                              # Orijinal kelime
    root: str                              # Kök (stem)
    pos: str                               # Part of speech (VERB, NOUN, etc.)
    
    # Fiil özellikleri
    tense: TenseType = TenseType.UNKNOWN
    aspect: AspectType = AspectType.UNKNOWN
    mood: MoodType = MoodType.UNKNOWN
    voice: VoiceType = VoiceType.ACTIVE
    polarity: PolarityType = PolarityType.POSITIVE
    person: PersonType = PersonType.UNKNOWN
    
    # Zamansal değer
    temporal_value: Optional[int] = None   # -2: uzak geçmiş, -1: yakın geçmiş, 0: şimdi, +1: gelecek
    duration: Optional[float] = None       # Tahmini süre (opsiyonel)
    is_stative: bool = False               # Durum bildiren mi? (örn: "yorgun")
    
    # Meta bilgiler
    confidence: float = 1.0                # Analiz güven skoru
    alternatives: List[Dict[str, Any]] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Dictionary formatına çevir"""
        return {
            'word': self.word,
            'root': self.root,
            'pos': self.pos,
            'tense': self.tense.value,
            'aspect': self.aspect.value,
            'mood': self.mood.value,
            'voice': self.voice.value,
            'polarity': self.polarity.value,
            'person': self.person.value,
            'temporal_value': self.temporal_value,
            'duration': self.duration,
            'is_stative': self.is_stative,
            'confidence': self.confidence,
        }
    
    def is_verb(self) -> bool:
        """Fiil mi?"""
        return self.pos == "VERB"
    
    def is_past(self) -> bool:
        """Geçmiş zaman mı?"""
        return self.tense in [
            TenseType.PAST_DEFINITE,
            TenseType.PAST_NARRATIVE,
            TenseType.PAST_PROGRESSIVE
        ]
    
    def is_future(self) -> bool:
        """Gelecek zaman mı?"""
        return self.tense == TenseType.FUTURE
    
    def is_completed(self) -> bool:
        """Tamamlanmış eylem mi?"""
        return self.aspect == AspectType.PERFECTIVE
    
    def is_ongoing(self) -> bool:
        """Devam eden eylem mi?"""
        return self.aspect == AspectType.IMPERFECTIVE


@dataclass
class SentenceAnalysis:
    """Cümle seviyesinde analiz sonucu"""
    
    raw_text: str
    tokens: List[MorphToken]
    verb_count: int = 0
    main_verb: Optional[MorphToken] = None
    temporal_order: List[int] = field(default_factory=list)
    
    def get_verbs(self) -> List[MorphToken]:
        """Cümledeki tüm fiilleri getir"""
        return [t for t in self.tokens if t.is_verb()]
    
    def get_temporal_sequence(self) -> List[MorphToken]:
        """Fiilleri zamansal sıraya göre sırala"""
        verbs = self.get_verbs()
        # temporal_value'ya göre sırala (küçükten büyüğe: geçmişten geleceğe)
        return sorted(
            [v for v in verbs if v.temporal_value is not None],
            key=lambda x: x.temporal_value
        )
    
    def has_temporal_conflict(self) -> bool:
        """Zamansal çelişki var mı?"""
        # TODO: Kısıt çözücü ile entegrasyon
        return False










