"""
EVIDENTIAL (-mIş/-DI) Consistency Checker
==========================================
Türkçe'de evidential (tanıklık) tutarlılığını kontrol eder.

Problem:
- "-mIş" (duyum/rivayet): Konuşan görmemiş, duymuş
- "-DI" (kesin geçmiş): Konuşan bizzat şahit olmuş

Tutarsızlık örnekleri:
- "Ben gördüm. Ali gelmiş." → 1. şahıs kesin, sonra duyum = INCONSISTENT
- "Ali gelmiş. Ben de gördüm." → Önce duyum, sonra tanıklık = INCONSISTENT  
- "Ali gelmiş. Ayşe de gelmiş." → Tutarlı duyum = CONSISTENT
- "Ali geldi. Ayşe de geldi." → Tutarlı kesin = CONSISTENT

Yaklaşım:
1. -mIş vs -DI suffix detection
2. Şahıs analizi (1. şahıs = tanıklık beklenir)
3. Tutarlılık kuralları
"""

import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from loguru import logger

# Zeyrek Morphology
try:
    from zeyrek import MorphAnalyzer
    ZEYREK_AVAILABLE = True
except ImportError:
    ZEYREK_AVAILABLE = False


@dataclass
class EvidentialResult:
    """Result of evidential analysis"""
    label: str  # CONSISTENT, INCONSISTENT, AMBIGUOUS
    confidence: float
    tense_pattern: str  # "MIS-MIS", "DI-DI", "MIS-DI", "DI-MIS"
    reason: str
    details: Dict


