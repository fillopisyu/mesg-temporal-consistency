"""
Semantic State-Action Compatibility Checker
============================================
Embedding-based approach for detecting state-action incompatibilities.

Instead of hardcoded keyword rules, this module uses:
1. Sentence embeddings to represent states and actions
2. Semantic similarity to detect incompatibilities
3. Pre-defined incompatible state-action prototypes
4. LLM-based coreference resolution for accurate subject tracking

This is more generalizable than keyword matching:
- "konuştu" and "sohbet etti" will both be detected as speech actions
- "doğdu" and "dünyaya geldi" will both trigger newborn state
"""

import numpy as np
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from loguru import logger

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    logger.warning("sentence-transformers not available, falling back to basic mode")

# LLM Coreference support
try:
    from src.graph.llm_coreference import LLMCoreferenceResolver, CachedLLMCoref
    LLM_COREF_AVAILABLE = True
except ImportError:
    LLM_COREF_AVAILABLE = False
    logger.info("LLM coreference not available, using basic subject tracking")


@dataclass
class StateActionIncompatibility:
    """Represents an incompatible state-action pair"""
    state_description: str
    state_examples: List[str]
    incompatible_actions: List[str]
    reason: str
    severity: str = 'critical'


class SemanticCompatibilityChecker:
    """
    Semantic-based state-action compatibility checker.
    
    Uses sentence embeddings to detect if an action is compatible
    with a given state, without relying on exact keyword matching.
    
    NEW: Supports LLM-based coreference resolution for accurate subject tracking.
    """
    
    def __init__(
        self, 
        model_name: str = 'paraphrase-multilingual-MiniLM-L12-v2',
        use_llm_coref: bool = True,
        llm_provider: str = "gemini"
    ):
        """
        Initialize the semantic checker.
        
        Args:
            model_name: Sentence transformer model to use
            use_llm_coref: Whether to use LLM-based coreference resolution
            llm_provider: LLM provider for coreference ("gemini" or "openai")
        """
        self.model = None
        self.model_name = model_name
        self.use_llm_coref = use_llm_coref and LLM_COREF_AVAILABLE
        
        # Initialize LLM coreference resolver
        self.coref_resolver = None
        if self.use_llm_coref:
            try:
                base_resolver = LLMCoreferenceResolver(provider=llm_provider)
                self.coref_resolver = CachedLLMCoref(base_resolver, cache_file="coref_cache.json")
                logger.info(f"LLM coreference enabled with {llm_provider}")
            except Exception as e:
                logger.warning(f"Failed to initialize LLM coreference: {e}")
                self.coref_resolver = None
        
        # State-action incompatibility definitions
        self._define_incompatibilities()
        
        # Precomputed embeddings cache
        self._state_embeddings = {}
        self._action_embeddings = {}
        
        # Initialize model
        self._init_model()
    
    def _init_model(self):
        """Initialize the sentence transformer model"""
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                logger.info(f"Loading sentence transformer: {self.model_name}")
                self.model = SentenceTransformer(self.model_name)
                self._precompute_embeddings()
                logger.info("Semantic checker initialized successfully")
            except Exception as e:
                logger.error(f"Failed to load model: {e}")
                self.model = None
        else:
            logger.warning("Running in fallback mode without embeddings")
    
    def _define_incompatibilities(self):
        """Define state-action incompatibility rules with semantic descriptions"""
        
        self.incompatibilities = [
            # NEWBORN / BABY
            StateActionIncompatibility(
                state_description="yeni doğmuş bebek",
                state_examples=[
                    "doğdu", "dünyaya geldi", "bebek olarak", "yeni doğmuş",
                    "doğum yaptı", "hayata gözlerini açtı"
                ],
                incompatible_actions=[
                    "konuştu", "sohbet etti", "cevap verdi", "bağırdı",
                    "yürüdü", "koştu", "zıpladı", "dans etti",
                    "araba kullandı", "motor sürdü", "bisiklete bindi",
                    "sınava girdi", "ders çalıştı", "okula gitti",
                    "iş başvurusu yaptı", "çalışmaya başladı",
                    "evlendi", "boşandı", "oy kullandı"
                ],
                reason="Yeni doğmuş bir bebek bu eylemi gerçekleştiremez",
                severity='critical'
            ),
            
            # RETIRED  
            StateActionIncompatibility(
                state_description="emekli olmuş kişi",
                state_examples=[
                    "emekli oldu", "emekliye ayrıldı", 
                    "çalışma hayatını bitirdi", "kariyerini sonlandırdı",
                    "emeklilik hayatına başladı", "emekli"
                ],
                incompatible_actions=[
                    "işe gitti", "mesaiye kaldı", "vardiyaya girdi",
                    "maaş bordrosu imzaladı", "toplantıya katıldı",
                    "terfi aldı", "performans değerlendirmesi yaptı",
                    "iş sözleşmesi imzaladı", "ofise gitti", "çalışmaya gitti"
                ],
                reason="Emekli bir kişi aktif çalışma eylemleri yapamaz",
                severity='high'
            ),
            
            # GRADUATED
            StateActionIncompatibility(
                state_description="mezun olmuş öğrenci",
                state_examples=[
                    "mezun oldu", "diplomasını aldı", "okulu bitirdi",
                    "eğitimini tamamladı", "üniversiteyi bitirdi",
                    "liseden mezun oldu", "fakülteden mezun oldu"
                ],
                incompatible_actions=[
                    "sınava girdi", "final sınavı oldu", "vize sınavına girdi",
                    "ders aldı", "derse girdi", "ödev yaptı",
                    "kayıt yeniledi", "ders seçimi yaptı", "okula gitti"
                ],
                reason="Mezun olduktan sonra öğrenci eylemleri gerçekleştirilemez",
                severity='high'
            ),
            
            # DIVORCED
            StateActionIncompatibility(
                state_description="boşanmış kişi",
                state_examples=[
                    "boşandı", "ayrıldı", "evliliği bitti",
                    "nikahı feshetti", "mahkeme kararıyla ayrıldı",
                    "boşanma davası kazandı"
                ],
                incompatible_actions=[
                    "evliliğini sürdürdü", "eşiyle yaşadı", "eşiyle tatile çıktı",
                    "evlilik yıldönümü kutladı", "nikah tazeledi",
                    "nikah yaptı", "evlendi", "düğün yaptı"
                ],
                reason="Boşanmış bir kişi evlilik eylemleri gerçekleştiremez",
                severity='high'
            ),
            
            # DEAD
            StateActionIncompatibility(
                state_description="ölmüş kişi",
                state_examples=[
                    "öldü", "vefat etti", "hayatını kaybetti",
                    "yaşamını yitirdi", "aramızdan ayrıldı",
                    "ölüm haberi geldi", "defnedildi"
                ],
                incompatible_actions=[
                    "konuştu", "yürüdü", "koştu", "güldü", "ağladı",
                    "yemek yedi", "su içti", "uyudu", "uyandı",
                    "çalıştı", "oynadı", "dans etti", "toplantıya katıldı"
                ],
                reason="Ölü bir kişi hiçbir eylem gerçekleştiremez",
                severity='critical'
            )
        ]
    
    def _precompute_embeddings(self):
        """Precompute embeddings for all state examples and incompatible actions"""
        if not self.model:
            return
        
        logger.info("Precomputing embeddings for state-action pairs...")
        
        for incomp in self.incompatibilities:
            # Embed state examples
            state_key = incomp.state_description
            state_texts = incomp.state_examples
            self._state_embeddings[state_key] = self.model.encode(state_texts)
            
            # Embed incompatible actions
            action_texts = incomp.incompatible_actions
            self._action_embeddings[state_key] = self.model.encode(action_texts)
        
        logger.info(f"Precomputed embeddings for {len(self.incompatibilities)} incompatibility rules")
    
    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        """Compute cosine similarity between two vectors"""
        return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
    
    def _get_max_similarity(self, query_emb: np.ndarray, reference_embs: np.ndarray) -> float:
        """Get maximum similarity between query and any reference embedding"""
        similarities = [self._cosine_similarity(query_emb, ref) for ref in reference_embs]
        return max(similarities) if similarities else 0.0
    
    def check_text(
        self, 
        text: str, 
        state_threshold: float = 0.82,   # Optimized for best F1
        action_threshold: float = 0.70,  # Balanced threshold
        use_coref: bool = True           # Use LLM coreference
    ) -> List[Dict]:
        """
        Check text for state-action incompatibilities using semantic similarity.
        
        IMPROVED APPROACH:
        1. Use LLM coreference to resolve subjects accurately
        2. Find the BEST matching state for the text (highest similarity)
        3. Only report violations for that state when SAME subject
        4. Use both full sentences and extracted key verbs
        5. Require very high state similarity (0.85+) to reduce false positives
        
        Args:
            text: Input text to analyze
            state_threshold: Minimum similarity to trigger a state
            action_threshold: Minimum similarity to detect an incompatible action
            use_coref: Whether to use LLM coreference resolution
            
        Returns:
            List of detected violations
        """
        violations = []
        
        if not self.model:
            # Fallback to basic keyword matching
            return self._fallback_check(text)
        
        # Split text into sentences
        sentences = [s.strip() for s in text.replace('!', '.').replace('?', '.').split('.') if s.strip()]
        
        if len(sentences) < 2:
            return violations
        
        # ==== LLM COREFERENCE RESOLUTION ====
        subjects = {}  # sentence_index -> subject
        if use_coref and self.coref_resolver:
            try:
                coref_results = self.coref_resolver.resolve(text)
                for idx, resolved in coref_results.items():
                    subjects[idx] = resolved.subject
                logger.debug(f"Coreference resolved: {subjects}")
            except Exception as e:
                logger.warning(f"Coreference failed: {e}, falling back to basic mode")
        
        # Embed all sentences
        sentence_embeddings = self.model.encode(sentences)
        
        # Also extract key verbs/phrases from sentences for better matching
        key_phrases = []
        for sent in sentences:
            # Extract verb-like words (simplified - words ending with Turkish verb suffixes)
            words = sent.split()
            key_words = [w for w in words if any(w.endswith(suffix) for suffix in ['du', 'dı', 'di', 'dü', 'tu', 'tı', 'ti', 'tü', 'muş', 'mış', 'miş', 'müş'])]
            key_phrases.append(' '.join(key_words) if key_words else sent)
        
        # Embed key phrases too
        key_phrase_embeddings = self.model.encode(key_phrases) if any(key_phrases) else sentence_embeddings
        
        # Blacklist - these words should NOT trigger retirement state
        retirement_blacklist = ['yoruldu', 'yorulmuş', 'yorul', 'dinlendi', 'dinlen']
        text_lower = text.lower()
        
        # Find the BEST matching state across all rules
        best_match = {
            'incomp': None,
            'state_idx': -1,
            'state_sim': 0,
            'action_idx': -1,
            'action_sim': 0
        }
        
        for incomp in self.incompatibilities:
            state_key = incomp.state_description
            state_embs = self._state_embeddings.get(state_key, [])
            action_embs = self._action_embeddings.get(state_key, [])
            
            if len(state_embs) == 0 or len(action_embs) == 0:
                continue
            
            # Skip retirement rule if blacklisted words are present
            if state_key == "emekli olmuş kişi":
                if any(bl in text_lower for bl in retirement_blacklist):
                    # Only allow if "emekli" is explicitly present
                    if "emekli" not in text_lower:
                        continue
            
            # Skip newborn rule if blacklisted words are present  
            if state_key == "yeni doğmuş bebek":
                newborn_blacklist = ['kendine geldi', 'ayıldı', 'uyandı']
                if any(bl in text_lower for bl in newborn_blacklist):
                    # Only allow if birth-related keywords are present
                    if not any(kw in text_lower for kw in ['doğdu', 'dünyaya geldi', 'bebek']):
                        continue
            
            # Skip death rule if common words that get confused
            if state_key == "ölmüş kişi":
                death_blacklist = ['dinlendi', 'oturdu', 'kalktı', 'yoruldu', 'uyudu']
                if any(bl in text_lower for bl in death_blacklist):
                    # Only allow if death-related keywords are present
                    if not any(kw in text_lower for kw in ['öldü', 'vefat', 'ölüm', 'hayatını kaybetti']):
                        continue
            
            # Find best state match for each sentence
            for i in range(len(sentences)):
                # Check both full sentence and key phrases
                sim_full = self._get_max_similarity(sentence_embeddings[i], state_embs)
                sim_key = self._get_max_similarity(key_phrase_embeddings[i], state_embs)
                state_sim = max(sim_full, sim_key)
                
                if state_sim >= state_threshold:
                    # Get the subject for state sentence (from coreference)
                    state_subject = subjects.get(i, None)
                    
                    # Check subsequent sentences for incompatible actions
                    for j in range(i + 1, len(sentences)):
                        # ==== COREFERENCE CHECK ====
                        # Only flag if SAME subject performs both state and action
                        action_subject = subjects.get(j, None)
                        if state_subject and action_subject:
                            # If different subjects, skip this pair
                            if state_subject.lower() != action_subject.lower():
                                logger.debug(f"Skipping: different subjects '{state_subject}' vs '{action_subject}'")
                                continue
                        
                        action_sim_full = self._get_max_similarity(sentence_embeddings[j], action_embs)
                        action_sim_key = self._get_max_similarity(key_phrase_embeddings[j], action_embs)
                        action_sim = max(action_sim_full, action_sim_key)
                        
                        if action_sim >= action_threshold:
                            # Calculate combined score - prioritize HIGHER state similarity
                            combined_score = state_sim * 0.6 + action_sim * 0.4
                            current_best = best_match['state_sim'] * 0.6 + best_match['action_sim'] * 0.4
                            
                            if combined_score > current_best:
                                best_match = {
                                    'incomp': incomp,
                                    'state_idx': i,
                                    'state_sim': state_sim,
                                    'action_idx': j,
                                    'action_sim': action_sim,
                                    'state_subject': state_subject,
                                    'action_subject': action_subject
                                }
        
        # Report only the best match (if any)
        if best_match['incomp'] is not None:
            incomp = best_match['incomp']
            subject_info = ""
            if best_match.get('state_subject'):
                subject_info = f" (Özne: {best_match['state_subject']})"
            
            violations.append({
                'rule_id': 'semantic_state_action_incompatibility',
                'severity': incomp.severity,
                'state': incomp.state_description,
                'state_sentence': sentences[best_match['state_idx']],
                'state_similarity': float(best_match['state_sim']),
                'action_sentence': sentences[best_match['action_idx']],
                'action_similarity': float(best_match['action_sim']),
                'subject': best_match.get('state_subject', 'unknown'),
                'reason': incomp.reason,
                'message': f"'{sentences[best_match['state_idx']]}' durumundan sonra '{sentences[best_match['action_idx']]}' eylemi uyumsuz{subject_info}: {incomp.reason}"
            })
        
        return violations
    
    def _fallback_check(self, text: str) -> List[Dict]:
        """Fallback keyword-based check when embeddings not available"""
        violations = []
        text_lower = text.lower()
        
        # Simple keyword patterns
        patterns = [
            {
                'state_keywords': ['doğdu', 'dünyaya geldi'],
                'action_keywords': ['konuştu', 'yürüdü', 'koştu', 'araba', 'sınav'],
                'message': 'Yeni doğmuş bebek bu eylemi yapamaz'
            },
            {
                'state_keywords': ['emekli oldu', 'emekliye ayrıldı'],
                'action_keywords': ['işe gitti', 'mesaiye', 'vardiya', 'toplantı'],
                'message': 'Emekli kişi çalışma eylemi yapamaz'
            },
            {
                'state_keywords': ['mezun oldu', 'diplomasını aldı'],
                'action_keywords': ['sınava girdi', 'ders aldı'],
                'message': 'Mezun öğrenci statüsünde eylem yapamaz'
            },
            {
                'state_keywords': ['boşandı', 'ayrıldı'],
                'action_keywords': ['evliliğini sürdürdü', 'eşiyle'],
                'message': 'Boşanmış kişi evlilik eylemi yapamaz'
            }
        ]
        
        for pattern in patterns:
            has_state = any(kw in text_lower for kw in pattern['state_keywords'])
            has_action = any(kw in text_lower for kw in pattern['action_keywords'])
            
            if has_state and has_action:
                violations.append({
                    'rule_id': 'fallback_keyword_check',
                    'severity': 'high',
                    'message': pattern['message']
                })
        
        return violations
    
    def analyze_compatibility(
        self, 
        state_text: str, 
        action_text: str
    ) -> Tuple[bool, float, str]:
        """
        Analyze if a specific action is compatible with a state.
        
        Args:
            state_text: Description of the state
            action_text: Description of the action
            
        Returns:
            Tuple of (is_compatible, confidence, reason)
        """
        if not self.model:
            return True, 0.0, "Model not available"
        
        state_emb = self.model.encode([state_text])[0]
        action_emb = self.model.encode([action_text])[0]
        
        for incomp in self.incompatibilities:
            state_key = incomp.state_description
            state_embs = self._state_embeddings.get(state_key, [])
            action_embs = self._action_embeddings.get(state_key, [])
            
            if len(state_embs) == 0:
                continue
            
            state_sim = self._get_max_similarity(state_emb, state_embs)
            
            if state_sim >= 0.6:
                action_sim = self._get_max_similarity(action_emb, action_embs)
                
                if action_sim >= 0.55:
                    confidence = (state_sim + action_sim) / 2
                    return False, confidence, incomp.reason
        
        return True, 1.0, "Compatible"


# Singleton instance
_checker_instance = None

def get_semantic_checker(use_llm_coref: bool = False) -> SemanticCompatibilityChecker:
    """Get or create the semantic checker singleton"""
    global _checker_instance
    if _checker_instance is None:
        # Default: coreference disabled for stability
        _checker_instance = SemanticCompatibilityChecker(use_llm_coref=use_llm_coref)
    return _checker_instance


def check_semantic_compatibility(text: str, use_coref: bool = False) -> List[Dict]:
    """
    Convenience function to check text for semantic incompatibilities.
    
    Args:
        text: Input text to analyze
        use_coref: Whether to use LLM coreference (default: False for stability)
        
    Returns:
        List of detected violations
    """
    checker = get_semantic_checker(use_llm_coref=False)  # Always disabled by default
    return checker.check_text(text, use_coref=use_coref)
