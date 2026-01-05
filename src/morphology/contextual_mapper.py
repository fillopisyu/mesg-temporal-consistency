"""Bağlamsal zamansal değer - Zaman ifadelerini anlama (Level 1 İyileştirme)"""

import re
from typing import Optional, Tuple, List, Dict
from datetime import datetime, timedelta
from loguru import logger


class TimeExpression:
    """Zaman ifadesi veri yapısı"""
    
    def __init__(
        self,
        text: str,
        temporal_offset: float,
        start_idx: int,
        end_idx: int,
        expression_type: str
    ):
        self.text = text
        self.temporal_offset = temporal_offset
        self.start_idx = start_idx
        self.end_idx = end_idx
        self.expression_type = expression_type  # 'absolute', 'relative', 'fuzzy'
    
    def __repr__(self):
        return f"TimeExpression('{self.text}', offset={self.temporal_offset})"


class ContextualTemporalMapper:
    """
    Cümledeki zaman ifadelerini tespit edip zamansal değeri ayarla
    
    Örnekler:
    - "Ali dün koştu" → base=-1, dün=-1 → final=-1
    - "Ali 10 yıl önce koştu" → base=-1, 10 yıl önce=-3650 → final=-3650
    - "Ali yarın koşacak" → base=+1, yarın=+1 → final=+1
    """
    
    # Zaman ifadesi pattern'leri (Türkçe)
    TIME_PATTERNS = [
        # === MUTLAK ZAMANLAR ===
        
        # Tarih formatları
        (r'(\d{1,2})\s*(Ocak|Şubat|Mart|Nisan|Mayıs|Haziran|Temmuz|Ağustos|Eylül|Ekim|Kasım|Aralık)\s*(\d{4})',
         'absolute', 'parse_date'),
        
        # Ay + Yıl formatı (Temmuz 1918, Kasım 1945)
        (r'\b(Ocak|Şubat|Mart|Nisan|Mayıs|Haziran|Temmuz|Ağustos|Eylül|Ekim|Kasım|Aralık)\s*(\d{4})',
         'absolute', 'parse_month_year'),
        
        # Sadece ay adı (Mayıs, Haziran vb)
        (r'\b(Ocak|Şubat|Mart|Nisan|Mayıs|Haziran|Temmuz|Ağustos|Eylül|Ekim|Kasım|Aralık)(?:\'?ta|\'?te|\'?da|\'?de)?\b',
         'absolute', 'parse_month'),
        
        # Saat formatı (04:00, 13:30 vb)
        (r'\b(\d{1,2}):(\d{2})\b',
         'absolute', 'parse_time'),
        
        (r'(\d{4})\s*yılında', 'absolute', lambda m: -(datetime.now().year - int(m.group(1))) * 365),
        
        # === GÖRECELİ ZAMANLAR (SAYI + BİRİM) ===
        
        # Geçmiş (GÜNÜLEŞTİRİLDİ - Belge Bölüm 7.1)
        (r'(\d+)\s*yıl\s+önce', 'relative', lambda m: -int(m.group(1)) * 365),
        (r'(\d+)\s*ay\s+önce', 'relative', lambda m: -int(m.group(1)) * 30),
        (r'(\d+)\s*hafta\s+önce', 'relative', lambda m: -int(m.group(1)) * 7),
        (r'(\d+)\s*gün\s+önce', 'relative', lambda m: -int(m.group(1))),
        (r'(\d+)\s*saat\s+önce', 'relative', lambda m: -int(m.group(1)) / 24),
        (r'(\d+)\s*dakika\s+önce', 'relative', lambda m: -int(m.group(1)) / 1440),  # YENİ
        (r'(\d+)\s*saniye\s+önce', 'relative', lambda m: -int(m.group(1)) / 86400),  # YENİ
        
        # Gelecek (GÜNÜLEŞTİRİLDİ)
        (r'(\d+)\s*yıl\s+sonra', 'relative', lambda m: int(m.group(1)) * 365),
        (r'(\d+)\s*ay\s+sonra', 'relative', lambda m: int(m.group(1)) * 30),
        (r'(\d+)\s*hafta\s+sonra', 'relative', lambda m: int(m.group(1)) * 7),
        (r'(\d+)\s*gün\s+sonra', 'relative', lambda m: int(m.group(1))),
        (r'(\d+)\s*saat\s+sonra', 'relative', lambda m: int(m.group(1)) / 24),
        (r'(\d+)\s*dakika\s+sonra', 'relative', lambda m: int(m.group(1)) / 1440),  # YENİ
        (r'(\d+)\s*saniye\s+sonra', 'relative', lambda m: int(m.group(1)) / 86400),  # YENİ
        
        # === YAKIN ZAMANLAR ===
        
        # Geçmiş
        (r'\baz\s+önce\b', 'fuzzy', -0.01),  # ~15 dakika
        (r'\bbiraz\s+önce\b', 'fuzzy', -0.05),  # ~1 saat
        (r'\bdün\b', 'relative', -1),
        (r'\bevvelsi\s+gün\b', 'relative', -2),
        (r'\bgeçen\s+hafta\b', 'fuzzy', -7),
        (r'\bgeçen\s+ay\b', 'fuzzy', -30),
        (r'\bgeçen\s+yıl\b', 'fuzzy', -365),
        (r'\beskiden\b', 'fuzzy', -1825),  # ~5 yıl
        (r'\bzamanında\b', 'fuzzy', -730),  # ~2 yıl
        
        # Şimdiki
        (r'\bşimdi\b', 'relative', 0),
        (r'\bşu\s+an\b', 'relative', 0),
        (r'\bbu\s+anda\b', 'relative', 0),
        (r'\bbugün\b', 'relative', 0),
        (r'\bbu\s+gün\b', 'relative', 0),
        
        # Gelecek
        (r'\byarın\b', 'relative', 1),
        (r'\böbür\s+gün\b', 'relative', 2),
        (r'\bgelecek\s+hafta\b', 'fuzzy', 7),
        (r'\bgelecek\s+ay\b', 'fuzzy', 30),
        (r'\bgelecek\s+yıl\b', 'fuzzy', 365),
        (r'\byakında\b', 'fuzzy', 3),  # ~3 gün
        (r'\bilerleyen\s+günlerde\b', 'fuzzy', 7),
        (r'\bilerde\b', 'fuzzy', 90),  # ~3 ay
        
        # === ZAMAN DİLİMLERİ ===
        (r'\bsabah(leyin)?\b', 'time_of_day', -0.2),  # Same day ordering
        (r'\böğle(yi)?\b', 'time_of_day', 0.0),
        (r'\böğlen\b', 'time_of_day', 0.0),
        (r'\bakşam(üstü)?\b', 'time_of_day', 0.2),
        (r'\bgece(leyin)?\b', 'time_of_day', 0.4),
        
        # === UZUN DÖNEMLER ===
        (r'\bçocukken\b', 'fuzzy', -7300),  # ~20 yıl
        (r'\bgençken\b', 'fuzzy', -3650),  # ~10 yıl
        (r'\büni(versite)?\s*zamanı\b', 'fuzzy', -2555),  # ~7 yıl
        (r'\bokul\s+zamanı\b', 'fuzzy', -5475),  # ~15 yıl
        (r'\bçok\s+eskiden\b', 'fuzzy', -3650),  # ~10 yıl  YENİ
        (r'\byıllar\s+önce\b', 'fuzzy', -1825),  # ~5 yıl  YENİ
        (r'\bazıcık\s+önce\b', 'fuzzy', -0.02),  # ~30 dakika  YENİ
        (r'\bdemin\b', 'fuzzy', -0.01),  # ~15 dakika  YENİ
        (r'\bbirazdan\b', 'fuzzy', 0.02),  # ~30 dakika sonra  YENİ
        (r'\bhemen\s+şimdi\b', 'relative', 0),  # şimdi  YENİ
    ]
    
    def __init__(self):
        # Pattern'leri compile et (performans)
        self.compiled_patterns = [
            (re.compile(pattern, re.IGNORECASE | re.UNICODE), expr_type, value_fn)
            for pattern, expr_type, value_fn in self.TIME_PATTERNS
        ]
        
        logger.info(f"Contextual Temporal Mapper başlatıldı ({len(self.compiled_patterns)} pattern)")
    
    def extract_time_expressions(self, sentence: str) -> List[TimeExpression]:
        """
        Cümleden tüm zaman ifadelerini çıkar
        
        Args:
            sentence: Analiz edilecek cümle
            
        Returns:
            TimeExpression listesi
        """
        expressions = []
        
        for pattern, expr_type, value_fn in self.compiled_patterns:
            for match in pattern.finditer(sentence):
                # Değeri hesapla
                if callable(value_fn):
                    try:
                        temporal_offset = value_fn(match)
                    except Exception as e:
                        logger.warning(f"Zaman ifadesi parse hatası: {match.group(0)} - {e}")
                        continue
                elif isinstance(value_fn, str):
                    # String ise method adı (parse_date, parse_month, parse_time)
                    try:
                        method = getattr(self, value_fn)
                        temporal_offset = method(match)
                    except Exception as e:
                        logger.warning(f"Method çağrı hatası {value_fn}: {match.group(0)} - {e}")
                        continue
                else:
                    temporal_offset = value_fn
                
                expressions.append(TimeExpression(
                    text=match.group(0),
                    temporal_offset=temporal_offset,
                    start_idx=match.start(),
                    end_idx=match.end(),
                    expression_type=expr_type
                ))
        
        # Çakışmaları çöz (uzun eşleşmeyi tercih et)
        expressions = self._resolve_overlaps(expressions)
        
        return expressions
    
    def _resolve_overlaps(self, expressions: List[TimeExpression]) -> List[TimeExpression]:
        """Çakışan zaman ifadelerini çöz (uzun olanı tut)"""
        if not expressions:
            return []
        
        # Başlangıca göre sırala
        sorted_exprs = sorted(expressions, key=lambda x: x.start_idx)
        
        result = []
        for expr in sorted_exprs:
            # Önceki ifadeyle çakışıyor mu?
            if result and expr.start_idx < result[-1].end_idx:
                # Uzun olanı tut
                if (expr.end_idx - expr.start_idx) > (result[-1].end_idx - result[-1].start_idx):
                    result[-1] = expr
            else:
                result.append(expr)
        
        return result
    
    def adjust_temporal_value(
        self,
        base_temporal_value: float,
        sentence: str
    ) -> Tuple[float, Optional[TimeExpression]]:
        """
        Base temporal value'yu cümledeki zaman ifadelerine göre ayarla
        
        Args:
            base_temporal_value: Morfolojiden gelen temel değer (-2, -1, 0, +1)
            sentence: Cümle
            
        Returns:
            (adjusted_value, time_expression)
        """
        expressions = self.extract_time_expressions(sentence)
        
        if not expressions:
            return base_temporal_value, None
        
        # En spesifik ifadeyi kullan (absolute > relative > fuzzy)
        priority = {'absolute': 3, 'relative': 2, 'fuzzy': 1, 'time_of_day': 0}
        best_expr = max(expressions, key=lambda e: priority.get(e.expression_type, 0))
        
        # Mutlak zaman ifadeleri base'i override eder
        if best_expr.expression_type == 'absolute':
            adjusted = best_expr.temporal_offset
        else:
            # Göreceli ifadeler base'i modifiye eder
            # Örnek: base=-1 (görülen geçmiş), "10 yıl önce" → -3650
            adjusted = best_expr.temporal_offset
        
        logger.debug(
            f"Temporal adjustment: {base_temporal_value} → {adjusted} "
            f"('{best_expr.text}')"
        )
        
        return adjusted, best_expr
    
    def get_discrete_value(self, continuous_value: float) -> int:
        """
        Sürekli değeri kesikli değere çevir (graf için)
        
        Args:
            continuous_value: Gün cinsinden değer (örn: -3650)
            
        Returns:
            Kesikli değer (-5, -2, -1, 0, +1, +2)
        """
        if continuous_value < -365:
            return -5  # Çok uzak geçmiş (> 1 yıl)
        elif continuous_value < -30:
            return -3  # Uzak geçmiş (> 1 ay)
        elif continuous_value < -7:
            return -2  # Orta geçmiş (> 1 hafta)
        elif continuous_value < -0.5:
            return -1  # Yakın geçmiş (> 12 saat)
        elif continuous_value < 0.5:
            return 0   # Şimdiki zaman
        elif continuous_value < 7:
            return 1   # Yakın gelecek (< 1 hafta)
        elif continuous_value < 30:
            return 2   # Orta gelecek (< 1 ay)
        else:
            return 3   # Uzak gelecek (> 1 ay)
    
    def parse_date(self, match: re.Match) -> float:
        """Tarih string'ini parse et"""
        try:
            day = int(match.group(1))
            month_name = match.group(2)
            year = int(match.group(3))
            
            # Ay adlarını normalize et (büyük/küçük harf)
            months = {
                'ocak': 1, 'şubat': 2, 'mart': 3, 'nisan': 4,
                'mayıs': 5, 'haziran': 6, 'temmuz': 7, 'ağustos': 8,
                'eylül': 9, 'ekim': 10, 'kasım': 11, 'aralık': 12
            }
            
            # Büyük harf versiyonları da ekle
            months.update({k.capitalize(): v for k, v in months.items()})
            
            month = months.get(month_name, 1)
            target_date = datetime(year, month, day)
            delta = datetime.now() - target_date
            
            return -delta.days  # Negatif = geçmiş
        
        except Exception as e:
            logger.warning(f"Tarih parse hatası: {e} (text: {match.group(0)})")
            return -365  # Varsayılan: ~1 yıl önce
    
    def parse_month_year(self, match: re.Match) -> float:
        """Ay + Yıl formatını parse et (Temmuz 1918)"""
        try:
            month_name = match.group(1)
            year = int(match.group(2))
            
            months = {
                'ocak': 1, 'şubat': 2, 'mart': 3, 'nisan': 4,
                'mayıs': 5, 'haziran': 6, 'temmuz': 7, 'ağustos': 8,
                'eylül': 9, 'ekim': 10, 'kasım': 11, 'aralık': 12
            }
            months.update({k.capitalize(): v for k, v in months.items()})
            
            month = months.get(month_name, 1)
            # Ay ortası (15. gün) referans
            target_date = datetime(year, month, 15)
            delta = datetime.now() - target_date
            
            return -delta.days
        
        except Exception as e:
            logger.warning(f"Ay+Yıl parse hatası: {e} (text: {match.group(0)})")
            return -365
    
    def parse_month(self, match: re.Match) -> float:
        """Sadece ay adı parse et (Mayıs, Haziran vb)"""
        try:
            month_name = match.group(1)
            
            months = {
                'ocak': 1, 'şubat': 2, 'mart': 3, 'nisan': 4,
                'mayıs': 5, 'haziran': 6, 'temmuz': 7, 'ağustos': 8,
                'eylül': 9, 'ekim': 10, 'kasım': 11, 'aralık': 12
            }
            months.update({k.capitalize(): v for k, v in months.items()})
            
            month_num = months.get(month_name, datetime.now().month)
            current_year = datetime.now().year
            current_month = datetime.now().month
            
            # Ay ortası (15. gün) referans
            target_date = datetime(current_year, month_num, 15)
            delta = datetime.now() - target_date
            
            return -delta.days
        
        except Exception as e:
            logger.warning(f"Ay parse hatası: {e} (text: {match.group(0)})")
            return 0
    
    def parse_time(self, match: re.Match) -> float:
        """Saat formatını parse et (04:00, 13:30 vb)"""
        try:
            hour = int(match.group(1))
            minute = int(match.group(2))
            
            # Bugünkü tarihte bu saati oluştur
            now = datetime.now()
            target_time = datetime(now.year, now.month, now.day, hour, minute)
            delta = now - target_time
            
            # Gün cinsinden dön
            return -delta.total_seconds() / 86400
        
        except Exception as e:
            logger.warning(f"Saat parse hatası: {e} (text: {match.group(0)})")
            return 0


# Global instance (convenience)
contextual_mapper = ContextualTemporalMapper()


def extract_time_expressions(sentence: str) -> List[TimeExpression]:
    """Convenience function"""
    return contextual_mapper.extract_time_expressions(sentence)


def adjust_temporal_value(base_value: float, sentence: str) -> Tuple[float, Optional[TimeExpression]]:
    """Convenience function"""
    return contextual_mapper.adjust_temporal_value(base_value, sentence)