class EvidentialChecker:
    """
    Evidential consistency checker for Turkish.
    
    Detects:
    1. First person + evidential contradiction (Ben gördüm + gelmiş)
    2. Mixed evidential-definite patterns
    3. Temporal uncertainty from evidential usage
    """
    
    def __init__(self):
        """Initialize the evidential checker"""
        # Initialize Zeyrek
        self.morph = None
        if ZEYREK_AVAILABLE:
            try:
                self.morph = MorphAnalyzer()
                logger.info("EVIDENTIAL: Zeyrek morphology initialized")
            except Exception as e:
                logger.warning(f"EVIDENTIAL: Failed to init Zeyrek: {e}")
        
        # Evidential suffixes (-mIş) - both Turkish and ASCII variants
        self.evidential_suffixes = [
            'miş', 'mış', 'muş', 'müş',
            'mis', 'mıs', 'mus', 'müs',  # ASCII variants
            'ymış', 'ymiş', 'ymuş', 'ymüş',
            'ymis', 'ymıs', 'ymus', 'ymüs',  # ASCII variants
            'mişler', 'mışlar', 'muşlar', 'müşler',
            'misler', 'mıslar', 'muslar', 'müsler',  # ASCII variants
            'mişti', 'mıştı', 'muştu', 'müştü',
            'misti', 'mıstı', 'mustu', 'müstü'  # ASCII variants
        ]
        
        # Definite past suffixes (-DI) - both Turkish and ASCII variants
        self.definite_suffixes = [
            'di', 'dı', 'du', 'dü',
            'ti', 'tı', 'tu', 'tü',
            'diler', 'dılar', 'dular', 'düler',
            'tiler', 'tılar', 'tular', 'tüler'
        ]
        
        # First person markers (speaker = witness) - both Turkish and ASCII
        self.first_person_markers = [
            'ben ', 'biz ', 
            'gördüm', 'gördük', 'yaptım', 'yaptık',
            'gordum', 'gorduk', 'yaptim', 'yaptik',  # ASCII variants
            'gittim', 'gittik', 'geldim', 'geldik',
            'söyledim', 'söyledik', 'duydum', 'duyduk',
            'soyledim', 'soyledik',  # ASCII variants
            'izledim', 'izledik', 'okudum', 'okuduk'
        ]
        
        # Reporting verbs (usually with evidential)
        self.reporting_verbs = [
            'demiş', 'söylemiş', 'anlatmış', 'bildirmiş',
            'duymuş', 'öğrenmiş', 'duyulmuş'
        ]
    
    def check_text(self, text: str) -> EvidentialResult:
        """
        Check text for evidential consistency.
        
        Args:
            text: Input Turkish text
            
        Returns:
            EvidentialResult with label and analysis
        """
        sentences = self._split_sentences(text)
        
        if len(sentences) < 2:
            return EvidentialResult(
                label='CONSISTENT',
                confidence=1.0,
                tense_pattern='SINGLE',
                reason='Tek cümle, evidential kontrolü gerekmiyor',
                details={}
            )
        
        # Analyze each sentence
        sentence_analysis = []
        for sent in sentences:
            analysis = self._analyze_sentence(sent)
            sentence_analysis.append(analysis)
        
        # Check for same-verb different-tense contradiction (Ali geldi. Gelmiş.)
        same_verb_result = self._check_same_verb_contradiction(sentences, sentence_analysis)
        if same_verb_result:
            return same_verb_result
        
        # Check for first person tense contradiction (Ben gördüm. Görmüşüm.)
        fp_tense_result = self._check_first_person_tense_contradiction(sentences, sentence_analysis)
        if fp_tense_result:
            return fp_tense_result
        
        # Check for first person + evidential contradiction
        fp_result = self._check_first_person_contradiction(text, sentences, sentence_analysis)
        if fp_result:
            return fp_result
        
        # Check for mixed evidential patterns
        mixed_result = self._check_mixed_patterns(sentences, sentence_analysis)
        if mixed_result:
            return mixed_result
        
        # Determine overall pattern
        pattern = self._get_pattern(sentence_analysis)
        
        return EvidentialResult(
            label='CONSISTENT',
            confidence=0.8,
            tense_pattern=pattern,
            reason='Evidential kullanımı tutarlı',
            details={'sentence_analysis': sentence_analysis}
        )
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        pattern = r'(?<=[.!?])\s+'
        sentences = re.split(pattern, text.strip())
        return [s.strip() for s in sentences if s.strip()]
    
    def _analyze_sentence(self, sentence: str) -> Dict:
        """Analyze a single sentence for evidential markers"""
        sent_lower = sentence.lower()
        
        # Check for evidential (-mIş)
        has_evidential = any(sent_lower.endswith(suf) or f'{suf} ' in sent_lower or f'{suf}.' in sent_lower 
                           for suf in self.evidential_suffixes)
        
        # Also check word-by-word
        words = sent_lower.replace('.', ' ').replace(',', ' ').split()
        for word in words:
            if any(word.endswith(suf) for suf in self.evidential_suffixes):
                has_evidential = True
                break
        
        # Check for definite past (-DI)
        has_definite = any(sent_lower.endswith(suf) or f'{suf} ' in sent_lower or f'{suf}.' in sent_lower
                         for suf in self.definite_suffixes)
        
        for word in words:
            if any(word.endswith(suf) for suf in self.definite_suffixes):
                has_definite = True
                break
        
        # Check for first person
        has_first_person = any(marker in sent_lower for marker in self.first_person_markers)
        
        # Check for reporting verbs
        has_reporting = any(verb in sent_lower for verb in self.reporting_verbs)
        
        # Determine tense type
        if has_evidential and not has_definite:
            tense_type = 'EVIDENTIAL'
        elif has_definite and not has_evidential:
            tense_type = 'DEFINITE'
        elif has_evidential and has_definite:
            tense_type = 'MIXED'
        else:
            tense_type = 'UNKNOWN'
        
        return {
            'sentence': sentence,
            'tense_type': tense_type,
            'has_evidential': has_evidential,
            'has_definite': has_definite,
            'has_first_person': has_first_person,
            'has_reporting': has_reporting
        }
    
    def _check_first_person_contradiction(self, text: str, sentences: List[str], 
                                          analysis: List[Dict]) -> Optional[EvidentialResult]:
        """
        Check for first person + evidential contradiction.
        
        Rule: If speaker uses 1st person (witnessed), they can't use evidential for same event.
        Example: "Ben gördüm. Ali gelmiş." = INCONSISTENT
        """
        text_lower = text.lower()
        
        # Find first person sentences
        fp_indices = [i for i, a in enumerate(analysis) if a['has_first_person']]
        
        # Find evidential sentences
        evid_indices = [i for i, a in enumerate(analysis) if a['tense_type'] == 'EVIDENTIAL']
        
        # Check for contradiction
        for fp_idx in fp_indices:
            for evid_idx in evid_indices:
                # First person followed by evidential about same topic
                if fp_idx < evid_idx:
                    # Check if they're about the same entity
                    return EvidentialResult(
                        label='INCONSISTENT',
                        confidence=0.85,
                        tense_pattern='FP-EVID',
                        reason='Birinci şahıs tanıklık sonrası evidential (-mIş) tutarsız. Konuşan olayı gördüyse duyum kipini kullanamaz.',
                        details={
                            'first_person_sentence': sentences[fp_idx],
                            'evidential_sentence': sentences[evid_idx]
                        }
                    )
                # Evidential followed by first person (less strict but still problematic)
                elif evid_idx < fp_idx:
                    return EvidentialResult(
                        label='INCONSISTENT',
                        confidence=0.75,
                        tense_pattern='EVID-FP',
                        reason='Önce duyum (-mIş) sonra birinci şahıs tanıklık - tutarsız. Eğer konuşan olayı gördüyse neden önce duyum kullandı?',
                        details={
                            'evidential_sentence': sentences[evid_idx],
                            'first_person_sentence': sentences[fp_idx]
                        }
                    )
        
        return None
    
    def _check_same_verb_contradiction(self, sentences: List[str], 
                                       analysis: List[Dict]) -> Optional[EvidentialResult]:
        """
        Check if same verb root is used with different tenses BY SAME SUBJECT.
        
        Rule: "Ali geldi. Gelmiş." = INCONSISTENT (implied same subject)
        But: "Ali geldi. Ayşe gelmiş." = AMBIGUOUS (different subjects)
        
        Linguistic basis: If you witnessed an event (geldi), you cannot later
        report it as hearsay (gelmiş) - this is evidential contradiction.
        """
        # Common Turkish proper names (simplified detection)
        turkish_names = [
            'ali', 'ayşe', 'ayse', 'mehmet', 'ahmet', 'fatma', 'zeynep', 
            'mustafa', 'emine', 'hasan', 'hüseyin', 'ibrahim', 'ömer', 
            'elif', 'merve', 'burak', 'emre', 'can', 'deniz', 'ece'
        ]
        
        # Extract subjects from sentences
        def get_subject(sent):
            words = sent.lower().replace('.', '').replace(',', '').split()
            for word in words:
                if word in turkish_names:
                    return word
            if 'ben' in words:
                return 'ben'
            if 'biz' in words:
                return 'biz'
            return None  # Unknown/implicit subject
        
        subjects = [get_subject(sent) for sent in sentences]
        
        # Extract verb roots from each sentence
        verb_roots = []
        for sent in sentences:
            words = sent.lower().replace('.', '').replace(',', '').split()
            roots = []
            for word in words:
                root = self._extract_verb_root(word)
                if root:
                    roots.append(root)
            verb_roots.append(roots)
        
        # Check for same verb with different tenses
        for i, (sent_i, analysis_i) in enumerate(zip(sentences, analysis)):
            for j, (sent_j, analysis_j) in enumerate(zip(sentences, analysis)):
                if i >= j:
                    continue
                    
                # Check if tenses are different
                type_i = analysis_i['tense_type']
                type_j = analysis_j['tense_type']
                
                if type_i in ['DEFINITE', 'EVIDENTIAL'] and type_j in ['DEFINITE', 'EVIDENTIAL']:
                    if type_i != type_j:
                        # Check for common verb roots
                        common_roots = set(verb_roots[i]) & set(verb_roots[j])
                        if common_roots:
                            # Check subjects
                            subj_i = subjects[i]
                            subj_j = subjects[j]
                            
                            # Different explicit subjects = AMBIGUOUS
                            if subj_i and subj_j and subj_i != subj_j:
                                # Don't return INCONSISTENT, let mixed_patterns handle it
                                continue
                            
                            # Same subject or implicit = INCONSISTENT
                            return EvidentialResult(
                                label='INCONSISTENT',
                                confidence=0.9,
                                tense_pattern='SAME-VERB-DIFF-TENSE',
                                reason=f'Aynı fiil kökü ({list(common_roots)[0]}) farklı kiplerle kullanılmış. '
                                       f'Bir olay hem kesin (-DI) hem duyum (-mIş) olamaz.',
                                details={
                                    'sentence_1': sent_i,
                                    'sentence_2': sent_j,
                                    'common_roots': list(common_roots),
                                    'tense_1': type_i,
                                    'tense_2': type_j,
                                    'subject_1': subj_i,
                                    'subject_2': subj_j
                                }
                            )
        
        return None
    
    def _extract_verb_root(self, word: str) -> Optional[str]:
        """
        Extract verb root from a Turkish word by removing common suffixes.
        
        This is a simplified approach - for production, use Zeyrek morphology.
        """
        # Common Turkish verb suffixes to remove
        suffixes = [
            # Evidential
            'mişler', 'mışlar', 'muşlar', 'müşler',
            'miş', 'mış', 'muş', 'müş',
            'mis', 'mıs', 'mus', 'müs',
            # Definite past
            'diler', 'dılar', 'dular', 'düler',
            'tiler', 'tılar', 'tular', 'tüler',
            'di', 'dı', 'du', 'dü',
            'ti', 'tı', 'tu', 'tü',
            # First person
            'dim', 'dım', 'dum', 'düm',
            'tim', 'tım', 'tum', 'tüm',
            'mişim', 'mışım', 'muşum', 'müşüm',
        ]
        
        for suffix in sorted(suffixes, key=len, reverse=True):
            if word.endswith(suffix) and len(word) > len(suffix) + 1:
                return word[:-len(suffix)]
        
        return None
    
    def _check_first_person_tense_contradiction(self, sentences: List[str], 
                                                 analysis: List[Dict]) -> Optional[EvidentialResult]:
        """
        Check for first person using both -DI and -MIŞ for same action.
        
        Rule: "Ben gördüm. Görmüşüm." = INCONSISTENT
        If I witnessed something (gördüm), I cannot also say I heard about it (görmüşüm).
        
        Linguistic basis: First person markers with evidential indicate surprise/realization,
        but using both definite and evidential for same verb is contradictory.
        """
        # First person definite markers
        fp_definite = [
            'gördüm', 'gordum', 'gördük', 'gorduk',
            'duydum', 'duyduk',
            'yaptım', 'yaptim', 'yaptık', 'yaptik',
            'gittim', 'gittik',
            'geldim', 'geldik',
            'aldım', 'aldim', 'aldık', 'aldik',
            'baktım', 'baktim', 'baktık', 'baktik',
            'yazdım', 'yazdim', 'yazdık', 'yazdik',
            'konuştum', 'konustum', 'konuştuk', 'konustuk',
        ]
        
        # First person evidential markers  
        fp_evidential = [
            'görmüşüm', 'gormusum', 'görmüşüz', 'gormusuz',
            'duymuşum', 'duymusum', 'duymuşuz', 'duymusuz',  # duymusum eklendi
            'yapmışım', 'yapmisim', 'yapmışız', 'yapmisiz',
            'gitmişim', 'gitmisim', 'gitmişiz', 'gitmisiz',
            'gelmişim', 'gelmisim', 'gelmişiz', 'gelmisiz',
            'almışım', 'almisim', 'almışız', 'almisiz',
            'bakmışım', 'bakmisim', 'bakmışız', 'bakmisiz',
            'yazmışım', 'yazmisim', 'yazmışız', 'yazmisiz',
            'konuşmuşum', 'konusmusum', 'konuşmuşuz', 'konusmusuz',
        ]
        
        text_lower = ' '.join(sentences).lower()
        
        # Check if both definite and evidential first person exist
        has_fp_def = any(marker in text_lower for marker in fp_definite)
        has_fp_evid = any(marker in text_lower for marker in fp_evidential)
        
        if has_fp_def and has_fp_evid:
            return EvidentialResult(
                label='INCONSISTENT',
                confidence=0.9,
                tense_pattern='FP-DEF-EVID',
                reason='Birinci şahıs hem kesin geçmiş (-DI) hem rivayet (-mIş) kullanmış. '
                       'Aynı kişi bir olayı hem bizzat görüp hem de duyum olarak aktaramaz.',
                details={
                    'has_first_person_definite': has_fp_def,
                    'has_first_person_evidential': has_fp_evid
                }
            )
        
        return None
    
    def _check_mixed_patterns(self, sentences: List[str], 
                              analysis: List[Dict]) -> Optional[EvidentialResult]:
        """
        Check for problematic mixed evidential patterns.
        
        Some patterns are ambiguous, not necessarily inconsistent.
        """
        tense_types = [a['tense_type'] for a in analysis]
        
        # Count types
        evid_count = tense_types.count('EVIDENTIAL')
        def_count = tense_types.count('DEFINITE')
        
        # Mixed pattern: some evidential, some definite
        if evid_count > 0 and def_count > 0:
            # This is AMBIGUOUS - speaker mixing witnessed and reported events
            return EvidentialResult(
                label='AMBIGUOUS',
                confidence=0.7,
                tense_pattern='MIXED',
                reason='Kesin geçmiş (-DI) ve duyum kipi (-mIş) karışık kullanılmış. Zamansal sıralama belirsiz.',
                details={
                    'evidential_count': evid_count,
                    'definite_count': def_count,
                    'sentence_types': tense_types
                }
            )
        
        return None
    
    def _get_pattern(self, analysis: List[Dict]) -> str:
        """Get overall tense pattern"""
        types = [a['tense_type'] for a in analysis]
        
        if all(t == 'EVIDENTIAL' for t in types):
            return 'ALL-EVID'
        elif all(t == 'DEFINITE' for t in types):
            return 'ALL-DEF'
        elif 'EVIDENTIAL' in types and 'DEFINITE' in types:
            return 'MIXED'
        else:
            return 'UNKNOWN'


# Singleton instance
_evidential_checker = None

def get_evidential_checker() -> EvidentialChecker:
    """Get or create evidential checker singleton"""
    global _evidential_checker
    if _evidential_checker is None:
        _evidential_checker = EvidentialChecker()
    return _evidential_checker


def check_evidential(text: str) -> EvidentialResult:
    """
    Convenience function to check evidential consistency.
    
    Args:
        text: Input Turkish text
        
    Returns:
        EvidentialResult with label and analysis
    """
    checker = get_evidential_checker()
    return checker.check_text(text)
