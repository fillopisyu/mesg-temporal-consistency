"""
Durum Tespiti Modülü - LLM'SİZ ÇALIŞIR!

Yeni strateji (PDF'e uygun):
1. Morfolojik kök analizi (öldü → öl → ölü)
2. Exact phrase match
3. Semantic similarity (sentence embeddings)
4. Commonsense KB (action → effect)

Artık LLM'e bağımlı DEĞİL!
"""

from typing import List, Dict, Optional
from loguru import logger

try:
    from transformers import pipeline
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logger.warning("transformers bulunamadı.")


class MLStateDetector:
    """
    ML ile durum tespiti - 3 katmanlı yaklaşım:
    
    1. Zero-shot classification: Cümle durum bildiriyor mu?
    2. Text generation: Hangi durumu bildiriyor?
    3. Semantic similarity: Bilinen durumlarla karşılaştır
    """
    
    # Türkçe durum kategorileri
    STATE_CATEGORIES = {
        'fiziksel': ['yorgun', 'dinlenmiş', 'hasta', 'sağlıklı', 'yaralı', 'ölü', 'canlı', 'tok', 'aç'],
        'duygusal': ['mutlu', 'üzgün', 'kızgın', 'korkmuş', 'heyecanlı', 'sakin', 'gergin'],
        'bilişsel': ['kafası karışık', 'net düşünen', 'yorgun', 'uyanık', 'dalgın'],
        'sosyal': ['yalnız', 'arkadaş canlısı', 'utangaç', 'özgüvenli'],
    }
    
    # Kritik durumlar (mantıksal kısıtlar için)
    CRITICAL_STATES = {
        'ölü': {'permanent': True, 'prevents_all_actions': True},
        'bitkisel hayatta': {'permanent': False, 'prevents_most_actions': True},
        'baygın': {'permanent': False, 'prevents_most_actions': True},
        'uyuyor': {'permanent': False, 'prevents_some_actions': True},
    }
    
    def __init__(self, model_name: str = "dbmdz/bert-base-turkish-cased"):
        """
        Args:
            model_name: Base BERT modeli
        """
        self.model_name = model_name
        self.classifier = None
        self.available = False
        
        if TRANSFORMERS_AVAILABLE:
            try:
                self._load_model()
                self.available = True
            except Exception as e:
                logger.error(f"ML state detector yüklenemedi: {e}")
        else:
            logger.warning("ML state detector kullanılamıyor. Fallback pattern kullanılacak.")
    
    def _load_model(self):
        """Zero-shot classification modeli yükle"""
        logger.info(f"ML State Detector yükleniyor: {self.model_name}")
        
        self.classifier = pipeline(
            "zero-shot-classification",
            model=self.model_name,
            device=0 if torch.cuda.is_available() else -1
        )
        
        logger.info("ML State Detector yüklendi")
    
    def is_available(self) -> bool:
        """Model kullanılabilir mi?"""
        return self.available
    
    def detect_state(
        self,
        sentence: str,
        threshold: float = 0.4  # Düşürdük: 0.6 → 0.4
    ) -> Optional[Dict]:
        """
        Cümleden durum tespit et (ML-based)
        
        Args:
            sentence: "Ali yoruldu", "Ayşe öldü", "Mehmet can verdi"
            threshold: Minimum confidence
            
        Returns:
            {
                'state_name': 'yorgun',
                'category': 'fiziksel',
                'confidence': 0.87,
                'is_critical': False,
                'source': 'ml_zero_shot'
            }
        """
        if not self.is_available():
            return None
        
        try:
            # Adım 1: Kategorize et (fiziksel, duygusal, vs.)
            all_states = []
            for category, states in self.STATE_CATEGORIES.items():
                all_states.extend(states)
            
            logger.debug(f"ML state detection: '{sentence}' → {len(all_states)} candidates")
            
            # Zero-shot: Hangi durum bu cümleyle en alakalı?
            result = self.classifier(
                sentence,
                candidate_labels=all_states,
                hypothesis_template="Bu cümlede kişi {} durumundadır.",
                multi_label=False
            )
            
            # En yüksek skorlu durum
            top_state = result['labels'][0]
            top_score = result['scores'][0]
            
            logger.debug(
                f"  Top 3: {list(zip(result['labels'][:3], result['scores'][:3]))}"
            )
            
            if top_score < threshold:
                logger.warning(
                    f"ML state detection düşük confidence: {top_score:.2f} "
                    f"(threshold={threshold}), top_state={top_state}"
                )
                return None
            
            # Kategoriyi bul
            category = None
            for cat, states in self.STATE_CATEGORIES.items():
                if top_state in states:
                    category = cat
                    break
            
            # Kritik durum mu?
            is_critical = top_state in self.CRITICAL_STATES
            critical_info = self.CRITICAL_STATES.get(top_state, {})
            
            return {
                'state_name': top_state,
                'category': category or 'diğer',
                'confidence': top_score,
                'is_critical': is_critical,
                'is_permanent': critical_info.get('permanent', False),
                'source': 'ml_zero_shot',
                'all_scores': dict(zip(result['labels'][:5], result['scores'][:5]))
            }
        
        except Exception as e:
            logger.error(f"ML state detection hatası: {e}")
            return None
    
    def infer_state_from_action(
        self,
        action_verb: str,
        context: str = ""
    ) -> Optional[Dict]:
        """
        Eylemden durumu çıkar (semantic)
        
        Örnek:
        - "öl" → "ölü"
        - "yorul" → "yorgun"
        - "can ver" → "ölü" (semantic similarity)
        
        Args:
            action_verb: Fiil kökü
            context: Bağlam (opsiyonel)
            
        Returns:
            Durum bilgisi veya None
        """
        if not self.is_available():
            return None
        
        # Eylemin sonucunu tahmin et
        prompt = f"Bir kişi {action_verb} yaptı."
        if context:
            prompt = context
        
        return self.detect_state(prompt)


