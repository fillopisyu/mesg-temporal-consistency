"""NLP tabanlı bilgi çıkarıcılar - spaCy/Stanza ile dependency parsing"""

from typing import List, Optional, Tuple, Dict
from loguru import logger

try:
    import spacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False
    logger.warning("spaCy bulunamadı. pip install spacy-tr-model")

try:
    import stanza
    STANZA_AVAILABLE = True
except ImportError:
    STANZA_AVAILABLE = False


class DependencyBasedExtractor:
    """
    Dependency parsing ile özne, nesne, ilişki çıkarma
    
    Türkçe dependency tags:
    - nsubj: nominal subject (özne)
    - obj: direct object (nesne)
    - iobj: indirect object (dolaylı nesne)
    - obl: oblique (yer/zaman tamlayıcısı)
    """
    
    def __init__(self, backend='spacy'):
        """
        Args:
            backend: 'spacy' veya 'stanza'
        """
        self.backend = backend
        self.nlp = None
        
        if backend == 'spacy' and SPACY_AVAILABLE:
            self._init_spacy()
        elif backend == 'stanza' and STANZA_AVAILABLE:
            self._init_stanza()
        else:
            logger.warning(f"NLP backend '{backend}' kullanılamıyor. Fallback'e geçiliyor.")
    
    def _init_spacy(self):
        """spaCy Türkçe modelini yükle"""
        try:
            # Türkçe transformer modeli (en iyi)
            self.nlp = spacy.load("tr_core_news_trf")
            logger.info("spaCy TR transformer modeli yüklendi")
        except OSError:
            try:
                # Alternatif: lg modeli
                self.nlp = spacy.load("tr_core_news_lg")
                logger.info("spaCy TR large modeli yüklendi")
            except OSError:
                logger.error("spaCy Türkçe modeli yok. Kurulum: python -m spacy download tr_core_news_trf")
    
    def _init_stanza(self):
        """Stanza Türkçe modelini yükle"""
        try:
            self.nlp = stanza.Pipeline('tr', processors='tokenize,mwt,pos,lemma,depparse')
            logger.info("Stanza TR modeli yüklendi")
        except Exception as e:
            logger.error(f"Stanza yüklenemedi: {e}")
    
    def is_available(self) -> bool:
        """NLP modeli kullanılabilir mi?"""
        return self.nlp is not None
    
    def extract_subject(self, sentence: str) -> Optional[Dict]:
        """
        Dependency parsing ile özne çıkar
        
        Returns:
            {
                'text': 'Ali',
                'lemma': 'Ali',
                'pos': 'PROPN',
                'head_verb': 'koştu',
                'dependency': 'nsubj'
            }
        """
        if not self.is_available():
            return None
        
        doc = self.nlp(sentence)
        
        if self.backend == 'spacy':
            return self._extract_subject_spacy(doc)
        elif self.backend == 'stanza':
            return self._extract_subject_stanza(doc)
    
    def _extract_subject_spacy(self, doc) -> Optional[Dict]:
        """spaCy'den özne çıkar"""
        for token in doc:
            # nsubj: nominal subject
            # nsubj:pass: passive subject
            if token.dep_ in ['nsubj', 'nsubj:pass', 'nsubjpass']:
                return {
                    'text': token.text,
                    'lemma': token.lemma_,
                    'pos': token.pos_,
                    'head_verb': token.head.text,
                    'dependency': token.dep_,
                    'index': token.i
                }
        
        return None
    
    def _extract_subject_stanza(self, doc) -> Optional[Dict]:
        """Stanza'dan özne çıkar"""
        for sent in doc.sentences:
            for word in sent.words:
                if word.deprel in ['nsubj', 'nsubj:pass']:
                    return {
                        'text': word.text,
                        'lemma': word.lemma,
                        'pos': word.upos,
                        'head_verb': sent.words[word.head - 1].text if word.head > 0 else None,
                        'dependency': word.deprel,
                        'index': word.id - 1
                    }
        
        return None
    
    def extract_relations(self, sentence: str) -> List[Dict]:
        """
        Cümledeki tüm dependency ilişkilerini çıkar
        
        Returns:
            [
                {
                    'source': 'Ali',
                    'relation': 'nsubj',
                    'target': 'koştu',
                    'source_pos': 'PROPN',
                    'target_pos': 'VERB'
                },
                ...
            ]
        """
        if not self.is_available():
            return []
        
        doc = self.nlp(sentence)
        relations = []
        
        if self.backend == 'spacy':
            for token in doc:
                if token.dep_ != 'ROOT':
                    relations.append({
                        'source': token.text,
                        'relation': token.dep_,
                        'target': token.head.text,
                        'source_pos': token.pos_,
                        'target_pos': token.head.pos_,
                        'source_lemma': token.lemma_,
                        'target_lemma': token.head.lemma_
                    })
        
        elif self.backend == 'stanza':
            for sent in doc.sentences:
                for word in sent.words:
                    if word.deprel != 'root':
                        head = sent.words[word.head - 1] if word.head > 0 else None
                        if head:
                            relations.append({
                                'source': word.text,
                                'relation': word.deprel,
                                'target': head.text,
                                'source_pos': word.upos,
                                'target_pos': head.upos,
                                'source_lemma': word.lemma,
                                'target_lemma': head.lemma
                            })
        
        return relations
    
    def extract_temporal_modifiers(self, sentence: str) -> List[Dict]:
        """
        Zaman belirten ifadeleri dependency'den çıkar
        
        Dependency tags:
        - obl:tmod: temporal oblique (zaman tamlayıcısı)
        - advmod:tmod: temporal adverbial modifier
        """
        if not self.is_available():
            return []
        
        doc = self.nlp(sentence)
        temporal_mods = []
        
        if self.backend == 'spacy':
            for token in doc:
                # Zaman tamlayıcıları
                if 'tmod' in token.dep_ or token.dep_ == 'obl':
                    # Zaman ifadesi mi kontrol et
                    if self._is_temporal_word(token.text):
                        temporal_mods.append({
                            'text': token.text,
                            'lemma': token.lemma_,
                            'head_verb': token.head.text,
                            'type': token.dep_
                        })
        
        return temporal_mods
    
    def _is_temporal_word(self, word: str) -> bool:
        """Kelime zaman bildiriyor mu?"""
        temporal_words = {
            'dün', 'bugün', 'yarın', 'sabah', 'akşam', 'öğle', 'gece',
            'önce', 'sonra', 'evvel', 'şimdi', 'şu an',
            'hafta', 'ay', 'yıl', 'gün', 'saat', 'dakika'
        }
        return word.lower() in temporal_words
    
    def extract_causal_relations(self, sentence: str) -> List[Dict]:
        """
        Nedensellik ilişkileri çıkar (dependency'den)
        
        Türkçe'de:
        - advcl: adverbial clause (bağlı cümle)
        - mark: subordinating conjunction marker (çünkü, için)
        """
        if not self.is_available():
            return []
        
        doc = self.nlp(sentence)
        causal_rels = []
        
        if self.backend == 'spacy':
            # "çünkü", "için" gibi işaretleyicileri bul
            for token in doc:
                if token.dep_ == 'mark' and token.text.lower() in ['çünkü', 'için', 'dolayısıyla']:
                    # Bu token bir nedensellik bağlacı
                    # Head'i (bağlı cümle) ve onun head'i (ana cümle) al
                    clause = token.head
                    main_clause = clause.head
                    
                    causal_rels.append({
                        'marker': token.text,
                        'cause': clause.text,
                        'effect': main_clause.text,
                        'direction': 'backward' if token.text == 'çünkü' else 'forward'
                    })
        
        return causal_rels
    
    def visualize_dependencies(self, sentence: str, output_file: str = None):
        """Dependency tree'yi görselleştir (debug için)"""
        if not self.is_available() or self.backend != 'spacy':
            return
        
        from spacy import displacy
        
        doc = self.nlp(sentence)
        
        if output_file:
            # HTML olarak kaydet
            html = displacy.render(doc, style='dep', page=True)
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html)
            logger.info(f"Dependency tree kaydedildi: {output_file}")
        else:
            # Console'da göster
            displacy.serve(doc, style='dep')


# Global instance (convenience)
_default_extractor = None


def get_dependency_extractor(backend='spacy') -> DependencyBasedExtractor:
    """Global extractor instance'ı al"""
    global _default_extractor
    if _default_extractor is None:
        _default_extractor = DependencyBasedExtractor(backend=backend)
    return _default_extractor










