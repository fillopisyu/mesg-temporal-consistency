"""Yardımcı fonksiyonlar"""

import re
from typing import List, Dict, Optional
from datetime import datetime, timedelta


def normalize_text(text: str) -> str:
    """
    Metni normalize et (fazla boşlukları temizle, küçük harfe çevir)
    
    Args:
        text: Ham metin
        
    Returns:
        Normalize edilmiş metin
    """
    # Fazla boşlukları temizle
    text = re.sub(r'\s+', ' ', text)
    # Başındaki ve sonundaki boşlukları kaldır
    text = text.strip()
    return text


def extract_time_expressions(text: str) -> List[Dict[str, str]]:
    """
    Metinden zaman ifadelerini çıkar
    
    Örnekler:
    - "2 saat önce"
    - "dün sabah"
    - "3 gün boyunca"
    - "15 dakika içinde"
    
    Args:
        text: Analiz edilecek metin
        
    Returns:
        Bulunan zaman ifadeleri listesi
    """
    time_patterns = [
        # Süre ifadeleri
        r'(\d+)\s*(saat|dakika|gün|hafta|ay|yıl)',
        # Göreli zaman
        r'(dün|bugün|yarın|önceki\s+gün|ertesi\s+gün)',
        # Zaman dilimi
        r'(sabah|öğle|akşam|gece)',
        # İçinde/boyunca/sonra
        r'(\d+)\s*(saat|dakika|gün)\s*(içinde|boyunca|sonra|önce)',
    ]
    
    results = []
    for pattern in time_patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            results.append({
                'text': match.group(0),
                'start': match.start(),
                'end': match.end()
            })
    
    return results


def turkish_lower(text: str) -> str:
    """
    Türkçe karakterlere duyarlı küçük harfe çevirme
    
    Args:
        text: Dönüştürülecek metin
        
    Returns:
        Küçük harfe çevrilmiş metin
    """
    replacements = {
        'I': 'ı',
        'İ': 'i',
        'Ş': 'ş',
        'Ğ': 'ğ',
        'Ü': 'ü',
        'Ö': 'ö',
        'Ç': 'ç',
    }
    
    for upper, lower in replacements.items():
        text = text.replace(upper, lower)
    
    return text.lower()


def turkish_upper(text: str) -> str:
    """
    Türkçe karakterlere duyarlı büyük harfe çevirme
    
    Args:
        text: Dönüştürülecek metin
        
    Returns:
        Büyük harfe çevrilmiş metin
    """
    replacements = {
        'ı': 'I',
        'i': 'İ',
        'ş': 'Ş',
        'ğ': 'Ğ',
        'ü': 'Ü',
        'ö': 'Ö',
        'ç': 'Ç',
    }
    
    for lower, upper in replacements.items():
        text = text.replace(lower, upper)
    
    return text.upper()


def calculate_time_offset(expression: str) -> Optional[timedelta]:
    """
    Zaman ifadesini timedelta'ya çevir
    
    Args:
        expression: "2 saat", "3 gün" gibi ifadeler
        
    Returns:
        timedelta objesi veya None
    """
    # Sayı + birim çıkar
    match = re.search(r'(\d+)\s*(saat|dakika|gün|hafta|ay|yıl)', expression)
    if not match:
        return None
    
    value = int(match.group(1))
    unit = match.group(2)
    
    unit_mapping = {
        'dakika': timedelta(minutes=value),
        'saat': timedelta(hours=value),
        'gün': timedelta(days=value),
        'hafta': timedelta(weeks=value),
        'ay': timedelta(days=value * 30),  # Yaklaşık
        'yıl': timedelta(days=value * 365),  # Yaklaşık
    }
    
    return unit_mapping.get(unit)


def split_sentences(text: str) -> List[str]:
    """
    Türkçe metni cümlelere ayır
    
    Args:
        text: Bölünecek metin
        
    Returns:
        Cümle listesi
    """
    # Basit cümle bölme (nokta, soru işareti, ünlem)
    sentences = re.split(r'[.!?]+', text)
    # Boş cümleleri temizle
    sentences = [s.strip() for s in sentences if s.strip()]
    return sentences










