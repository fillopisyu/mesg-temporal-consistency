"""
PRODROP (Pro-drop Resolution) Checker
======================================
Türkçe'de özne düşürme (pro-drop) tutarlılığını kontrol eder.

Problem:
- "Ali geldi. Gitti." → Kim gitti? Ali mi? (tek özne = CONSISTENT)
- "Ali ve Ayşe geldi. Gitti." → Kim gitti? Belirsiz (AMBIGUOUS)
- "Ali geldi. Ayşe gitti." → Farklı özneler (CONSISTENT)

Yaklaşım:
1. LLM ile özne çözümleme
2. Zeyrek ile fiil şahıs eki analizi (tekil/çoğul)
3. Belirsizlik tespiti (birden fazla olası özne)
"""

import os
import re
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from loguru import logger

# LLM Coreference - direct import to avoid heavy dependencies
try:
    import importlib.util
    
    # Load llm_coreference directly (bypasses src/graph/__init__ which loads transformers)
    coref_path = os.path.join(os.path.dirname(__file__), '..', 'graph', 'llm_coreference.py')
    spec = importlib.util.spec_from_file_location("llm_coreference", coref_path)
    llm_coreference = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(llm_coreference)
    
    LLMCoreferenceResolver = llm_coreference.LLMCoreferenceResolver
    LLM_AVAILABLE = True
except Exception as e:
    LLM_AVAILABLE = False
    logger.info(f"LLM coreference not available: {e}")

# Zeyrek Morphology
try:
    from zeyrek import MorphAnalyzer
    ZEYREK_AVAILABLE = True
except ImportError:
    ZEYREK_AVAILABLE = False


@dataclass
class ProdropResult:
    """Result of pro-drop analysis"""
    label: str  # CONSISTENT, INCONSISTENT, AMBIGUOUS
    confidence: float
    subjects: List[str]
    reason: str
    details: Dict


