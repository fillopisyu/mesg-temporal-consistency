"""Zaman eklerini sayısal değerlere map'leme"""

from typing import Optional, Tuple
from .models import TenseType, AspectType, MoodType


class TemporalMapper:
    """
    Türkçe zaman eklerini zamansal değerlere (timeline) çevirir.
    
    Zaman Çizelgesi:
    -3: Uzak geçmiş hikaye (-mışmış, -imiş)
    -2: Uzak geçmiş (-miş)
    -1: Yakın geçmiş (-di, -du)
     0: Şimdiki zaman (-yor, -mekte, -r)
    +1: Yakın gelecek (-ecek, -acak)
    +2: Uzak gelecek plan (-ecek + gelecek zaman)
    """
    
    # Temel zaman değerleri
    TENSE_VALUES = {
        TenseType.PAST_NARRATIVE: -2,      # -miş (duyduğum, uzak geçmiş)
        TenseType.PAST_DEFINITE: -1,       # -di (gördüğüm, yakın geçmiş)
        TenseType.PRESENT: 0,               # -yor, -mekte
        TenseType.AORIST: 0,                # -r (geniş zaman → şimdiki anlam)
        TenseType.PROGRESSIVE: 0,           # -mekte
        TenseType.FUTURE: +1,               # -ecek
        TenseType.PAST_PROGRESSIVE: -1,    # -yordu
        TenseType.UNKNOWN: None,
    }
    
    # Görünüş (aspect) modifikatörleri
    ASPECT_MODIFIERS = {
        AspectType.PERFECTIVE: 0,           # Tamamlanmış (zaman değerini değiştirmez)
        AspectType.IMPERFECTIVE: +0.5,      # Devam ediyor (biraz sonraya kayar)
        AspectType.HABITUAL: 0,             # Alışkanlık (şimdiki zaman)
        AspectType.PROSPECTIVE: +0.3,       # Geleceğe yakın
        AspectType.UNKNOWN: 0,
    }
    
    # Kip modifikatörleri
    MOOD_MODIFIERS = {
        MoodType.CONDITIONAL: +0.2,         # Şart (henüz olmamış)
        MoodType.NECESSITATIVE: +0.1,       # Gereklilik (yapılmalı → gelecek)
        MoodType.OPTATIVE: +0.1,            # İstek (olacak şey)
        MoodType.IMPERATIVE: +0.05,         # Emir (hemen yapılacak)
        MoodType.INDICATIVE: 0,             # Normal haber kipi
        MoodType.UNKNOWN: 0,
    }
    
    @classmethod
    def get_temporal_value(
        cls,
        tense: TenseType,
        aspect: AspectType = AspectType.UNKNOWN,
        mood: MoodType = MoodType.INDICATIVE,
    ) -> Optional[float]:
        """
        Zaman, görünüş ve kip bilgilerinden zamansal değer hesapla
        
        Args:
            tense: Zaman türü
            aspect: Görünüş türü
            mood: Kip türü
            
        Returns:
            Zamansal değer (float) veya None
        """
        base_value = cls.TENSE_VALUES.get(tense)
        if base_value is None:
            return None
        
        # Modifikatörleri ekle
        aspect_mod = cls.ASPECT_MODIFIERS.get(aspect, 0)
        mood_mod = cls.MOOD_MODIFIERS.get(mood, 0)
        
        final_value = base_value + aspect_mod + mood_mod
        return final_value
    
    @classmethod
    def get_discrete_temporal_value(
        cls,
        tense: TenseType,
        aspect: AspectType = AspectType.UNKNOWN,
        mood: MoodType = MoodType.INDICATIVE,
    ) -> Optional[int]:
        """
        Kesikli (discrete) zamansal değer - grafik için
        
        Returns:
            -2, -1, 0, +1, +2 gibi tamsayı değerler
        """
        value = cls.get_temporal_value(tense, aspect, mood)
        if value is None:
            return None
        return round(value)
    
    @classmethod
    def estimate_duration(cls, root: str, tense: TenseType) -> Optional[float]:
        """
        Fiil köküne ve zamana göre tahmini süre (saat cinsinden)
        
        Bu basit bir heuristik - gerçek uygulamada daha sofistike olmalı
        
        Args:
            root: Fiil kökü
            tense: Zaman türü
            
        Returns:
            Tahmini süre (saat) veya None
        """
        # Anlık eylemler (< 5 dakika)
        instantaneous = {
            'bak', 'gör', 'söyle', 'oku', 'yaz', 'aç', 'kapat',
            'al', 'ver', 'at', 'tut', 'bırak', 'düş', 'kalk'
        }
        
        # Kısa eylemler (5-30 dakika)
        short_duration = {
            'ye', 'iç', 'giy', 'yıka', 'temizle', 'pişir',
            'ara', 'gez', 'dinlen'
        }
        
        # Orta eylemler (1-4 saat)
        medium_duration = {
            'çalış', 'oku', 'öğren', 'yap', 'hazırla', 'düzenle',
            'seyret', 'oyna', 'koş', 'yürü'
        }
        
        # Uzun eylemler (> 4 saat)
        long_duration = {
            'uyu', 'yol', 'kal', 'bekle', 'yaşa', 'inşa', 'yarat'
        }
        
        # Durum bildiren (stative) - sürekli
        stative = {
            'ol', 'bulun', 'iste', 'sev', 'nefret', 'bil', 'anla',
            'unutma', 'hatırla', 'düşün', 'san', 'inan'
        }
        
        if root in instantaneous:
            return 0.05  # ~3 dakika
        elif root in short_duration:
            return 0.3   # ~20 dakika
        elif root in medium_duration:
            return 2.0   # ~2 saat
        elif root in long_duration:
            return 8.0   # ~8 saat
        elif root in stative:
            return None  # Durum fiilleri süre ile ölçülmez
        else:
            return 1.0   # Varsayılan: 1 saat
    
    @classmethod
    def is_stative_verb(cls, root: str) -> bool:
        """
        Durum bildiren fiil mi?
        
        Stative verbs: Eylem değil durum bildirirler (ol, sev, bil)
        
        Args:
            root: Fiil kökü
            
        Returns:
            True ise durum bildiren fiil
        """
        stative_roots = {
            'ol', 'bulun', 'kal', 'gözük', 'görün',
            'iste', 'sev', 'nefret', 'hoşlan',
            'bil', 'anla', 'unutma', 'hatırla', 'tanı',
            'düşün', 'san', 'inan', 'güven', 'umut',
            'sahip', 'var', 'yok'
        }
        return root in stative_roots
    
    @classmethod
    def get_timeline_label(cls, temporal_value: float) -> str:
        """
        Zamansal değeri insan okunabilir etikete çevir
        
        Args:
            temporal_value: Sayısal zaman değeri
            
        Returns:
            Etiket string
        """
        if temporal_value <= -2:
            return "Uzak Geçmiş"
        elif temporal_value < -0.5:
            return "Yakın Geçmiş"
        elif temporal_value < 0.5:
            return "Şimdiki Zaman"
        elif temporal_value < 1.5:
            return "Yakın Gelecek"
        else:
            return "Uzak Gelecek"










