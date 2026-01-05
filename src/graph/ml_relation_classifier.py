"""ML-based ilişki sınıflandırma - BERTurk ile"""

from typing import List, Dict, Optional, Tuple
from loguru import logger
import torch

try:
    from transformers import (
        AutoTokenizer, 
        AutoModelForSequenceClassification,
        pipeline
    )
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logger.warning("transformers kütüphanesi bulunamadı")


class BERTurkRelationClassifier:
    """
    BERTurk ile ilişki sınıflandırma
    
    İlişki tipleri:
    - CAUSES: Nedensellik (A sebep B sonuç)
    - PRECEDES: Zamansal sıra (A önce B sonra)
    - CONTRAST: Karşıtlık (A ama B)
    - ENABLES: Etkinleştirme (A sayesinde B)
    - NONE: İlişki yok
    
    Not: Bu basit bir implementasyon. Gerçek kullanım için
    fine-tuning gerekir (Turkish relation extraction dataset ile)
    """
    
    # İlişki tipleri
    RELATIONS = ['CAUSES', 'PRECEDES', 'CONTRAST', 'ENABLES', 'NONE']
    
    def __init__(
        self,
        model_name: str = "dbmdz/bert-base-turkish-cased",
        use_pretrained_head: bool = False
    ):
        """
        Args:
            model_name: Base BERT modeli
            use_pretrained_head: Fine-tuned classification head kullan mı?
        """
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.available = False
        
        if TRANSFORMERS_AVAILABLE:
            try:
                self._load_model(use_pretrained_head)
                self.available = True
            except Exception as e:
                logger.error(f"BERTurk modeli yüklenemedi: {e}")
        else:
            logger.warning("BERTurk kullanılamıyor. Fallback pattern kullanılacak.")
    
    def _load_model(self, use_pretrained_head: bool):
        """Model ve tokenizer yükle"""
        logger.info(f"BERTurk modeli yükleniyor: {self.model_name}")
        
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        
        if use_pretrained_head:
            # Fine-tuned model (eğer varsa)
            # TODO: Gerçek bir Turkish RE dataset'iyle fine-tune et
            logger.warning("Fine-tuned head bulunamadı, zero-shot kullanılacak")
            use_pretrained_head = False
        
        if not use_pretrained_head:
            # Zero-shot: Text entailment olarak kullan
            self.model = pipeline(
                "zero-shot-classification",
                model=self.model_name,
                device=0 if torch.cuda.is_available() else -1
            )
        
        logger.info("BERTurk modeli yüklendi")
    
    def is_available(self) -> bool:
        """Model kullanılabilir mi?"""
        return self.available
    
    def classify_relation(
        self,
        entity1: str,
        entity2: str,
        context: str,
        threshold: float = 0.5
    ) -> Dict:
        """
        İki entity arasındaki ilişkiyi sınıflandır
        
        Args:
            entity1: İlk entity (örn: "koş")
            entity2: İkinci entity (örn: "yorgun")
            context: Bağlam cümlesi
            threshold: Minimum confidence eşiği
            
        Returns:
            {
                'relation': 'CAUSES',
                'confidence': 0.87,
                'source': 'bert',
                'all_scores': {...}
            }
        """
        if not self.is_available():
            return self._fallback_classification(entity1, entity2, context)
        
        try:
            # Zero-shot classification
            # Format: "{entity1} ile {entity2} arasında ne ilişki var?"
            sequence = f"{context}. {entity1} ve {entity2} arasındaki ilişki:"
            
            result = self.model(
                sequence,
                candidate_labels=self.RELATIONS,
                hypothesis_template="Bu bir {} ilişkisidir."
            )
            
            # En yüksek skoru al
            top_relation = result['labels'][0]
            top_score = result['scores'][0]
            
            # Threshold kontrolü
            if top_score < threshold:
                top_relation = 'NONE'
            
            return {
                'relation': top_relation,
                'confidence': top_score,
                'source': 'bert_zero_shot',
                'all_scores': dict(zip(result['labels'], result['scores']))
            }
        
        except Exception as e:
            logger.error(f"BERTurk classification hatası: {e}")
            return self._fallback_classification(entity1, entity2, context)
    
    def _fallback_classification(
        self,
        entity1: str,
        entity2: str,
        context: str
    ) -> Dict:
        """
        Fallback: Pattern-based classification
        
        Bu, relation_detector.py'deki implicit detector'ü kullanır
        """
        from .relation_detector import ImplicitRelationDetector
        
        detector = ImplicitRelationDetector()
        
        # Event format'ına çevir
        event1 = {'action': entity1, 'timestamp': 0}
        event2 = {'action': entity2, 'timestamp': 0, 'is_state': True, 'state_name': entity2}
        
        # Tüm ilişkileri dene
        relations = detector.infer_all_relations(event1, event2, context)
        
        if relations:
            best = relations[0]  # En yüksek confidence
            return {
                'relation': best['type'].upper(),
                'confidence': best['confidence'],
                'source': 'fallback_' + best['source']
            }
        
        return {
            'relation': 'NONE',
            'confidence': 0.0,
            'source': 'fallback'
        }


