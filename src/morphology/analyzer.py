"""Ana morfolojik analiz sınıfı - Tüm backend'leri birleştirir"""

from typing import List, Optional
from loguru import logger

from .models import MorphToken, SentenceAnalysis
from .zeyrek_backend import ZeyrekBackend
from .patterns import PatternMatcher
from .cache import MorphologyCache
from .temporal_mapper import TemporalMapper


class MorphologyAnalyzer:
    """
    Türkçe morfolojik analiz sistemi - Ana sınıf
    
    Stratejiler:
    1. Önce Zeyrek ile analiz et (en doğru)
    2. Başarısızsa Pattern Matching kullan (fallback)
    3. Her sonucu cache'le (performans)
    
    Usage:
        analyzer = MorphologyAnalyzer()
        result = analyzer.analyze_sentence("Ali koşmuştu.")
        for token in result.tokens:
            print(token.to_dict())
    """
    
    def __init__(
        self,
        use_cache: bool = True,
        cache_size: int = 10000,
        strict_mode: bool = False
    ):
        """
        Args:
            use_cache: Cache kullan mı?
            cache_size: Cache boyutu
            strict_mode: Strict mode (sadece Zeyrek, fallback yok)
        """
        self.zeyrek = ZeyrekBackend()
        self.cache = MorphologyCache(max_size=cache_size) if use_cache else None
        self.strict_mode = strict_mode
        
        logger.info(
            f"MorphologyAnalyzer başlatıldı "
            f"(Zeyrek: {self.zeyrek.is_available()}, "
            f"Cache: {use_cache}, "
            f"Strict: {strict_mode})"
        )
    
    def analyze_word(self, word: str) -> List[MorphToken]:
        """
        Tek kelimeyi analiz et
        
        Args:
            word: Analiz edilecek kelime
            
        Returns:
            Olası MorphToken listesi (ambiguity için)
        """
        # Cache kontrolü
        if self.cache is not None:
            cached = self.cache.get(word)
            if cached is not None:
                logger.debug(f"Cache hit: {word}")
                return cached
        
        results = []
        
        # 1. Zeyrek dene
        if self.zeyrek.is_available():
            results = self.zeyrek.analyze_word(word)
            if results:
                logger.debug(f"Zeyrek başarılı: {word} → {len(results)} sonuç, pos={[r.pos for r in results]}")
            else:
                logger.debug(f"Zeyrek sonuç döndürmedi: {word}")
        
        # 2. Fallback: Pattern Matching
        if not self.strict_mode:
            if not results:
                pattern_result = PatternMatcher.analyze_word(word)
                if pattern_result:
                    results = [pattern_result]
                    logger.debug(f"Pattern matching başarılı: {word}")
            else:
                has_verb = any(r.pos == "VERB" for r in results)
                if not has_verb:
                    pattern_result = PatternMatcher.analyze_word(word)
                    if pattern_result:
                        results.append(pattern_result)
        
        # 3. Hiçbir yöntem çalışmadıysa boş token döndür
        if not results:
            logger.warning(f"Analiz başarısız: {word}")
            results = [MorphToken(
                word=word,
                root=word,
                pos="UNKNOWN",
                confidence=0.0
            )]
        
        # Normalize verb roots
        for token in results:
            if token.pos == "VERB":
                token.root = self._normalize_verb_root(token)

        # Prefer verb analyses when ordering results
        results.sort(key=lambda t: (t.pos != "VERB", -t.confidence))

        # Cache'e kaydet
        if self.cache is not None:
            self.cache.set(word, results)
        
        return results
    
    def analyze_sentence(
        self,
        sentence: str,
        return_best_only: bool = True
    ) -> SentenceAnalysis:
        """
        Cümleyi analiz et
        
        Args:
            sentence: Analiz edilecek cümle
            return_best_only: Her kelime için sadece en iyi analizi döndür
            
        Returns:
            SentenceAnalysis objesi
        """
        # Cümleyi kelimelere ayır (basit tokenization)
        words = self._tokenize(sentence)
        
        all_tokens = []
        for word in words:
            analyses = self.analyze_word(word)
            
            if return_best_only and analyses:
                # Prefer verb analysis if available
                verb_analyses = [a for a in analyses if a.pos == "VERB"]
                if verb_analyses:
                    best = max(verb_analyses, key=lambda x: x.confidence)
                else:
                    best = max(analyses, key=lambda x: x.confidence)
                all_tokens.append(best)
            else:
                # Tüm olasılıkları ekle
                all_tokens.extend(analyses)
        
        # Cümle analizi oluştur
        analysis = SentenceAnalysis(
            raw_text=sentence,
            tokens=all_tokens
        )
        
        # İstatistikleri hesapla
        verbs = analysis.get_verbs()
        analysis.verb_count = len(verbs)
        
        # Ana fiili bul (genelde cümle sonunda)
        if verbs:
            analysis.main_verb = verbs[-1]
        
        # Zamansal sıra
        analysis.temporal_order = [
            v.temporal_value for v in verbs 
            if v.temporal_value is not None
        ]
        
        logger.info(
            f"Cümle analizi tamamlandı: "
            f"{len(all_tokens)} token, {analysis.verb_count} fiil"
        )
        
        return analysis
    
    def analyze_text(self, text: str) -> List[SentenceAnalysis]:
        """
        Çok cümleli metni analiz et
        
        Args:
            text: Analiz edilecek metin (birden fazla cümle)
            
        Returns:
            SentenceAnalysis listesi
        """
        # Cümlelere ayır
        sentences = self._split_sentences(text)
        
        results = []
        for sentence in sentences:
            if sentence.strip():
                analysis = self.analyze_sentence(sentence)
                results.append(analysis)
        
        logger.info(f"Metin analizi tamamlandı: {len(results)} cümle")
        return results
    
    def _tokenize(self, sentence: str) -> List[str]:
        """
        Basit tokenization - kelimelere ayır
        
        Args:
            sentence: Cümle
            
        Returns:
            Kelime listesi
        """
        import re
        # Noktalama işaretlerini ayır
        sentence = re.sub(r'([.!?,;:])', r' \1', sentence)
        # Fazla boşlukları temizle
        tokens = sentence.split()
        # Boş tokenları filtrele
        return [t for t in tokens if t.strip()]
    
    def _normalize_verb_root(self, token: MorphToken) -> str:
        # Normalize verb root to a simple stem
        if not token or token.pos != "VERB":
            return token.root

        base = token.root or token.word
        if base.endswith("mak") or base.endswith("mek"):
            base = base[:-3]

        word = (token.word or "").lower()
        suffixes = [
            "d\u0131", "di", "du", "d\u00fc",
            "t\u0131", "ti", "tu", "t\u00fc",
            "m\u0131\u015f", "mi\u015f", "mu\u015f", "m\u00fc\u015f",
            "acak", "ecek",
            "\u0131yor", "iyor", "uyor", "\u00fcyor", "yor",
        ]
        for sfx in suffixes:
            if word.endswith(sfx) and len(word) > len(sfx) + 1:
                base = word[:-len(sfx)]
                break

        return base

    def _split_sentences(self, text: str) -> List[str]:
        """
        Metni cümlelere ayır
        
        Args:
            text: Metin
            
        Returns:
            Cümle listesi
        """
        import re
        # Nokta, soru işareti, ünlem ile ayır
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def get_cache_stats(self) -> Optional[dict]:
        """Cache istatistiklerini al"""
        if self.cache is not None:
            return self.cache.get_stats()
        return None
    
    def clear_cache(self):
        """Cache'i temizle"""
        if self.cache is not None:
            self.cache.clear()
            logger.info("Cache temizlendi")

