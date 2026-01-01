"""
Geliştirilmiş Coreference Resolver - Candidate Scoring
Gramer rolü + uzaklık + semantik uyum ile aday puanlama
"""

import re
from typing import List, Optional, Dict, Tuple
from dataclasses import dataclass, field
from loguru import logger


@dataclass
class Candidate:
    """Coreference adayı"""
    name: str
    sentence_idx: int
    deprel: str = ""  # nsubj, obj, obl, etc.
    pos: str = ""  # PROPN, NOUN, PRON
    entity_type: str = ""  # PERSON, ORG, LOC
    is_animate: bool = True
    score: float = 0.0
    
    def __repr__(self):
        return f"Candidate({self.name}, sent={self.sentence_idx}, score={self.score:.2f})"


@dataclass
class ScoringContext:
    """Puanlama için bağlam bilgisi"""
    current_sentence_idx: int
    verb_text: str = ""
    verb_person: str = ""  # 1sg, 2sg, 3sg, etc.
    verb_requires_animate: bool = True


class CandidateScorer:
    """
    Coreference aday puanlama sistemi
    
    Scoring faktörleri:
    1. Gramer rolü: nsubj +2, obj +1, obl +0.5
    2. Uzaklık: yakın cümle +2, uzak 0
    3. Morfoloji uyumu: person eşleşmesi +1
    4. Semantik uyum: animate fiil + animate entity +1
    """
    
    # Gramer rolü puanları
    DEPREL_SCORES = {
        'nsubj': 2.0,
        'obj': 1.0,
        'obl': 0.5,
        'iobj': 0.5,
        'nmod': 0.3,
    }
    
    # Animate gerektiren fiiller
    ANIMATE_VERBS = {
        'gül', 'ağla', 'koş', 'yürü', 'konuş', 'düşün', 'uyu',
        'ye', 'iç', 'oku', 'yaz', 'çalış', 'oyna', 'söyle', 'bak',
        'dinle', 'anla', 'öğren', 'unut', 'hatırla', 'sev', 'iste'
    }
    
    # Inanimate varlıklar (nesne olabilir)
    INANIMATE_WORDS = {
        'kapı', 'masa', 'sandalye', 'ev', 'araba', 'kitap', 'kalem',
        'telefon', 'bilgisayar', 'pencere', 'duvar', 'oda', 'sokak'
    }
    
    def __init__(self, max_candidates: int = 3, ambiguity_threshold: float = 0.5):
        """
        Args:
            max_candidates: En fazla kaç aday düşünülsün
            ambiguity_threshold: İlk iki aday arasındaki fark bu kadar küçükse ambiguous
        """
        self.max_candidates = max_candidates
        self.ambiguity_threshold = ambiguity_threshold
    
    def score_candidates(
        self, 
        candidates: List[Candidate], 
        context: ScoringContext
    ) -> Tuple[Optional[Candidate], bool]:
        """
        Adayları puanla ve en iyisini seç
        
        Args:
            candidates: Aday listesi
            context: Puanlama bağlamı
            
        Returns:
            (best_candidate, is_ambiguous)
        """
        if not candidates:
            return None, False
        
        for c in candidates:
            c.score = self._compute_score(c, context)
        
        # Sırala (yüksekten düşüğe)
        candidates.sort(key=lambda x: x.score, reverse=True)
        
        # En iyi n aday
        top_candidates = candidates[:self.max_candidates]
        
        logger.debug(f"Scored candidates: {top_candidates}")
        
        # Ambiguity kontrolü
        if len(top_candidates) >= 2:
            score_diff = top_candidates[0].score - top_candidates[1].score
            if score_diff < self.ambiguity_threshold:
                logger.debug(f"Ambiguous: {top_candidates[0].name} vs {top_candidates[1].name}")
                return top_candidates[0], True  # En iyi ama belirsiz
        
        return top_candidates[0], False
    
    def _compute_score(self, candidate: Candidate, context: ScoringContext) -> float:
        """Tek bir aday için skor hesapla"""
        score = 0.0
        
        # 1. Gramer rolü (+0-2)
        deprel_score = self.DEPREL_SCORES.get(candidate.deprel, 0.0)
        score += deprel_score
        
        # 2. Uzaklık (max +2, exponential decay)
        distance = context.current_sentence_idx - candidate.sentence_idx
        if distance == 0:
            distance_score = 2.0  # Aynı cümle
        elif distance == 1:
            distance_score = 1.5  # Bir önceki
        elif distance <= 3:
            distance_score = 1.0  # Yakın
        else:
            distance_score = 0.5  # Uzak
        score += distance_score
        
        # 3. Morfoloji uyumu (+0-1)
        if self._person_matches(context.verb_person, candidate):
            score += 1.0
        
        # 4. Semantik uyum (animate/inanimate) (+0-1)
        verb_root = self._get_verb_root(context.verb_text)
        if verb_root in self.ANIMATE_VERBS:
            # Fiil animate gerektiriyor
            if candidate.is_animate:
                score += 1.0
            else:
                score -= 0.5  # Penaltı
        
        # 5. Entity type bonus
        if candidate.entity_type == 'PERSON':
            score += 0.5
        
        return score
    
    def _person_matches(self, verb_person: str, candidate: Candidate) -> bool:
        """Şahıs eki uyumu kontrol et"""
        if not verb_person:
            return True  # Bilgi yoksa varsayılan olarak uyumlu
        
        # 3sg/3pl → herhangi bir 3. şahıs entity uyumlu
        if verb_person in ['3sg', '3pl']:
            # Normal isimler 3. şahıs
            if candidate.pos in ['PROPN', 'NOUN']:
                return True
        
        # 1sg → "Ben" uyumlu
        if verb_person == '1sg' and candidate.name.lower() == 'ben':
            return True
        
        # 2sg → "Sen" uyumlu
        if verb_person == '2sg' and candidate.name.lower() == 'sen':
            return True
        
        return False
    
    def _get_verb_root(self, verb_text: str) -> str:
        """Fiil kökünü basitçe çıkar"""
        if not verb_text:
            return ""
        
        # Basit suffix stripping
        verb_lower = verb_text.lower()
        for suffix in ['dı', 'di', 'du', 'dü', 'tı', 'ti', 'tu', 'tü',
                       'yor', 'mış', 'miş', 'muş', 'müş', 'acak', 'ecek']:
            if verb_lower.endswith(suffix):
                return verb_lower[:-len(suffix)]
        
        return verb_lower


