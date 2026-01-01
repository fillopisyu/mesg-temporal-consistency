"""
Temporal Interval Temsili
Point yerine interval (aralık) bazlı zaman temsili
"""

from datetime import datetime, timedelta
from typing import Optional, Tuple, List
from dataclasses import dataclass, field
import re
from loguru import logger


@dataclass
class TimeInterval:
    """
    Zaman aralığı temsili
    
    Point-based yerine interval-based:
    - "1990'larda" → [1990-01-01, 1999-12-31]
    - "geçenlerde" → [now-30d, now-3d, fuzzy=True]
    """
    start: datetime
    end: datetime
    is_fuzzy: bool = False  # Belirsiz mi?
    source_text: str = ""
    confidence: float = 1.0
    
    def overlaps(self, other: 'TimeInterval') -> bool:
        """İki interval örtüşüyor mu?"""
        return self.start <= other.end and other.start <= self.end
    
    def contains(self, point: datetime) -> bool:
        """Bir noktayı içeriyor mu?"""
        return self.start <= point <= self.end
    
    def is_before(self, other: 'TimeInterval') -> bool:
        """Bu interval diğerinden kesinlikle önce mi?"""
        return self.end < other.start
    
    def is_after(self, other: 'TimeInterval') -> bool:
        """Bu interval diğerinden kesinlikle sonra mı?"""
        return self.start > other.end
    
    def duration_days(self) -> int:
        """Süre (gün cinsinden)"""
        return (self.end - self.start).days
    
    def midpoint(self) -> datetime:
        """Orta nokta"""
        return self.start + (self.end - self.start) / 2
    
    def __repr__(self):
        fuzzy = " (fuzzy)" if self.is_fuzzy else ""
        return f"TimeInterval({self.start.strftime('%Y-%m-%d')} ~ {self.end.strftime('%Y-%m-%d')}{fuzzy})"


