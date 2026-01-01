"""
spaCy-based Subject Extractor
Dependency parsing ve NER ile geliştirilmiş özne çıkarıcı
"""

from typing import Tuple, Optional
from loguru import logger

try:
    import spacy
    from spacy.language import Language
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False
    logger.warning("spaCy yüklü değil. pip install spacy ile kurun.")


class SpacySubjectExtractor:
    """
    spaCy ile geliştirilmiş özne çıkarıcı
    
    Özellikler:
    - Dependency parsing (nsubj detection)
    - Named Entity Recognition (PERSON)
    - POS tagging (PROPN)
    - Temporal expression filtering
    """
    
    def __init__(self, model_name: str = "tr_core_news_lg"):
        """
        Args:
            model_name: spaCy Türkçe model adı
                       Seçenekler: tr_core_news_lg (önerilen), tr_core_news_md, tr_core_news_sm
        """
        self.model_name = model_name
        self.nlp = None
        self.available = False
        
        if SPACY_AVAILABLE:
            try:
                self._load_model()
                self.available = True
            except Exception as e:
                logger.error(f"spaCy model yüklenemedi: {e}")
                logger.info("Türkçe model'i indirin: python -m spacy download tr_core_news_trf")
        else:
            logger.warning("spaCy kullanılamıyor. Fallback SubjectExtractor kullanılacak.")
    
    def _load_model(self):
        """spaCy Türkçe modelini yükle"""
        logger.info(f"spaCy Türkçe modeli yükleniyor: {self.model_name}")
        self.nlp = spacy.load(self.model_name)
        logger.info("spaCy modeli yüklendi")
    
    def is_available(self) -> bool:
        """Model kullanılabilir mi?"""
        return self.available
    
    def is_temporal_expression(self, text: str) -> bool:
        """
        Verilen metin temporal expression mı?
        (Bugün, dün, yarın gibi - özne olamaz!)
        
        Args:
            text: Kontrol edilecek metin
            
        Returns:
            True ise temporal expression
        """
        if not self.is_available():
            return False
        
        try:
            doc = self.nlp(text)
            
            for token in doc:
                # DATE veya TIME entity mi?
                if token.ent_type_ in ['DATE', 'TIME', 'TEMPORAL']:
                    return True
                
                # Temporal modifier mi? (dependency)
                if 'tmod' in token.dep_:  # obl:tmod, advmod:tmod
                    return True
            
            # Bilinen temporal kelimeler (fallback)
            temporal_keywords = ['bugün', 'dün', 'yarın', 'evvelsi', 'öbür']
            if text.lower() in temporal_keywords:
                return True
            
            return False
        
        except Exception as e:
            logger.debug(f"Temporal check hatası: {e}")
            return False
    
    def extract_subject(
        self,
        sentence: str,
        verb_token=None
    ) -> Tuple[Optional[str], str, float]:
        """
        Cümleden özneyi çıkar (spaCy ile)
        
        Args:
            sentence: Analiz edilecek cümle
            verb_token: Morfoloji'den gelen fiil (opsiyonel)
            
        Returns:
            (subject_name, subject_type, confidence)
            subject_type: 'spacy_dep', 'spacy_ner', 'spacy_pos', 'unknown'
        """
        if not self.is_available():
            return None, 'unavailable', 0.0
        
        try:
            doc = self.nlp(sentence)
            
            # Strateji 1: Dependency parsing - nsubj (Nominal Subject)
            for token in doc:
                if token.dep_ == "nsubj":
                    # Temporal expression değilse
                    if not self.is_temporal_expression(token.text):
                        logger.debug(f"✅ spaCy nsubj: '{token.text}'")
                        return token.text, 'spacy_dep', 0.95
            
            # Strateji 2: Named Entity Recognition (PERSON)
            for ent in doc.ents:
                if ent.label_ == "PERSON":
                    logger.debug(f"✅ spaCy NER: '{ent.text}' (PERSON)")
                    return ent.text, 'spacy_ner', 0.90
            
            # Strateji 3: Proper Noun (PROPN)
            for token in doc:
                if token.pos_ == "PROPN":
                    # Temporal expression değilse
                    if not self.is_temporal_expression(token.text):
                        logger.debug(f"✅ spaCy PROPN: '{token.text}'")
                        return token.text, 'spacy_pos', 0.80
            
            # Strateji 4: İlk noun (fallback)
            for token in doc:
                if token.pos_ == "NOUN" and not self.is_temporal_expression(token.text):
                    logger.debug(f"⚠️ spaCy NOUN fallback: '{token.text}'")
                    return token.text, 'spacy_noun', 0.60
            
            # Bulunamadı
            logger.debug("❌ spaCy özne bulamadı")
            return None, 'unknown', 0.0
        
        except Exception as e:
            logger.error(f"spaCy extraction hatası: {e}")
            return None, 'error', 0.0
    
    def get_entities(self, sentence: str) -> list:
        """
        Cümledeki tüm entity'leri al (NER)
        
        Returns:
            [{'text': '...', 'label': 'PERSON/GPE/ORG/...', 'start': int, 'end': int}]
        """
        if not self.is_available():
            return []
        
        try:
            doc = self.nlp(sentence)
            entities = []
            
            for ent in doc.ents:
                entities.append({
                    'text': ent.text,
                    'label': ent.label_,
                    'start': ent.start_char,
                    'end': ent.end_char
                })
            
            return entities
        
        except Exception as e:
            logger.error(f"NER hatası: {e}")
            return []


# Global instance (lazy loading)
_spacy_extractor = None


def get_spacy_extractor() -> SpacySubjectExtractor:
    """Global spaCy extractor instance"""
    global _spacy_extractor
    if _spacy_extractor is None:
        _spacy_extractor = SpacySubjectExtractor()
    return _spacy_extractor


# Convenience function
def extract_subject_with_spacy(sentence: str) -> Tuple[Optional[str], str, float]:
    """
    Convenience function - spaCy ile özne çıkar
    
    Returns:
        (subject, type, confidence)
    """
    extractor = get_spacy_extractor()
    return extractor.extract_subject(sentence)