class HybridStateDetector:
    """
    Hybrid Durum Dedektörü - LLM'SİZ!
    
    YENİ STRATEJİ (PDF'e uygun):
    1. Semantic detector (morfolojik + exact + embeddings)
    2. Pattern matching (fallback)
    3. Commonsense KB (action → effect)
    
    LLM KULLANMIYOR - local model ile çalışır!
    """
    
    def __init__(self, use_llm: bool = False):  # Default: LLM KAPALI
        """
        Args:
            use_llm: LLM kullan mı? (Artık default FALSE!)
        """
        # ═══════════════════════════════════════════════════════════
        # YENİ: Semantic State Detector (Embeddings - Local, Ücretsiz)
        # ═══════════════════════════════════════════════════════════
        self.semantic_detector = None
        try:
            from .semantic_state_detector import UnifiedStateDetector
            self.semantic_detector = UnifiedStateDetector()
            logger.info("✅ Semantic State Detector yüklendi (LLM'siz)")
        except Exception as e:
            logger.warning(f"Semantic detector yüklenemedi: {e}")
        
        # LLM detector (artık opsiyonel, default KAPALI)
        self.llm_detector = None
        if use_llm:
            try:
                from ..llm import get_llm_state_extractor
                self.llm_detector = get_llm_state_extractor()
            except Exception as e:
                logger.warning(f"LLM extractor yüklenemedi: {e}")
        
        # Fallback için pattern detector
        from .extractors import RelationExtractor
        self.pattern_detector = RelationExtractor()
        
        # Commonsense KB (eski versiyon - fallback)
        from .relation_detector import CommonsenseKnowledgeBase
        self.kb = CommonsenseKnowledgeBase()
        
        # Mode belirleme
        if self.semantic_detector:
            self.mode = 'semantic'
        elif self.llm_detector and self.llm_detector.is_available():
            self.mode = 'llm'
        else:
            self.mode = 'pattern'
        
        logger.info(f"HybridStateDetector başlatıldı (mode={self.mode})")
    
    def detect(
        self,
        sentence: str,
        action_verb: Optional[str] = None
    ) -> Optional[Dict]:
        """
        Hybrid state detection - LLM'SİZ!
        
        Öncelik sırası:
        1. Semantic detector (embeddings + morfoloji)
        2. Pattern matching
        3. Commonsense KB
        4. LLM (sadece açıkça istenirse)
        
        Args:
            sentence: Cümle
            action_verb: Fiil kökü (opsiyonel)
            
        Returns:
            State bilgisi
        """
        results = []
        
        # ═══════════════════════════════════════════════════════════
        # YÖNTEMİ 1: SEMANTIC DETECTOR (ÖNCELİKLİ - LLM'siz)
        # ═══════════════════════════════════════════════════════════
        if self.semantic_detector:
            semantic_result = self.semantic_detector.detect(
                sentence=sentence,
                verb_root=action_verb
            )
            if semantic_result:
                logger.debug(
                    f"Semantic detection SUCCESS: {semantic_result['state_name']} "
                    f"(conf={semantic_result['confidence']:.2f}, source={semantic_result['source']})"
                )
                results.append(semantic_result)
        
        # ═══════════════════════════════════════════════════════════
        # YÖNTEM 2: Pattern detection (fallback)
        # ═══════════════════════════════════════════════════════════
        if not results:
            pattern_result = self.pattern_detector.extract_state_info(sentence)
            if pattern_result:
                results.append({
                    'state_name': pattern_result['state_name'],
                    'confidence': 0.9,
                    'is_critical': pattern_result.get('is_critical', False),
                    'is_permanent': pattern_result.get('is_permanent', False),
                    'source': 'pattern'
                })
        
        # ═══════════════════════════════════════════════════════════
        # YÖNTEM 3: Commonsense KB (action_verb → effect)
        # ═══════════════════════════════════════════════════════════
        if not results and action_verb:
            effects = self.kb.get_effects(action_verb)
            if effects:
                results.append({
                    'state_name': effects[0],
                    'confidence': 0.75,
                    'is_critical': effects[0] in ['ölü'],
                    'source': 'commonsense_kb'
                })
        
        # ═══════════════════════════════════════════════════════════
        # YÖNTEM 4: LLM (sadece açıkça aktifse - SON ÇARE)
        # ═══════════════════════════════════════════════════════════
        if not results and self.llm_detector and self.llm_detector.is_available():
            llm_result = self.llm_detector.extract_state(sentence)
            if llm_result:
                logger.debug(f"LLM detection (son çare): {llm_result['state_name']}")
                results.append(llm_result)
        
        # En yüksek confidence'ı seç
        if results:
            best = max(results, key=lambda r: r['confidence'])
            logger.debug(
                f"State detection: {sentence[:50]} → {best['state_name']} "
                f"(source: {best.get('source', 'unknown')}, conf: {best['confidence']:.2f})"
            )
            return best
        
        return None


# Global instance
_hybrid_detector = None


def get_hybrid_state_detector(use_llm: bool = False) -> HybridStateDetector:
    """
    Global hybrid state detector instance
    
    Args:
        use_llm: LLM kullan mı? (Default: FALSE - semantic kullan)
    """
    global _hybrid_detector
    if _hybrid_detector is None:
        # .env'den USE_LLM ayarını kontrol et
        import os
        from dotenv import load_dotenv
        load_dotenv()
        
        env_use_llm = os.getenv('USE_LLM', 'false').lower() == 'true'
        _hybrid_detector = HybridStateDetector(use_llm=env_use_llm or use_llm)
    return _hybrid_detector


def reset_hybrid_detector():
    """Detector'ı sıfırla (test için)"""
    global _hybrid_detector
    _hybrid_detector = None