class ProdropChecker:
    """
    Pro-drop resolution checker for Turkish.
    
    Detects:
    1. Subject ambiguity (multiple possible referents)
    2. Subject-verb agreement violations
    3. Unresolvable null subjects
    """
    
    def __init__(self, llm_provider: str = "openrouter"):
        """Initialize the pro-drop checker"""
        self.llm_provider = llm_provider
        
        # Initialize LLM coreference
        self.coref_resolver = None
        if LLM_AVAILABLE:
            try:
                self.coref_resolver = LLMCoreferenceResolver(provider=llm_provider)
                logger.info("PRODROP: LLM coreference initialized")
            except Exception as e:
                logger.warning(f"PRODROP: Failed to init LLM coref: {e}")
        
        # Initialize Zeyrek
        self.morph = None
        if ZEYREK_AVAILABLE:
            try:
                self.morph = MorphAnalyzer()
                logger.info("PRODROP: Zeyrek morphology initialized")
            except Exception as e:
                logger.warning(f"PRODROP: Failed to init Zeyrek: {e}")
        
        # Ambiguity markers (multiple possible subjects)
        self.ambiguity_markers = [
            ' ve ', ' ile ', ' veya ', ' ya da ',
            'ikisi', 'üçü', 'hepsi', 'birlikte'
        ]
        
        # Plural markers in verbs
        self.plural_suffixes = ['ler', 'lar', 'diler', 'dılar', 'tiler', 'tılar']
    
    def check_text(self, text: str) -> ProdropResult:
        """
        Check text for pro-drop consistency.
        
        Args:
            text: Input Turkish text
            
        Returns:
            ProdropResult with label and analysis
        """
        sentences = self._split_sentences(text)
        
        if len(sentences) < 2:
            return ProdropResult(
                label='CONSISTENT',
                confidence=1.0,
                subjects=[],
                reason='Tek cümle, pro-drop kontrolü gerekmiyor',
                details={}
            )
        
        # Step 1: LLM ile özne çözümleme
        subjects = self._resolve_subjects(text, sentences)
        
        # Step 2: Belirsizlik kontrolü
        ambiguity_result = self._check_ambiguity(text, sentences, subjects)
        if ambiguity_result:
            return ambiguity_result
        
        # Step 3: Fiil-özne uyumu kontrolü
        agreement_result = self._check_verb_agreement(text, sentences, subjects)
        if agreement_result:
            return agreement_result
        
        # Default: Tutarlı
        return ProdropResult(
            label='CONSISTENT',
            confidence=0.8,
            subjects=subjects,
            reason='Özneler tutarlı şekilde çözümlendi',
            details={'resolved_subjects': subjects}
        )
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        pattern = r'(?<=[.!?])\s+'
        sentences = re.split(pattern, text.strip())
        return [s.strip() for s in sentences if s.strip()]
    
    def _resolve_subjects(self, text: str, sentences: List[str]) -> List[str]:
        """Resolve subjects using LLM coreference"""
        if self.coref_resolver:
            try:
                results = self.coref_resolver.resolve(text)
                return [results[i].subject for i in range(len(sentences)) if i in results]
            except Exception as e:
                logger.warning(f"PRODROP: Coref failed: {e}")
        
        # Fallback: Extract first noun from each sentence
        subjects = []
        for sent in sentences:
            subject = self._extract_subject_fallback(sent)
            subjects.append(subject)
        return subjects
    
    def _extract_subject_fallback(self, sentence: str) -> str:
        """Fallback subject extraction"""
        words = sentence.split()
        skip_words = {'sonra', 'önce', 'daha', 'şimdi', 'bugün', 'dün', 
                      'ardından', 'hemen', 'ancak', 'fakat', 'ama', 've'}
        
        for word in words:
            clean = word.strip('.,!?;:')
            if clean and clean.lower() not in skip_words:
                if clean[0].isupper() and len(clean) > 1:
                    return clean
        return 'bilinmiyor'
    
    def _check_ambiguity(self, text: str, sentences: List[str], subjects: List[str]) -> Optional[ProdropResult]:
        """Check for subject ambiguity"""
        text_lower = text.lower()
        
        # Check 1: Multiple entity markers
        has_multi_marker = any(marker in text_lower for marker in self.ambiguity_markers)
        
        # Check 2: Multiple different explicit subjects in first sentence
        first_sent_lower = sentences[0].lower()
        multi_subject_pattern = r'\b(\w+)\s+ve\s+(\w+)\b'
        multi_match = re.search(multi_subject_pattern, first_sent_lower)
        
        # Check 3: Unresolved subjects
        unresolved = sum(1 for s in subjects if s == 'bilinmiyor')
        
        # Check 4: Subject continuity broken
        explicit_subjects = [s for s in subjects if s != 'bilinmiyor']
        unique_subjects = set(s.lower() for s in explicit_subjects)
        
        # Ambiguity conditions
        if has_multi_marker and len(sentences) > 1:
            # "Ali ve Ayşe geldi. Gitti." - kim gitti belirsiz
            second_has_explicit = self._has_explicit_subject(sentences[1])
            if not second_has_explicit:
                return ProdropResult(
                    label='AMBIGUOUS',
                    confidence=0.9,
                    subjects=subjects,
                    reason='Çoklu özne var, ikinci cümlede özne düşürülmüş - kim belirsiz',
                    details={
                        'ambiguity_marker': True,
                        'multi_match': multi_match.groups() if multi_match else None
                    }
                )
        
        # "bilinmiyor" subjects indicate ambiguity
        if unresolved > 0 and len(sentences) > 1:
            return ProdropResult(
                label='AMBIGUOUS',
                confidence=0.7,
                subjects=subjects,
                reason=f'{unresolved} cümlenin öznesi çözümlenemedi',
                details={'unresolved_count': unresolved}
            )
        
        return None
    
    def _has_explicit_subject(self, sentence: str) -> bool:
        """Check if sentence has an explicit subject"""
        words = sentence.split()
        if not words:
            return False
        
        skip_words = {'sonra', 'önce', 'daha', 'şimdi', 'bugün', 'dün',
                      'ardından', 'hemen', 'ancak', 'fakat', 'ama', 've', 'o', 'bu'}
        
        first_word = words[0].strip('.,!?;:')
        return first_word[0].isupper() if first_word else False
    
    def _check_verb_agreement(self, text: str, sentences: List[str], subjects: List[str]) -> Optional[ProdropResult]:
        """Check subject-verb number agreement"""
        if not self.morph:
            return None
        
        # This would use Zeyrek to check:
        # - Plural subject + singular verb = inconsistent
        # - etc.
        # For now, use simple heuristic
        
        text_lower = text.lower()
        
        # Check for plural subject + singular verb
        has_plural_subject = ' ve ' in text_lower or 'ler ' in text_lower or 'lar ' in text_lower
        
        for sent in sentences[1:]:  # Check non-first sentences
            sent_lower = sent.lower()
            # Singular verb endings (oversimplified)
            singular_endings = ['dı.', 'di.', 'du.', 'dü.', 'tı.', 'ti.', 'tu.', 'tü.']
            has_singular_verb = any(sent_lower.endswith(e) for e in singular_endings)
            
            if has_plural_subject and has_singular_verb:
                return ProdropResult(
                    label='AMBIGUOUS',
                    confidence=0.6,
                    subjects=subjects,
                    reason='Çoğul özne ile tekil fiil - özne belirsiz',
                    details={'plural_subject': True, 'singular_verb': True}
                )
        
        return None


# Singleton instance
_prodrop_checker = None

def get_prodrop_checker() -> ProdropChecker:
    """Get or create pro-drop checker singleton"""
    global _prodrop_checker
    if _prodrop_checker is None:
        _prodrop_checker = ProdropChecker(llm_provider="openrouter")
    return _prodrop_checker


def check_prodrop(text: str) -> ProdropResult:
    """
    Convenience function to check pro-drop consistency.
    
    Args:
        text: Input Turkish text
        
    Returns:
        ProdropResult with label and analysis
    """
    checker = get_prodrop_checker()
    return checker.check_text(text)