class IntervalTemporalMapper:
    """
    Temporal ifadeleri interval'a çeviren mapper
    """
    
    def __init__(self, reference_date: datetime = None):
        """
        Args:
            reference_date: Referans tarih (varsayılan: şimdi)
        """
        self.reference_date = reference_date or datetime.now()
        
        # Pattern → Interval fonksiyonu
        self._patterns = self._build_patterns()
    
    def _build_patterns(self) -> List[Tuple[str, callable]]:
        """Pattern listesi oluştur"""
        ref = self.reference_date
        
        return [
            # === KESIN ARALAKLAR ===
            
            # "1990'larda", "1980'lerde"
            (r"(\d{4})'?l[ae]rd?[ae]?",
             lambda m: TimeInterval(
                 start=datetime(int(m.group(1)), 1, 1),
                 end=datetime(int(m.group(1)) + 9, 12, 31),
                 source_text=m.group(0)
             )),
            
            # "2024 yılında"
            (r"(\d{4})\s*yılında",
             lambda m: TimeInterval(
                 start=datetime(int(m.group(1)), 1, 1),
                 end=datetime(int(m.group(1)), 12, 31),
                 source_text=m.group(0)
             )),
            
            # "Ocak ayında"
            (r"(ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık)\s*ayında",
             lambda m: self._month_interval(m.group(1), m.group(0))),
            
            # === GÖRECELİ ARALAKLAR ===
            
            # "dün"
            (r"\bdün\b",
             lambda m: TimeInterval(
                 start=ref - timedelta(days=1),
                 end=ref - timedelta(days=1),
                 source_text="dün"
             )),
            
            # "bugün"
            (r"\bbugün\b",
             lambda m: TimeInterval(
                 start=ref,
                 end=ref,
                 source_text="bugün"
             )),
            
            # "yarın"
            (r"\byarın\b",
             lambda m: TimeInterval(
                 start=ref + timedelta(days=1),
                 end=ref + timedelta(days=1),
                 source_text="yarın"
             )),
            
            # "geçen hafta"
            (r"geçen\s*hafta",
             lambda m: TimeInterval(
                 start=ref - timedelta(days=14),
                 end=ref - timedelta(days=7),
                 source_text=m.group(0)
             )),
            
            # "N gün önce"
            (r"(\d+)\s*gün\s*önce",
             lambda m: TimeInterval(
                 start=ref - timedelta(days=int(m.group(1))),
                 end=ref - timedelta(days=int(m.group(1))),
                 source_text=m.group(0)
             )),
            
            # "N yıl önce"
            (r"(\d+)\s*yıl\s*önce",
             lambda m: TimeInterval(
                 start=ref - timedelta(days=int(m.group(1)) * 365),
                 end=ref - timedelta(days=int(m.group(1)) * 365),
                 source_text=m.group(0)
             )),
            
            # === BELİRSİZ ARALIKLAR ===
            
            # "geçenlerde"
            (r"\bgeçenlerde\b",
             lambda m: TimeInterval(
                 start=ref - timedelta(days=30),
                 end=ref - timedelta(days=3),
                 is_fuzzy=True,
                 source_text="geçenlerde"
             )),
            
            # "yakında"
            (r"\byakında\b",
             lambda m: TimeInterval(
                 start=ref + timedelta(days=1),
                 end=ref + timedelta(days=30),
                 is_fuzzy=True,
                 source_text="yakında"
             )),
            
            # "eskiden"
            (r"\beskiden\b",
             lambda m: TimeInterval(
                 start=ref - timedelta(days=365 * 10),
                 end=ref - timedelta(days=365),
                 is_fuzzy=True,
                 source_text="eskiden"
             )),
            
            # "ilerde", "gelecekte"
            (r"\b(ilerde|gelecekte)\b",
             lambda m: TimeInterval(
                 start=ref + timedelta(days=30),
                 end=ref + timedelta(days=365 * 5),
                 is_fuzzy=True,
                 source_text=m.group(0)
             )),
            
            # "evvelsi gün"
            (r"evvelsi\s*gün",
             lambda m: TimeInterval(
                 start=ref - timedelta(days=2),
                 end=ref - timedelta(days=2),
                 source_text=m.group(0)
             )),
        ]
    
    def _month_interval(self, month_name: str, source: str) -> TimeInterval:
        """Ay adından interval oluştur"""
        months = {
            'ocak': 1, 'şubat': 2, 'mart': 3, 'nisan': 4,
            'mayıs': 5, 'haziran': 6, 'temmuz': 7, 'ağustos': 8,
            'eylül': 9, 'ekim': 10, 'kasım': 11, 'aralık': 12
        }
        
        month_num = months.get(month_name.lower(), 1)
        year = self.reference_date.year
        
        # Ay sonu hesapla
        if month_num == 12:
            end = datetime(year + 1, 1, 1) - timedelta(days=1)
        else:
            end = datetime(year, month_num + 1, 1) - timedelta(days=1)
        
        return TimeInterval(
            start=datetime(year, month_num, 1),
            end=end,
            source_text=source
        )
    
    def extract_interval(self, text: str) -> Optional[TimeInterval]:
        """
        Metinden zaman aralığı çıkar
        
        Args:
            text: Metin
            
        Returns:
            TimeInterval veya None
        """
        text_lower = text.lower()
        
        for pattern, func in self._patterns:
            match = re.search(pattern, text_lower, re.UNICODE)
            if match:
                try:
                    interval = func(match)
                    logger.debug(f"Temporal interval: '{match.group(0)}' → {interval}")
                    return interval
                except Exception as e:
                    logger.error(f"Interval oluşturma hatası: {e}")
        
        return None
    
    def extract_all_intervals(self, text: str) -> List[TimeInterval]:
        """Metindeki tüm zaman aralıklarını çıkar"""
        intervals = []
        text_lower = text.lower()
        
        for pattern, func in self._patterns:
            for match in re.finditer(pattern, text_lower, re.UNICODE):
                try:
                    interval = func(match)
                    intervals.append(interval)
                except:
                    pass
        
        return intervals
    
    def compare_intervals(
        self, 
        interval1: TimeInterval, 
        interval2: TimeInterval
    ) -> str:
        """
        İki interval'ı karşılaştır
        
        Returns:
            'before', 'after', 'overlaps', 'contains', 'contained_by', 'equal'
        """
        if interval1.is_before(interval2):
            return 'before'
        elif interval1.is_after(interval2):
            return 'after'
        elif interval1.overlaps(interval2):
            # Daha spesifik kontroller
            if interval1.start == interval2.start and interval1.end == interval2.end:
                return 'equal'
            elif interval1.contains(interval2.start) and interval1.contains(interval2.end):
                return 'contains'
            elif interval2.contains(interval1.start) and interval2.contains(interval1.end):
                return 'contained_by'
            else:
                return 'overlaps'
        else:
            return 'unknown'


# Global instance
_interval_mapper = None


def get_interval_mapper(reference_date: datetime = None) -> IntervalTemporalMapper:
    """Global interval mapper instance"""
    global _interval_mapper
    if _interval_mapper is None:
        _interval_mapper = IntervalTemporalMapper(reference_date)
    return _interval_mapper


# Convenience functions
def extract_time_interval(text: str) -> Optional[TimeInterval]:
    """Metinden interval çıkar"""
    return get_interval_mapper().extract_interval(text)


def compare_temporal_intervals(interval1: TimeInterval, interval2: TimeInterval) -> str:
    """İki interval'ı karşılaştır"""
    return get_interval_mapper().compare_intervals(interval1, interval2)
