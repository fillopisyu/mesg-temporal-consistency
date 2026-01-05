"""LRU Cache sistemi - Morfolojik analiz sonuçlarını cache'le"""

from collections import OrderedDict
from typing import Optional, List, Any
from loguru import logger
import hashlib


class MorphologyCache:
    """
    Least Recently Used (LRU) cache implementasyonu
    
    Morfolojik analiz pahalı bir işlem olduğu için, aynı kelimeleri
    tekrar analiz etmemek için cache kullanıyoruz.
    """
    
    def __init__(self, max_size: int = 10000):
        """
        Args:
            max_size: Cache'de tutulacak maksimum kelime sayısı
        """
        self.cache: OrderedDict[str, Any] = OrderedDict()
        self.max_size = max_size
        self.hits = 0
        self.misses = 0
        
        logger.info(f"Morfoloji cache başlatıldı (max_size={max_size})")
    
    def get(self, key: str) -> Optional[Any]:
        """
        Cache'den değer al
        
        Args:
            key: Anahtar (genelde kelime)
            
        Returns:
            Cache'deki değer veya None
        """
        if key in self.cache:
            # LRU: Erişilen elemanı en sona taşı
            self.cache.move_to_end(key)
            self.hits += 1
            return self.cache[key]
        
        self.misses += 1
        return None
    
    def set(self, key: str, value: Any):
        """
        Cache'e değer ekle
        
        Args:
            key: Anahtar
            value: Değer
        """
        if key in self.cache:
            # Varsa güncelle ve sona taşı
            self.cache.move_to_end(key)
        else:
            # Yoksa ekle
            self.cache[key] = value
            
            # Boyut aşıldıysa en eski elemanı sil (FIFO)
            if len(self.cache) > self.max_size:
                self.cache.popitem(last=False)
    
    def clear(self):
        """Cache'i temizle"""
        self.cache.clear()
        self.hits = 0
        self.misses = 0
        logger.info("Morfoloji cache temizlendi")
    
    def get_stats(self) -> dict:
        """Cache istatistiklerini al"""
        total = self.hits + self.misses
        hit_rate = (self.hits / total * 100) if total > 0 else 0
        
        return {
            'size': len(self.cache),
            'max_size': self.max_size,
            'hits': self.hits,
            'misses': self.misses,
            'hit_rate': hit_rate,
        }
    
    def __len__(self) -> int:
        """Cache boyutu"""
        return len(self.cache)
    
    def __contains__(self, key: str) -> bool:
        """Key cache'de var mı?"""
        return key in self.cache


def cache_key_generator(*args, **kwargs) -> str:
    """
    Cache key oluştur - argümanlardan unique key
    
    Args:
        *args: Pozisyonel argümanlar
        **kwargs: İsimli argümanlar
        
    Returns:
        MD5 hash string
    """
    # Argümanları string'e çevir
    key_parts = [str(arg) for arg in args]
    key_parts.extend([f"{k}={v}" for k, v in sorted(kwargs.items())])
    key_string = "|".join(key_parts)
    
    # MD5 hash
    return hashlib.md5(key_string.encode('utf-8')).hexdigest()










