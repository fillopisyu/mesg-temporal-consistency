"""Zeyrek-NLP entegrasyonu"""

from typing import List, Optional, Dict, Any
import re
from loguru import logger

try:
    from zeyrek import MorphAnalyzer as ZeyrekAnalyzer
    ZEYREK_AVAILABLE = True
except ImportError:
    logger.warning("Zeyrek kütüphanesi bulunamadı. Fallback pattern matching kullanılacak.")
    ZEYREK_AVAILABLE = False

from .models import (
    MorphToken, TenseType, AspectType, MoodType,
    VoiceType, PolarityType, PersonType
)
from .temporal_mapper import TemporalMapper


class ZeyrekBackend:
    """Zeyrek kütüphanesi ile morfolojik analiz"""
    
    def __init__(self):
        self.analyzer = None
        if ZEYREK_AVAILABLE:
            try:
                self.analyzer = ZeyrekAnalyzer()
                logger.info("Zeyrek morfolojik analizci başlatıldı")
            except Exception as e:
                logger.error(f"Zeyrek başlatılamadı: {e}")
                self.analyzer = None
    
    def is_available(self) -> bool:
        """Zeyrek kullanılabilir mi?"""
        return self.analyzer is not None
    
    def analyze_word(self, word: str) -> List[MorphToken]:
        """
        Kelimeyi morfolojik olarak analiz et
        
        Args:
            word: Analiz edilecek kelime
            
        Returns:
            Olası MorphToken listesi (ambiguity için)
        """
        if not self.is_available():
            return []
        
        try:
            # Zeyrek analizi
            results = self.analyzer.analyze(word)
            
            logger.debug(f"Zeyrek raw results for '{word}': {len(results)} results")
            
            tokens = []
            for i, result in enumerate(results):
                logger.debug(f"  Result {i}: {result}")
                token = self._parse_zeyrek_result(word, result)
                if token:
                    logger.debug(f"    → Parsed as: pos={token.pos}, root={token.root}")
                    tokens.append(token)
                else:
                    logger.debug(f"    → Parse failed")
            
            return tokens
        
        except Exception as e:
            logger.warning(f"Zeyrek analiz hatası ({word}): {e}")
            import traceback
            logger.debug(traceback.format_exc())
            return []
    
    def _parse_zeyrek_result(self, word: str, analysis: Any) -> Optional[MorphToken]:
        """
        Zeyrek analiz sonucunu MorphToken'a çevir
        
        Args:
            word: Orijinal kelime
            analysis: Zeyrek analiz sonucu
            
        Returns:
            MorphToken veya None
        """
        try:
            # Zeyrek'ten temel bilgileri al
            # Zeyrek'in lemma attribute'unu kullan
            if hasattr(analysis, 'lemma'):
                lemma = analysis.lemma
            else:
                # String'den çıkar: <(koşmak_Verb)(-)(koş:verbRoot...)>
                analysis_str = str(analysis)
                match = re.search(r'\((\w+):(?:verb|noun|adj)', analysis_str)
                lemma = match.group(1) if match else word
            
            pos = self._extract_pos(analysis)
            
            # Fiil değilse basit token döndür
            if pos != "VERB":
                return MorphToken(
                    word=word,
                    root=lemma,
                    pos=pos
                )
            
            # Fiil analizi
            tense = self._extract_tense(analysis)
            aspect = self._extract_aspect(analysis)
            mood = self._extract_mood(analysis)
            voice = self._extract_voice(analysis)
            polarity = self._extract_polarity(analysis)
            person = self._extract_person(analysis)
            
            # Zamansal değer hesapla
            temporal_value = TemporalMapper.get_discrete_temporal_value(
                tense, aspect, mood
            )
            
            # Süre tahmini
            duration = TemporalMapper.estimate_duration(lemma, tense)
            
            # Durum fiili mi?
            is_stative = TemporalMapper.is_stative_verb(lemma)
            
            return MorphToken(
                word=word,
                root=lemma,
                pos=pos,
                tense=tense,
                aspect=aspect,
                mood=mood,
                voice=voice,
                polarity=polarity,
                person=person,
                temporal_value=temporal_value,
                duration=duration,
                is_stative=is_stative,
                confidence=0.9  # Zeyrek güvenilir
            )
        
        except Exception as e:
            logger.debug(f"Zeyrek parse hatası ({word}): {e}")
            return None
    
    def _extract_pos(self, analysis: Any) -> str:
        """Part of speech çıkar"""
        # Zeyrek formatına göre uyarla
        
        pos_map = {
            'Verb': 'VERB',
            'Noun': 'NOUN',
            'Adj': 'ADJ',
            'Adv': 'ADV',
            'Pron': 'PRON',
            'Conj': 'CONJ',
            'Det': 'DET',
            'Num': 'NUM',
            'Punc': 'PUNCT',
        }
        
        # Try-except ile direkt erişim dene
        try:
            # Direkt attribute erişimi
            pos_value = analysis.pos
            logger.debug(f"POS attribute accessed: {pos_value} (type: {type(pos_value)})")
            
            # String ise direkt map'le
            if isinstance(pos_value, str):
                result = pos_map.get(pos_value, 'OTHER')
                logger.debug(f"  → Mapped to: {result}")
                return result
            else:
                # Başka tip ise string'e çevir
                pos_str = str(pos_value)
                result = pos_map.get(pos_str, 'OTHER')
                logger.debug(f"  → str({pos_value}) = {pos_str} → {result}")
                return result
        
        except AttributeError:
            logger.debug("POS attribute yok, string parse'a geçiliyor")
        
        # Fallback: String representation'dan çıkar
        analysis_str = str(analysis)
        logger.debug(f"POS from string representation: {analysis_str[:150]}")
        
        # Regex ile pos= kısmını bul
        import re
        pos_match = re.search(r"pos='(\w+)'", analysis_str)
        if pos_match:
            pos_value = pos_match.group(1)
            result = pos_map.get(pos_value, 'OTHER')
            logger.debug(f"  → Regex found: {pos_value} → {result}")
            return result
        
        # Son fallback: formatted field'ı kontrol et
        if 'Verb' in analysis_str and 'verbRoot' in analysis_str:
            logger.debug("  → Found 'Verb' and 'verbRoot' in string → VERB")
            return 'VERB'
        elif 'Noun' in analysis_str and ('nounRoot' in analysis_str or 'noun_S' in analysis_str):
            return 'NOUN'
        
        logger.warning(f"POS tespit edilemedi: {analysis_str[:150]}")
        return 'OTHER'
    
    def _extract_tense(self, analysis: Any) -> TenseType:
        """Zaman eki çıkar"""
        # Zeyrek'in morph feature'larını kontrol et
        features = str(analysis).lower()
        
        if 'past' in features:
            if 'narrative' in features or 'evidential' in features:
                return TenseType.PAST_NARRATIVE  # -miş
            return TenseType.PAST_DEFINITE       # -di
        elif 'future' in features or 'fut' in features:
            return TenseType.FUTURE              # -ecek
        elif 'prog' in features or 'pres' in features:
            if 'past' in features:
                return TenseType.PAST_PROGRESSIVE  # -yordu
            return TenseType.PROGRESSIVE           # -yor
        elif 'aor' in features:
            return TenseType.AORIST              # -r
        
        return TenseType.UNKNOWN
    
    def _extract_aspect(self, analysis: Any) -> AspectType:
        """Görünüş çıkar"""
        features = str(analysis).lower()
        
        if 'perf' in features or 'past' in features:
            return AspectType.PERFECTIVE         # Tamamlanmış
        elif 'prog' in features:
            return AspectType.IMPERFECTIVE       # Devam eden
        elif 'aor' in features:
            return AspectType.HABITUAL           # Alışkanlık
        elif 'fut' in features:
            return AspectType.PROSPECTIVE        # Gelecek
        
        return AspectType.UNKNOWN
    
    def _extract_mood(self, analysis: Any) -> MoodType:
        """Kip çıkar"""
        features = str(analysis).lower()
        
        if 'cond' in features:
            return MoodType.CONDITIONAL          # -se
        elif 'neces' in features or 'obl' in features:
            return MoodType.NECESSITATIVE        # -meli
        elif 'opt' in features or 'des' in features:
            return MoodType.OPTATIVE             # -e
        elif 'imp' in features:
            return MoodType.IMPERATIVE           # Emir
        
        return MoodType.INDICATIVE
    
    def _extract_voice(self, analysis: Any) -> VoiceType:
        """Çatı çıkar"""
        features = str(analysis).lower()
        
        if 'pass' in features:
            return VoiceType.PASSIVE             # -il
        elif 'caus' in features:
            return VoiceType.CAUSATIVE           # -dir
        elif 'reflex' in features or 'refl' in features:
            return VoiceType.REFLEXIVE           # -in
        elif 'recip' in features:
            return VoiceType.RECIPROCAL          # -iş
        
        return VoiceType.ACTIVE
    
    def _extract_polarity(self, analysis: Any) -> PolarityType:
        """Olumlu/Olumsuz çıkar"""
        features = str(analysis).lower()
        
        if 'neg' in features:
            return PolarityType.NEGATIVE         # -me
        return PolarityType.POSITIVE
    
    def _extract_person(self, analysis: Any) -> PersonType:
        """Şahıs eki çıkar"""
        features = str(analysis).lower()
        
        # Zeyrek person feature'ı
        if 'a1sg' in features or '1sg' in features:
            return PersonType.FIRST_SINGULAR
        elif 'a2sg' in features or '2sg' in features:
            return PersonType.SECOND_SINGULAR
        elif 'a3sg' in features or '3sg' in features:
            return PersonType.THIRD_SINGULAR
        elif 'a1pl' in features or '1pl' in features:
            return PersonType.FIRST_PLURAL
        elif 'a2pl' in features or '2pl' in features:
            return PersonType.SECOND_PLURAL
        elif 'a3pl' in features or '3pl' in features:
            return PersonType.THIRD_PLURAL
        
        return PersonType.THIRD_SINGULAR  # Varsayılan

