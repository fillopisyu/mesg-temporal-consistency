"""
Stanza Dependency Parser ile Özne Çıkarma
Stanford NLP tabanlı Türkçe dependency parsing
"""

import re
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass, field
from loguru import logger

# Lazy import
stanza = None
nlp_pipeline = None


@dataclass
class DependencyToken:
    """Dependency parse sonucu token"""
    id: int
    text: str
    lemma: str
    upos: str  # Universal POS tag
    deprel: str  # Dependency relation
    head: int  # Head token id
    feats: Dict[str, str] = field(default_factory=dict)


@dataclass
class ParsedSentence:
    """Parse edilmiş cümle"""
    text: str
    tokens: List[DependencyToken] = field(default_factory=list)
    root_verb: Optional[DependencyToken] = None
    subjects: List[DependencyToken] = field(default_factory=list)
    objects: List[DependencyToken] = field(default_factory=list)
    ner_entities: List[Tuple[str, str]] = field(default_factory=list)  # (text, entity_type)


class StanzaSubjectExtractor:
    """
    Stanza ile dependency parsing tabanlı özne çıkarma
    
    Avantajlar:
    - nsubj (nominal subject) ile doğru özne tespiti
    - Zarf (ADV) - Özne (NOUN/PROPN) ayrımı
    - Nesne (obj) tespiti
    """
    
    # Temporal expression'lar (özne olamaz!)
    TEMPORAL_WORDS = {
        'bugün', 'dün', 'yarın', 'şimdi', 'sonra', 'önce',
        'sabah', 'akşam', 'gece', 'öğlen', 'evvelsi', 'öbür',
        'geçen', 'gelecek', 'geçenlerde'
    }
    
    def __init__(self, download_if_missing: bool = True):
        """
        Args:
            download_if_missing: Model yoksa indir
        """
        self._nlp = None
        self._is_available = None
        self.download_if_missing = download_if_missing
        
    def _load_model(self):
        """Lazy model loading"""
        global stanza, nlp_pipeline
        
        if nlp_pipeline is not None:
            self._nlp = nlp_pipeline
            return
        
        try:
            import stanza as st
            stanza = st
            
            # Model var mı kontrol et
            try:
                self._nlp = stanza.Pipeline(
                    'tr', 
                    processors='tokenize,pos,lemma,depparse,ner',  # NER eklendi!
                    verbose=False,
                    download_method=None
                )
                nlp_pipeline = self._nlp
                self._is_available = True
                logger.info("Stanza Türkçe modeli yüklendi (NER enabled)")
            except Exception as e:
                if self.download_if_missing:
                    logger.info("Stanza modeli indiriliyor...")
                    stanza.download('tr', verbose=False)
                    self._nlp = stanza.Pipeline(
                        'tr',
                        processors='tokenize,pos,lemma,depparse,ner',  # NER eklendi!
                        verbose=False
                    )
                    nlp_pipeline = self._nlp
                    self._is_available = True
                else:
                    raise e
                    
        except ImportError:
            logger.warning("Stanza yüklü değil: pip install stanza")
            self._is_available = False
        except Exception as e:
            logger.error(f"Stanza yükleme hatası: {e}")
            self._is_available = False
    
    def is_available(self) -> bool:
        """Stanza kullanılabilir mi?"""
        if self._is_available is None:
            self._load_model()
        return self._is_available
    
    def parse_sentence(self, sentence: str) -> ParsedSentence:
        """
        Cümleyi parse et
        
        Returns:
            ParsedSentence with tokens, subjects, objects
        """
        if not self.is_available():
            return ParsedSentence(text=sentence)
        
        result = ParsedSentence(text=sentence)
        
        try:
            doc = self._nlp(sentence)
            
            for sent in doc.sentences:
                # NER entities çıkar
                for ent in sent.ents:
                    result.ner_entities.append((ent.text, ent.type))
                    logger.debug(f"NER: {ent.text} → {ent.type}")
                
                for word in sent.words:
                    # feats string olabilir, dict'e çevir
                    feats_dict = {}
                    if word.feats:
                        # "Case=Nom|Number=Sing" formatını parse et
                        if isinstance(word.feats, str):
                            for feat_pair in word.feats.split('|'):
                                if '=' in feat_pair:
                                    key, val = feat_pair.split('=', 1)
                                    feats_dict[key] = val
                        elif isinstance(word.feats, dict):
                            feats_dict = word.feats
                    
                    token = DependencyToken(
                        id=word.id,
                        text=word.text,
                        lemma=word.lemma,
                        upos=word.upos,
                        deprel=word.deprel,
                        head=word.head,
                        feats=feats_dict
                    )
                    result.tokens.append(token)
                    
                    # Root verb bul
                    if word.deprel == 'root' and word.upos == 'VERB':
                        result.root_verb = token
                    
                    # Subject bul (nsubj)
                    if word.deprel == 'nsubj':
                        # Temporal filtering
                        if word.text.lower() not in self.TEMPORAL_WORDS:
                            result.subjects.append(token)
                    
                    # Object bul (obj, obl)
                    if word.deprel in ['obj', 'obl']:
                        result.objects.append(token)
            
            logger.debug(
                f"Parse: '{sentence}' → "
                f"subjects={[s.text for s in result.subjects]}, "
                f"root={result.root_verb.text if result.root_verb else None}"
            )
            
        except Exception as e:
            logger.error(f"Parse hatası: {e}")
        
        return result
    
    def extract_subject(
        self, 
        sentence: str,
        verb_info: Optional[Dict] = None
    ) -> Tuple[List[str], str, float]:
        """
        Özne çıkar (dependency parsing ile)
        
        Args:
            sentence: Cümle
            verb_info: Zemberek fiil bilgisi (opsiyonel)
            
        Returns:
            (subject_list, subject_type, confidence)
        """
        parsed = self.parse_sentence(sentence)
        
        # 0. NER entities var mı? (EN GÜÇLÜ)
        if parsed.ner_entities:
            # Sadece PERSON entity'leri al
            person_entities = [text for text, etype in parsed.ner_entities if etype == 'PERSON']
            if person_entities:
                return person_entities, 'ner_person', 0.98
        
        # 1. nsubj var mı?
        if parsed.subjects:
            subjects = [s.text for s in parsed.subjects]
            
            # PROPN (özel isim) daha güvenilir
            propn_subjects = [s.text for s in parsed.subjects if s.upos == 'PROPN']
            if propn_subjects:
                return propn_subjects, 'nsubj_propn', 0.95
            
            return subjects, 'nsubj', 0.90
        
        # 2. Özne yok - gizli özne (null subject)
        # Zemberek'ten şahıs eki bilgisi kullan
        if verb_info and 'person' in verb_info:
            person = verb_info['person']
            person_map = {
                '1sg': 'Ben', '2sg': 'Sen', '3sg': 'O',
                '1pl': 'Biz', '2pl': 'Siz', '3pl': 'Onlar'
            }
            if person in person_map:
                return [person_map[person]], 'null_subject', 0.75
        
        # 3. Fallback olmayacak - NER bulamazsa entity yok demektir
        logger.debug(f"NER entity bulunamadı: {sentence}")
        
        # 4. Bulunamadı
        return [], 'unknown', 0.0
    
    def get_grammatical_relations(self, sentence: str) -> Dict:
        """
        Cümlenin gramer ilişkilerini çıkar
        
        Returns:
            {
                'subject': [...],
                'object': [...],
                'verb': ...,
                'temporal': [...],
                'tokens': [...]
            }
        """
        parsed = self.parse_sentence(sentence)
        
        # Temporal token'ları ayır
        temporals = []
        for token in parsed.tokens:
            if token.upos == 'ADV' or token.deprel == 'obl:tmod':
                temporals.append(token.text)
            elif token.text.lower() in self.TEMPORAL_WORDS:
                temporals.append(token.text)
        
        return {
            'subject': [s.text for s in parsed.subjects],
            'object': [o.text for o in parsed.objects],
            'verb': parsed.root_verb.text if parsed.root_verb else None,
            'temporal': temporals,
            'tokens': [(t.text, t.upos, t.deprel) for t in parsed.tokens]
        }


# Global instance (lazy)
_stanza_extractor = None


def get_stanza_extractor() -> StanzaSubjectExtractor:
    """Global Stanza extractor instance"""
    global _stanza_extractor
    if _stanza_extractor is None:
        _stanza_extractor = StanzaSubjectExtractor()
    return _stanza_extractor


# Convenience function
def extract_subject_stanza(sentence: str, verb_info: Dict = None) -> Tuple[List[str], str, float]:
    """Stanza ile özne çıkar"""
    return get_stanza_extractor().extract_subject(sentence, verb_info)