class HybridRelationClassifier:
    """
    Hybrid ilişki sınıflandırıcı
    
    Stratejisi:
    1. BERTurk zero-shot classification
    2. Fallback: Pattern + Commonsense KB
    3. Ensemble: İkisini birleştir
    """
    
    def __init__(self):
        self.bert_classifier = BERTurkRelationClassifier()
        
        # Fallback
        from .relation_detector import ImplicitRelationDetector
        self.pattern_detector = ImplicitRelationDetector()
        
        self.mode = 'bert' if self.bert_classifier.is_available() else 'pattern'
        
        logger.info(f"HybridRelationClassifier başlatıldı (mode={self.mode})")
    
    def classify(
        self,
        entity1: str,
        entity2: str,
        context: str,
        use_ensemble: bool = True
    ) -> Dict:
        """
        Hybrid classification
        
        Args:
            entity1, entity2: Entity'ler
            context: Bağlam
            use_ensemble: İki yöntemi birleştir mi?
            
        Returns:
            {
                'relation': 'CAUSES',
                'confidence': 0.9,
                'bert_result': {...},
                'pattern_result': {...}
            }
        """
        results = {}
        
        # BERT classification
        if self.bert_classifier.is_available():
            bert_result = self.bert_classifier.classify_relation(
                entity1, entity2, context
            )
            results['bert'] = bert_result
        
        # Pattern classification (her zaman)
        from .relation_detector import ImplicitRelationDetector
        detector = ImplicitRelationDetector()
        
        event1 = {'action': entity1, 'timestamp': 0}
        event2 = {'action': entity2, 'timestamp': 0, 'is_state': True, 'state_name': entity2}
        
        pattern_relations = detector.infer_all_relations(event1, event2, context)
        
        if pattern_relations:
            best_pattern = pattern_relations[0]
            results['pattern'] = {
                'relation': best_pattern['type'].upper(),
                'confidence': best_pattern['confidence'],
                'source': best_pattern['source']
            }
        
        # Ensemble veya tek sonuç
        if use_ensemble and 'bert' in results and 'pattern' in results:
            # Voting: Yüksek confidence kazanır
            bert_conf = results['bert']['confidence']
            pattern_conf = results['pattern']['confidence']
            
            if bert_conf > pattern_conf:
                final = results['bert']
                final['ensemble'] = True
            else:
                final = results['pattern']
                final['ensemble'] = True
            
            return {
                'relation': final['relation'],
                'confidence': max(bert_conf, pattern_conf),
                'source': 'ensemble',
                'bert_result': results.get('bert'),
                'pattern_result': results.get('pattern')
            }
        
        elif 'bert' in results:
            return results['bert']
        elif 'pattern' in results:
            return results['pattern']
        else:
            return {
                'relation': 'NONE',
                'confidence': 0.0,
                'source': 'none'
            }


# Global instance
_hybrid_classifier = None


def get_hybrid_classifier() -> HybridRelationClassifier:
    """Global hybrid classifier instance"""
    global _hybrid_classifier
    if _hybrid_classifier is None:
        _hybrid_classifier = HybridRelationClassifier()
    return _hybrid_classifier