class EnhancedCoreferenceResolver:
    """
    Geliştirilmiş Coreference Resolver
    Candidate scoring + ambiguity detection
    """
    
    # Zamirler
    PRONOUNS = {
        'ben': '1sg', 'sen': '2sg', 'o': '3sg',
        'biz': '1pl', 'siz': '2pl', 'onlar': '3pl',
        'bu': '3sg', 'şu': '3sg', 'bunlar': '3pl', 'şunlar': '3pl'
    }
    
    PERSON_TO_PRONOUN = {
        '1sg': 'Ben', '2sg': 'Sen', '3sg': 'O',
        '1pl': 'Biz', '2pl': 'Siz', '3pl': 'Onlar'
    }
    
    def __init__(
        self, 
        use_stanza: bool = True,
        ambiguity_threshold: float = 0.5
    ):
        self.scorer = CandidateScorer(ambiguity_threshold=ambiguity_threshold)
        self.use_stanza = use_stanza
        
        # State
        self.candidates: List[Candidate] = []
        self.sentence_idx = 0
        
        # Stanza parser (opsiyonel)
        self._stanza = None
        if use_stanza:
            try:
                from .stanza_parser import get_stanza_extractor
                self._stanza = get_stanza_extractor()
            except:
                logger.warning("Stanza yüklenemedi, basit mode kullanılacak")
    
    def reset(self):
        """State sıfırla"""
        self.candidates = []
        self.sentence_idx = 0
    
    def process_sentence(
        self, 
        sentence: str, 
        verb_person: str = ""
    ) -> Tuple[Optional[str], str, float, bool]:
        """
        Cümleyi işle ve özneyi çözümle
        
        Args:
            sentence: Cümle
            verb_person: Fiilin şahıs eki (Zemberek'ten)
            
        Returns:
            (resolved_name, resolution_type, confidence, is_ambiguous)
        """
        
        # 1. Cümledeki varlıkları çıkar
        sentence_entities = self._extract_entities(sentence)
        
        # 2. Açık özne var mı?
        explicit_subjects = [e for e in sentence_entities if e.deprel == 'nsubj']
        
        if explicit_subjects:
            # Açık özne var → kaydet ve döndür
            best = explicit_subjects[0]
            
            # Candidate olarak kaydet
            self.candidates.append(Candidate(
                name=best.name,
                sentence_idx=self.sentence_idx,
                deprel='nsubj',
                pos=best.pos,
                entity_type=best.entity_type,
                is_animate=best.is_animate
            ))
            
            self.sentence_idx += 1
            return best.name, 'explicit', 0.95, False
        
        # 3. Gizli özne → candidate scoring
        if not self.candidates:
            # Hiç aday yok → Zemberek'ten çıkar
            if verb_person:
                pronoun = self.PERSON_TO_PRONOUN.get(verb_person, 'O')
                self.sentence_idx += 1
                return pronoun, 'null_subject_inferred', 0.70, False
            
            self.sentence_idx += 1
            return None, 'unknown', 0.0, False
        
        # 4. Scoring
        context = ScoringContext(
            current_sentence_idx=self.sentence_idx,
            verb_person=verb_person
        )
        
        best, is_ambiguous = self.scorer.score_candidates(
            self.candidates.copy(), 
            context
        )
        
        self.sentence_idx += 1
        
        if best:
            confidence = 0.85 if not is_ambiguous else 0.55
            return best.name, 'coreference', confidence, is_ambiguous
        
        return None, 'unknown', 0.0, False
    
    def _extract_entities(self, sentence: str) -> List[Candidate]:
        """Cümleden varlıkları çıkar"""
        entities = []
        
        # Stanza ile
        if self._stanza and self._stanza.is_available():
            parsed = self._stanza.parse_sentence(sentence)
            
            for token in parsed.tokens:
                if token.upos in ['PROPN', 'NOUN', 'PRON']:
                    is_animate = token.text.lower() not in self.scorer.INANIMATE_WORDS
                    entities.append(Candidate(
                        name=token.text,
                        sentence_idx=self.sentence_idx,
                        deprel=token.deprel,
                        pos=token.upos,
                        is_animate=is_animate
                    ))
        else:
            # Fallback: Basit pattern
            words = sentence.split()
            for word in words:
                clean = re.sub(r'[.,!?;:\'"()]', '', word)
                if clean and clean[0].isupper():
                    entities.append(Candidate(
                        name=clean,
                        sentence_idx=self.sentence_idx,
                        deprel='nsubj',  # Varsayım
                        pos='PROPN'
                    ))
        
        return entities


# Convenience function
def get_enhanced_coreference_resolver() -> EnhancedCoreferenceResolver:
    """Enhanced coreference resolver instance oluştur"""
    return EnhancedCoreferenceResolver()
